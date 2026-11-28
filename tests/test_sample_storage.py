from contextlib import closing
import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sample_storage import SampleStorage,SampleStorageError,utc_range

class SampleStorageTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.db=self.root/'app.db';self.external=self.root/'external';self.external.mkdir()
  with closing(sqlite3.connect(self.db)) as db, db:
   db.execute('CREATE TABLE ml_samples(id INTEGER PRIMARY KEY,created_at TEXT,camera_token TEXT,suggested_label TEXT,confirmed_label TEXT,review_state TEXT,bbox TEXT,confidence REAL,source_time_seconds REAL,image BLOB)')
   db.executemany('INSERT INTO ml_samples VALUES(?,?,?,?,?,?,?,?,?,?)',[(1,'2026-11-28T04:30:00+00:00','private-camera-secret','car',None,'pending','0.5,0.5,1,1',.8,None,b'image-one'),(2,'2026-11-28T05:29:59+00:00','private-camera-secret','car','truck','corrected','0.5,0.5,1,1',.9,1.0,b'image-two'),(3,'2026-11-28T05:30:00+00:00','private-camera-secret','person',None,'rejected','0.5,0.5,1,1',.7,None,b'image-three')])
  self.manager=SampleStorage(self.db,self.root);self.after='2026-11-28T10:00:00+05:30';self.before='2026-11-28T11:00:00+05:30'
 def preview(self):return self.manager.preview(self.after,self.before)
 def count(self):
  with closing(sqlite3.connect(self.db)) as db, db:return db.execute('SELECT COUNT(*) FROM ml_samples').fetchone()[0]
 def volumes(self):return [{'id':'a'*24,'mountpoint':str(self.external),'device_id':self.external.stat().st_dev,'name':'Test USB','free_bytes':10**10}]
 def test_timezone_and_exclusive_end_inventory(self):
  p=self.preview();self.assertEqual(p['sample_count'],2);self.assertEqual(p['image_bytes'],len(b'image-one')+len(b'image-two'));self.assertEqual(p['review_states'],{'pending':1,'corrected':1});self.assertEqual(self.count(),3)
  for a,b in [('bad',self.before),(self.before,self.after),('2026-11-28T10:00:00',self.before)]:
   with self.assertRaises(SampleStorageError):utc_range(a,b)
 def test_expired_changed_or_tampered_preview_never_deletes(self):
  p=self.preview()
  with self.assertRaises(SampleStorageError):self.manager.delete(self.after,self.before,p['preview_token']+'x',2)
  with patch('sample_storage.time.time',return_value=p['expires_at']+1):
   with self.assertRaises(SampleStorageError):self.manager.delete(self.after,self.before,p['preview_token'],2)
  with closing(sqlite3.connect(self.db)) as db, db:db.execute("UPDATE ml_samples SET confirmed_label='car' WHERE id=2")
  with self.assertRaisesRegex(SampleStorageError,'changed'):self.manager.delete(self.after,self.before,p['preview_token'],2)
  self.assertEqual(self.count(),3)
 def test_delete_exact_selection_and_audit_rollback(self):
  p=self.preview()
  def fail(*args):raise sqlite3.OperationalError('audit unavailable')
  self.manager.audit=fail
  with self.assertRaises(sqlite3.OperationalError):self.manager.delete(self.after,self.before,p['preview_token'],2)
  self.assertEqual(self.count(),3);self.manager.audit=lambda *args:None
  r=self.manager.delete(self.after,self.before,p['preview_token'],2);self.assertEqual(r['removed_samples'],2);self.assertEqual(self.count(),1)
 def test_transfer_verifies_images_and_metadata_before_local_removal(self):
  p=self.preview();real_fsync=os.fsync
  def writable_sync(fd):
   # Exercise Windows' writable-handle requirement on every host as well.
   os.write(fd,b'');real_fsync(fd)
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()), patch('sample_storage.os.fsync',side_effect=writable_sync):r=self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(r['removed_samples'],2);self.assertTrue(r['archive_verified']);self.assertEqual(self.count(),1)
  with closing(sqlite3.connect(r['archive_path'])) as archive, archive:
   rows=archive.execute('SELECT id,image,image_sha256,confirmed_label,review_state,camera_ref FROM samples ORDER BY id').fetchall();self.assertEqual(len(rows),2);self.assertEqual(rows[1][3:5],('truck','corrected'))
   for row in rows:self.assertEqual(hashlib.sha256(row[1]).hexdigest(),row[2]);self.assertNotEqual(row[5],'private-camera-secret')
   self.assertNotIn(b'private-camera-secret',Path(r['archive_path']).read_bytes())
 def test_unknown_volume_and_failed_verification_preserve_local_samples(self):
  p=self.preview()
  with patch('sample_storage.external_volumes',return_value=[]):
   with self.assertRaisesRegex(SampleStorageError,'attached'):self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()),patch.object(self.manager,'verify_archive',side_effect=SampleStorageError('verification failed')):
   with self.assertRaises(SampleStorageError):self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(self.count(),3);self.assertFalse(list(self.external.rglob('*.part')))
 def test_verified_archive_is_retained_if_local_audit_fails(self):
  p=self.preview();self.manager.audit=lambda *args:(_ for _ in ()).throw(sqlite3.OperationalError('audit offline'))
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()):r=self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(r['status'],'copy_only');self.assertEqual(r['removed_samples'],0);self.assertTrue(Path(r['archive_path']).is_file());self.assertEqual(self.count(),3)
 def test_external_space_and_symlink_destinations_fail_closed(self):
  p=self.preview()
  from collections import namedtuple
  Disk=namedtuple('Disk','total used free')
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()),patch('sample_storage.shutil.disk_usage',return_value=Disk(100,99,1)):
   with self.assertRaisesRegex(SampleStorageError,'insufficient'):self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(self.count(),3)
 def test_selection_change_after_archive_verification_keeps_local_data(self):
  p=self.preview();real=self.manager.verify_archive
  def verify_then_change(*args):
   real(*args)
   with closing(sqlite3.connect(self.db)) as db, db:db.execute("UPDATE ml_samples SET confirmed_label='person' WHERE id=2")
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()),patch.object(self.manager,'verify_archive',side_effect=verify_then_change):r=self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(r['status'],'copy_only');self.assertEqual(self.count(),3);self.assertTrue(Path(r['archive_path']).is_file())
 def test_mount_identity_change_preserves_samples(self):
  p=self.preview();volumes=self.volumes();volumes[0]['device_id']+=1
  with patch('sample_storage.external_volumes',return_value=volumes):
   with self.assertRaisesRegex(SampleStorageError,'mount changed'):self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24)
  self.assertEqual(self.count(),3)
 def test_external_io_does_not_hold_source_database_read_lock(self):
  p=self.preview();updates=[]
  def progress(phase,current,total):
   if phase=='copying':
    with closing(sqlite3.connect(self.db,timeout=.05)) as db, db:db.execute("UPDATE ml_samples SET bbox='new' WHERE id=3")
    updates.append(current)
  with patch('sample_storage.external_volumes',side_effect=lambda root:self.volumes()):r=self.manager.transfer(self.after,self.before,p['preview_token'],2,'a'*24,progress=progress)
  self.assertEqual(r['status'],'complete');self.assertTrue(updates)
