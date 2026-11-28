"""Revocable browser sessions; raw cookies and passwords are never stored here."""
from contextlib import contextmanager
import hashlib
import hmac
from pathlib import Path
import secrets
import sqlite3
import time

SESSION_COOKIE='vaos_browser_session'
SIGNED_OUT_COOKIE='vaos_signed_out'
TTL_SECONDS=8*3600

class BrowserSessions:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.db() as db:
            db.execute('CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,username TEXT NOT NULL,credential_hash TEXT NOT NULL,created REAL NOT NULL,expires REAL NOT NULL)')
        self.path.chmod(0o600)
    @contextmanager
    def db(self):
        db=sqlite3.connect(self.path,timeout=5);db.row_factory=sqlite3.Row
        try:
            with db:yield db
        finally:db.close()
    def create(self,username,password,now=None):
        now=time.time() if now is None else now;token=secrets.token_urlsafe(32)
        with self.db() as db:
            db.execute('DELETE FROM sessions WHERE expires<=?',(now,))
            db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),username,hmac.new(token.encode(),password.encode(),hashlib.sha256).hexdigest(),now,now+TTL_SECONDS))
            db.execute('DELETE FROM sessions WHERE token_hash NOT IN (SELECT token_hash FROM sessions ORDER BY created DESC LIMIT 256)')
        return token
    def verify(self,token,password,now=None):
        if not isinstance(token,str) or not 32<=len(token)<=128:return None
        with self.db() as db:row=db.execute('SELECT * FROM sessions WHERE token_hash=?',(hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
        if row and row['expires']>(time.time() if now is None else now) and hmac.compare_digest(row['credential_hash'],hmac.new(token.encode(),password.encode(),hashlib.sha256).hexdigest()):return row['username']
        return None
    def revoke(self,token):
        if isinstance(token,str) and len(token)<=128:
            with self.db() as db:db.execute('DELETE FROM sessions WHERE token_hash=?',(hashlib.sha256(token.encode()).hexdigest(),))
