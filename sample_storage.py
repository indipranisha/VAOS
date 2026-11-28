"""Time-range sample inventory and verified external archival. No model/GPU imports."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import hmac
import json
import os
import platform
import secrets
import shutil
import sqlite3
import subprocess
import threading
import time
import psutil

class SampleStorageError(ValueError):
    pass

# Image contents are immutable through the app. Review metadata is checked again before deletion.
FIELDS = 'id,created_at,camera_token,suggested_label,confirmed_label,review_state,bbox,confidence,source_time_seconds,length(image) AS image_bytes'

def utc_range(after, before):
    try:
        values = [datetime.fromisoformat(v.replace('Z','+00:00')) for v in (after,before)]
        if any(v.tzinfo is None for v in values) or values[0] >= values[1]:
            raise ValueError()
        return tuple(v.astimezone(timezone.utc).isoformat(timespec='microseconds') for v in values)
    except (ValueError, TypeError, AttributeError, OverflowError):
        raise SampleStorageError('Choose a valid start and end with time zones. End must be after start.')


def external_volumes(data_dir):
    """Only locally mounted removable/external candidates; never arbitrary paths."""
    result=[];system=platform.system();primary=Path(data_dir).stat().st_dev
    usb_letters=set()
    if system=='Windows':
        try:
            script="Get-Partition | Where-Object DriveLetter | ForEach-Object { $p=$_; $d=Get-Disk -Number $p.DiskNumber; if ($d.BusType -in @('USB','SD','MMC','1394')) { [string]$p.DriveLetter } } | ConvertTo-Json -Compress"
            p=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],capture_output=True,text=True,timeout=8)
            raw=json.loads(p.stdout) if p.returncode==0 and p.stdout.strip() else []
            usb_letters={str(x).upper() for x in (raw if isinstance(raw,list) else [raw])}
        except (OSError,ValueError,subprocess.TimeoutExpired):pass
    for partition in psutil.disk_partitions(all=False):
        try:
            mount=Path(partition.mountpoint)
            if not mount.is_dir() or mount.is_symlink() or mount.stat().st_dev==primary or 'ro' in partition.opts.split(','):
                continue
            if partition.fstype.lower() in {'nfs','nfs4','cifs','smbfs','sshfs','fuse.sshfs'}:continue
            external=False
            if system=='Darwin' and str(mount).startswith('/Volumes/'):
                import plistlib
                p=subprocess.run(['diskutil','info','-plist',str(mount)],capture_output=True,timeout=5)
                info=plistlib.loads(p.stdout) if p.returncode==0 else {}
                external=info.get('Internal') is False
            elif system=='Windows':
                import ctypes
                external=ctypes.windll.kernel32.GetDriveTypeW(str(mount))==2 or str(mount)[0].upper() in usb_letters
            elif system=='Linux' and str(mount).startswith(('/media/','/run/media/','/mnt/')):
                stat=mount.stat();sys_path=(Path('/sys/dev/block')/f'{os.major(stat.st_dev)}:{os.minor(stat.st_dev)}').resolve()
                external='/usb' in str(sys_path) or any((p/'removable').is_file() and (p/'removable').read_text().strip()=='1' for p in (sys_path,*sys_path.parents))
            if external and os.access(mount,os.W_OK):
                free=shutil.disk_usage(mount).free
                volume_id=hashlib.sha256(f'{mount.resolve()}:{mount.stat().st_dev}'.encode()).hexdigest()[:24]
                result.append({'id':volume_id,'name':mount.name or str(mount),'mountpoint':str(mount.resolve()),'device_id':mount.stat().st_dev,'free_bytes':free})
        except (OSError,ValueError,subprocess.TimeoutExpired):continue
    return result

class SampleStorage:
    def __init__(self, db_path, data_dir, audit=None):
        self.db_path=Path(db_path);self.data_dir=Path(data_dir);self.key=secrets.token_bytes(32)
        self.audit=audit or (lambda db,event,details:None)
        self.lock=threading.Lock()

    @contextmanager
    def db(self):
        db=sqlite3.connect(self.db_path,timeout=15);db.row_factory=sqlite3.Row
        try:
            with db:yield db
        finally:db.close()

    def rows(self,db,after,before,images=False):
        fields=FIELDS+(',image' if images else '')
        return db.execute(f'SELECT {fields} FROM ml_samples WHERE julianday(created_at)>=julianday(?) AND julianday(created_at)<julianday(?) ORDER BY id',(after,before))

    def inventory(self,db,after,before):
        digest=hashlib.sha256();count=0;image_bytes=0;states={}
        for row in self.rows(db,after,before):
            metadata=dict(row);metadata['camera_ref']=hashlib.sha256(str(metadata.pop('camera_token')).encode()).hexdigest()
            digest.update(json.dumps(metadata,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n')
            count+=1;image_bytes+=row['image_bytes'];states[row['review_state']]=states.get(row['review_state'],0)+1
        return {'sample_count':count,'image_bytes':image_bytes,'review_states':states,'selection_hash':digest.hexdigest()}

    def preview(self,after,before):
        after,before=utc_range(after,before)
        with self.db() as db:
            db.execute('BEGIN')
            result=self.inventory(db,after,before)
            total=db.execute('SELECT COALESCE(SUM(length(image)),0) FROM ml_samples').fetchone()[0]
            try:pages=db.execute("SELECT COALESCE(SUM(pgsize),0) FROM dbstat WHERE name='ml_samples'").fetchone()[0]
            except sqlite3.Error:pages=self.db_path.stat().st_size
        result['estimated_database_bytes']=round(pages*result['image_bytes']/total) if total else 0
        expires=int(time.time())+600
        payload={'after':after,'before':before,'selection_hash':result['selection_hash'],'count':result['sample_count'],'expires':expires}
        body=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
        token=body.hex()+'.'+hmac.new(self.key,body,hashlib.sha256).hexdigest()
        return {**result,'after':after,'before':before,'preview_token':token,'expires_at':expires,
                'disk_space_note':'Image bytes are exact. Database space is an estimate; deleting rows normally frees reusable SQLite pages, not immediate filesystem space.'}

    def authorize(self,after,before,token,confirm_count):
        after,before=utc_range(after,before)
        try:
            if not isinstance(token,str) or len(token)>4096:raise ValueError()
            raw,mac=token.split('.');body=bytes.fromhex(raw)
            if not hmac.compare_digest(mac,hmac.new(self.key,body,hashlib.sha256).hexdigest()):raise ValueError()
            data=json.loads(body)
            if data['after']!=after or data['before']!=before or data['expires']<time.time() or type(confirm_count) is not int or data['count']!=confirm_count or not confirm_count:raise ValueError()
            return data
        except (ValueError,KeyError,TypeError):
            raise SampleStorageError('The preview expired or does not match this range/count. Preview again before continuing.')

    def check_selection(self,db,selection):
        current=self.inventory(db,selection['after'],selection['before'])
        if current['selection_hash']!=selection['selection_hash'] or current['sample_count']!=selection['count']:
            raise SampleStorageError('Samples in this range changed after preview. Nothing was removed; preview again.')
        return current

    def remove(self,db,selection,event,extra=None):
        self.check_selection(db,selection)
        details={'sample_count':selection['count'],'after':selection['after'],'before':selection['before'],**(extra or {})}
        self.audit(db,event,details)
        changed=db.execute('DELETE FROM ml_samples WHERE julianday(created_at)>=julianday(?) AND julianday(created_at)<julianday(?)',(selection['after'],selection['before'])).rowcount
        if changed!=selection['count']:raise SampleStorageError('The selection changed; deletion was rolled back.')
        return changed

    def delete(self,after,before,token,confirm_count):
        selection=self.authorize(after,before,token,confirm_count)
        if not self.lock.acquire(blocking=False):raise SampleStorageError('Another sample storage operation is running.')
        try:
            with self.db() as db:
                db.execute('BEGIN IMMEDIATE');count=self.remove(db,selection,'samples.range_deleted')
            return {'status':'complete','removed_samples':count,'message':'Selected samples deleted. Database pages are reusable; the database file may not shrink immediately.'}
        finally:self.lock.release()

    def archive_rows(self,after,before,maximum_id):
        """Release source read locks before writing to potentially slow external storage."""
        last_id=0
        while True:
            with self.db() as source:
                rows=source.execute(f'SELECT {FIELDS},image FROM ml_samples WHERE julianday(created_at)>=julianday(?) AND julianday(created_at)<julianday(?) AND id>? AND id<=? ORDER BY id LIMIT 32',(after,before,last_id,maximum_id)).fetchall()
            if not rows:return
            last_id=rows[-1]['id']
            yield from rows

    def transfer(self,after,before,token,confirm_count,volume_id,progress=None):
        selection=self.authorize(after,before,token,confirm_count)
        if not self.lock.acquire(blocking=False):raise SampleStorageError('Another sample storage operation is running.')
        temporary=None
        try:
            volume=next((v for v in external_volumes(self.data_dir) if v['id']==volume_id),None)
            if not volume:raise SampleStorageError('Select an attached, writable external volume from the refreshed list.')
            mount=Path(volume['mountpoint']);device=mount.stat().st_dev
            if device!=volume['device_id']:raise SampleStorageError('External storage mount changed. Refresh volumes.')
            folder=mount/'VAOS Sample Archives'
            if folder.is_symlink():raise SampleStorageError('The archive folder must not be a symbolic link.')
            folder.mkdir(mode=0o700,exist_ok=True)
            archive_id=secrets.token_hex(16);final=folder/f'samples-{archive_id}.vaossamples.sqlite3';temporary=folder/f'.{archive_id}.part'
            if folder.stat().st_dev!=device:raise SampleStorageError('External storage mount changed. Refresh volumes.')
            with self.db() as source:
                source.execute('BEGIN');current=self.check_selection(source,selection)
                maximum_id=source.execute('SELECT MAX(id) FROM ml_samples WHERE julianday(created_at)>=julianday(?) AND julianday(created_at)<julianday(?)',(selection['after'],selection['before'])).fetchone()[0]
            external_free=shutil.disk_usage(folder).free
            external_budget=external_free*3//4
            if external_budget < int(current['image_bytes']*1.2)+selection['count']*2048+16*1024**2:
                raise SampleStorageError('External storage has insufficient free space for the archive, verification overhead and 25% free-space headroom.')
            fd=os.open(temporary,os.O_CREAT|os.O_EXCL|os.O_RDWR,0o600);os.close(fd)
            target=sqlite3.connect(temporary)
            try:
                target.execute('CREATE TABLE samples(id INTEGER PRIMARY KEY,created_at TEXT,suggested_label TEXT,confirmed_label TEXT,review_state TEXT,bbox TEXT,confidence REAL,source_time_seconds REAL,image BLOB,image_sha256 TEXT,camera_ref TEXT)')
                target.execute('CREATE TABLE manifest(body TEXT NOT NULL)')
                copied=0
                if progress:progress('copying',0,selection['count'])
                for row in self.archive_rows(selection['after'],selection['before'],maximum_id):
                    image=bytes(row['image']);sha=hashlib.sha256(image).hexdigest()
                    camera_ref=hashlib.sha256(str(row['camera_token']).encode()).hexdigest()
                    target.execute('INSERT INTO samples VALUES(?,?,?,?,?,?,?,?,?,?,?)',tuple(row[k] for k in ('id','created_at','suggested_label','confirmed_label','review_state','bbox','confidence','source_time_seconds'))+(image,sha,camera_ref))
                    copied+=1
                    if progress and (copied%100==0 or copied==selection['count']):progress('copying',copied,selection['count'])
                manifest={'format':'vaos-sample-archive','schema_version':1,'created_at':datetime.now(timezone.utc).isoformat(),'after':selection['after'],'before':selection['before'],'sample_count':selection['count'],'selection_hash':selection['selection_hash'],'image_bytes':current['image_bytes'],'camera_refs':'SHA256 references; live camera credentials are not exported.'}
                target.execute('INSERT INTO manifest VALUES(?)',(json.dumps(manifest,sort_keys=True),));target.commit()
            finally:target.close()
            allocated=temporary.stat()
            if max(allocated.st_size,getattr(allocated,'st_blocks',0)*512)>external_budget or shutil.disk_usage(folder).free<external_free//4:
                raise SampleStorageError('External storage headroom changed or archive exceeded its space budget. Local samples were retained.')
            self.verify_archive(temporary,selection,progress)
            # Windows FlushFileBuffers requires a writable descriptor.
            with temporary.open('r+b') as file:os.fsync(file.fileno())
            # Recheck the mount before committing the file and before removing any local row.
            if mount.stat().st_dev!=device or folder.stat().st_dev!=device:raise SampleStorageError('External storage was disconnected. Local samples were not removed.')
            os.replace(temporary,final);temporary=None
            try:
                with self.db() as db:
                    db.execute('BEGIN IMMEDIATE');count=self.remove(db,selection,'samples.range_transferred',{'archive_id':archive_id})
            except Exception:
                return {'status':'copy_only','removed_samples':0,'archive_path':str(final),'archive_verified':True,'message':'Archive verified, but local deletion did not complete (selection changed or database/audit unavailable). All local records were retained. Preview again before retrying.'}
            return {'status':'complete','removed_samples':count,'archive_path':str(final),'archive_verified':True,'message':'External archive verified; selected local samples removed. SQLite pages are reusable; the local database file may not shrink immediately.'}
        finally:
            if temporary:
                for path in (temporary,Path(str(temporary)+'-journal')):
                    try:path.unlink()
                    except OSError:pass
            self.lock.release()

    def verify_archive(self,path,selection,progress=None):
        db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
        try:
            if progress:progress('verifying',0,selection['count'])
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise SampleStorageError('Archive integrity check failed. Local samples were retained.')
            manifest=json.loads(db.execute('SELECT body FROM manifest').fetchone()[0])
            if manifest.get('format')!='vaos-sample-archive' or manifest.get('schema_version')!=1 or manifest.get('sample_count')!=selection['count'] or manifest.get('selection_hash')!=selection['selection_hash']:
                raise SampleStorageError('Archive manifest verification failed. Local samples were retained.')
            count=0;digest=hashlib.sha256()
            for row in db.execute('SELECT * FROM samples ORDER BY id'):
                if hashlib.sha256(row['image']).hexdigest()!=row['image_sha256']:raise SampleStorageError('Archive image verification failed. Local samples were retained.')
                original={k:row[k] for k in ('id','created_at','suggested_label','confirmed_label','review_state','bbox','confidence','source_time_seconds','camera_ref')};original['image_bytes']=len(row['image'])
                digest.update(json.dumps(original,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n');count+=1
                if progress and (count%100==0 or count==selection['count']):progress('verifying',count,selection['count'])
            if count!=selection['count'] or digest.hexdigest()!=selection['selection_hash']:raise SampleStorageError('Archive selection verification failed. Local samples were retained.')
        finally:db.close()
