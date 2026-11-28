"""Application-managed data budget. No GPU calls or filesystem quota changes."""
from contextlib import contextmanager
from pathlib import Path
import math
import os
import shutil
import sqlite3
import threading
import time

GIB = 1024 ** 3
DEFAULT_SAMPLE_LIMIT = 50_000
SAMPLE_LIMIT_SQL = "COALESCE((SELECT CAST(value AS INTEGER) FROM app_settings WHERE key='storage_sample_limit'),50000)"

class StorageLimitError(ValueError):
    pass

class StorageMeasurementPending(StorageLimitError):
    pass

class StoragePolicy:
    def __init__(self, db_path, data_dir, extra_roots=()):
        self.db_path = Path(db_path)
        self.data_dir = Path(data_dir)
        self.roots = [self.data_dir, *map(Path, extra_roots)]
        self.lock = threading.RLock()
        self._cached = None
        self._reserved = 0
        self._refreshing = False

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def sample_limit(self):
        with self.db() as db:
            row = db.execute("SELECT value FROM app_settings WHERE key='storage_sample_limit'").fetchone()
        return int(row[0]) if row else DEFAULT_SAMPLE_LIMIT

    def usage(self, fresh=False):
        with self.lock:
            if not fresh and self._cached and time.monotonic()-self._cached['time'] < 30:
                return {**self._cached, 'used_bytes': self._cached['used_bytes']+self._reserved}
            device = self.data_dir.stat().st_dev
            seen = set()
            used = 0
            roots = []
            for root in self.roots:
                if not root.exists():
                    continue
                if root.is_symlink():
                    raise StorageLimitError('Storage root must not be a symbolic link.')
                root = root.resolve()
                if root.stat().st_dev != device:
                    continue
                if any(root == parent or parent in root.parents for parent in roots):
                    continue
                roots.append(root)
                if root.is_file():
                    stat = root.stat()
                    key = (stat.st_dev, stat.st_ino)
                    if key not in seen:
                        seen.add(key)
                        used += getattr(stat, 'st_blocks', math.ceil(stat.st_size/512))*512
                    continue
                for folder, dirs, files in os.walk(root, followlinks=False):
                    stat = Path(folder).stat()
                    key = (stat.st_dev, stat.st_ino)
                    if key not in seen:
                        seen.add(key)
                        used += getattr(stat, 'st_blocks', math.ceil(stat.st_size/512))*512
                    dirs[:] = [d for d in dirs if not (Path(folder)/d).is_symlink()]
                    for name in files:
                        path = Path(folder)/name
                        try:
                            stat = path.lstat()
                        except FileNotFoundError:
                            continue
                        if path.is_symlink() or stat.st_dev != device:
                            continue
                        key = (stat.st_dev, stat.st_ino)
                        if key not in seen:
                            seen.add(key)
                            used += getattr(stat, 'st_blocks', math.ceil(stat.st_size/512))*512
            self._cached = {'time': time.monotonic(), 'used_bytes': used, 'roots': [str(p) for p in roots]}
            self._reserved = 0
            return dict(self._cached)

    def snapshot(self, fresh=False):
        usage = self.usage(fresh)
        disk = shutil.disk_usage(self.data_dir)
        with self.db() as db:
            settings = dict(db.execute("SELECT key,value FROM app_settings WHERE key IN ('storage_sample_limit','storage_budget_bytes')"))
            count, largest = db.execute('SELECT COUNT(*),COALESCE(MAX(length(image)),0) FROM ml_samples').fetchone()
        maximum = (disk.free*3//4)
        budget = int(settings.get('storage_budget_bytes', maximum))
        per_sample = max(256*1024, int(largest)*2+8192)
        limit = int(settings.get('storage_sample_limit', DEFAULT_SAMPLE_LIMIT))
        return {**usage, 'sample_limit': limit, 'sample_count': count, 'budget_bytes': budget,
                'budget_configured': 'storage_budget_bytes' in settings, 'free_bytes': disk.free,
                'maximum_budget_bytes': maximum, 'estimated_bytes_per_sample': per_sample,
                'estimated_total_bytes': usage['used_bytes']+max(0,limit-count)*per_sample,
                'budget_reached': usage['used_bytes']>=budget, 'volume': str(self.data_dir)}

    def save(self, sample_limit, budget_bytes, audit=None):
        if type(sample_limit) is not int or not 1 <= sample_limit <= 2_147_483_647:
            raise StorageLimitError('Sample limit must be a whole number from 1 to 2,147,483,647.')
        if type(budget_bytes) is not int or budget_bytes <= 0:
            raise StorageLimitError('Application storage budget must be a positive whole number of bytes.')
        with self.lock:
            current = self.snapshot(fresh=True)
            with self.db() as db:
                db.execute('BEGIN IMMEDIATE')
                count, largest = db.execute('SELECT COUNT(*),COALESCE(MAX(length(image)),0) FROM ml_samples').fetchone()
                if sample_limit < count:
                    raise StorageLimitError(f'Cannot save a limit below the {count:,} samples already stored.')
                disk = shutil.disk_usage(self.data_dir)
                if disk.free <= 0:
                    raise StorageLimitError('The data volume is full. Free disk space before saving.')
                if budget_bytes > (disk.free*3//4):
                    raise StorageLimitError('Application storage budget cannot exceed 75% of currently free disk space.')
                estimate = current['used_bytes']+max(0,sample_limit-count)*max(256*1024,int(largest)*2+8192)
                if budget_bytes < current['used_bytes']:
                    raise StorageLimitError('The budget is below the application data already stored.')
                if estimate > budget_bytes:
                    raise StorageLimitError('The requested sample limit would exceed the application storage budget. Reduce the sample limit or increase the budget within the 75% ceiling.')
                if audit:
                    audit(db)
                db.executemany('INSERT INTO app_settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                               [('storage_sample_limit',str(sample_limit)),('storage_budget_bytes',str(budget_bytes)),('storage_minimum_free_bytes',str((disk.free//4)))])
        return self.snapshot()

    def reserve(self, size):
        """Conservative in-process write admission; refresh inventory every 30 s."""
        with self.lock:
            usage = self.usage()
            disk = shutil.disk_usage(self.data_dir)
            with self.db() as db:
                settings = dict(db.execute("SELECT key,value FROM app_settings WHERE key IN ('storage_budget_bytes','storage_minimum_free_bytes')"))
            budget = int(settings.get('storage_budget_bytes', (disk.free*3//4)))
            minimum_free = int(settings.get('storage_minimum_free_bytes', (disk.free//4)))
            if size < 0 or disk.free-size < minimum_free or usage['used_bytes']+size > budget:
                raise StorageLimitError('Storage budget or available disk space exhausted. Free space or adjust Settings → Storage. Existing data is preserved.')
            self._reserved += size

    def reserve_sample(self, size):
        """Keep filesystem inventory scans off the inference thread; fail closed meanwhile."""
        if not self.lock.acquire(blocking=False):
            raise StorageMeasurementPending('Storage usage is being measured; sample saving will resume when the check finishes.')
        try:
            if not self._cached or time.monotonic()-self._cached['time'] >= 30:
                if not self._refreshing:
                    self._refreshing = True
                    threading.Thread(target=self._refresh_usage, name='vaos-storage-inventory', daemon=True).start()
                raise StorageMeasurementPending('Storage usage is being measured; sample saving will resume when the check finishes.')
            self.reserve(size)
        finally:
            self.lock.release()

    def _refresh_usage(self):
        try:
            self.usage(fresh=True)
        except (OSError, StorageLimitError):
            with self.lock:
                self._cached = None
        finally:
            with self.lock:
                self._refreshing = False
