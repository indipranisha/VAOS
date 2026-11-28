import tempfile
import unittest
from pathlib import Path
from browser_sessions import BrowserSessions,TTL_SECONDS

class BrowserSessionTests(unittest.TestCase):
    def test_expiry_revocation_and_credential_rotation(self):
        with tempfile.TemporaryDirectory() as directory:
            store=BrowserSessions(Path(directory)/'sessions.sqlite3')
            token=store.create('admin','secret',now=100)
            self.assertEqual(store.verify(token,'secret',now=101),'admin')
            self.assertIsNone(store.verify(token,'changed',now=101))
            self.assertIsNone(store.verify(token,'secret',now=100+TTL_SECONDS))
            self.assertIsNone(store.verify('x'*200,'secret',now=101))
            raw=store.path.read_bytes()
            self.assertNotIn(token.encode(),raw);self.assertNotIn(b'secret',raw)
            store.revoke(token)
            self.assertIsNone(store.verify(token,'secret',now=101))
