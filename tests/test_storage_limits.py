from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from collections import namedtuple
from storage_limits import StoragePolicy, StorageLimitError, SAMPLE_LIMIT_SQL
Disk=namedtuple('Disk','total used free')

class StorageTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.db=self.root/'app.db'
  with closing(sqlite3.connect(self.db)) as db, db:
   db.execute('CREATE TABLE app_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)');db.execute('CREATE TABLE ml_samples(image BLOB)');db.executemany('INSERT INTO ml_samples VALUES(?)',[(b'x'*100,)]*3)
  self.policy=StoragePolicy(self.db,self.root)
  self.disk=patch('storage_limits.shutil.disk_usage',return_value=Disk(10**10,0,10**9));self.disk.start();self.addCleanup(self.disk.stop)
 def test_cannot_reduce_below_existing_count_and_does_not_change_settings(self):
  with self.assertRaisesRegex(StorageLimitError,'below'):self.policy.save(2,100_000_000)
  self.assertEqual(self.policy.sample_limit(),50000)
  self.policy.save(3,100_000_000);self.assertEqual(self.policy.sample_limit(),3)
 def test_75_percent_ceiling_inclusive_and_disk_full(self):
  self.policy.save(3,750_000_000)
  with self.assertRaisesRegex(StorageLimitError,'75%'):self.policy.save(3,750_000_001)
  with patch('storage_limits.shutil.disk_usage',return_value=Disk(10**9,10**9,0)):
   with self.assertRaisesRegex(StorageLimitError,'full'):self.policy.save(3,1)
 def test_projection_blocks_impossible_sample_limit_and_budget_below_usage(self):
  with self.assertRaisesRegex(StorageLimitError,'sample limit would exceed'):self.policy.save(10000,100_000_000)
  with self.assertRaisesRegex(StorageLimitError,'already stored'):self.policy.save(3,1)
 def test_atomic_audit_failure_rolls_back(self):
  def fail(db):raise sqlite3.OperationalError('audit offline')
  with self.assertRaises(sqlite3.OperationalError):self.policy.save(10,100_000_000,audit=fail)
  self.assertEqual(self.policy.sample_limit(),50000)
 def test_invalid_types_and_sample_sql_cap(self):
  for bad in [True,2.5,'10',0,-1]:
   with self.assertRaises(StorageLimitError):self.policy.save(bad,100_000_000)
  self.policy.save(3,100_000_000)
  with closing(sqlite3.connect(self.db)) as db, db:
   cursor=db.execute(f'INSERT INTO ml_samples(image) SELECT ? WHERE (SELECT COUNT(*) FROM ml_samples)<{SAMPLE_LIMIT_SQL}',(b'new',));self.assertEqual(cursor.rowcount,0)
 def test_actual_writes_are_blocked_at_budget_and_hardlinks_count_once(self):
  self.policy.save(3,100_000_000)
  with self.assertRaises(StorageLimitError):self.policy.reserve(100_000_000)
  self.policy.reserve(1000)
  data=self.root/'image.jpg';data.write_bytes(b'x'*8192);before=self.policy.usage(fresh=True)['used_bytes'];(self.root/'link.jpg').hardlink_to(data);after=self.policy.usage(fresh=True)['used_bytes'];self.assertEqual(before,after)
 def test_capture_inventory_scan_does_not_block_inference_thread(self):
  import threading
  from storage_limits import StorageMeasurementPending
  entered=threading.Event();release=threading.Event();finished=threading.Event();real=self.policy.usage
  def slow(*args,**kwargs):
   entered.set();release.wait(2)
   try:return real(*args,**kwargs)
   finally:finished.set()
  with patch.object(self.policy,'usage',side_effect=slow):
   with self.assertRaises(StorageMeasurementPending):self.policy.reserve_sample(100)
   self.assertTrue(entered.wait(1));release.set();self.assertTrue(finished.wait(1))
  self.policy.reserve_sample(100)
