"""Release regressions: guardian clock drift and Ultralytics callback progress."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from daksh_worker import guardian_alive

class ReleaseRuntimeTests(unittest.TestCase):
    def test_worker_guardian_uses_parent_relationship_not_wall_clock(self):
        parent = SimpleNamespace(pid=123, is_running=lambda: True)
        with patch('psutil.Process') as process:
            process.return_value.parent.return_value = parent
            self.assertTrue(guardian_alive(123))
            self.assertFalse(guardian_alive(456))
            process.return_value.create_time.assert_not_called()
            process.return_value.parent.return_value = None
            self.assertFalse(guardian_alive(123))

    def test_batch_callbacks_advance_and_reset_on_resumed_epoch(self):
        source = ast.parse(Path(__file__).resolve().parents[1].joinpath('main.py').read_text(encoding="utf-8"))
        callback = next(n for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name == 'update_batch')
        # Execute the actual counter prefix, before loader/telemetry dependencies.
        prefix = []
        for statement in callback.body:
            if isinstance(statement, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'train_loader' for t in statement.targets):
                break
            if not isinstance(statement, ast.Nonlocal):
                prefix.append(statement)
        code = compile(ast.fix_missing_locations(ast.Module(body=prefix, type_ignores=[])), '<batch callback>', 'exec')
        state = dict(callback_epoch=None, callback_batch=0, trainer=SimpleNamespace(epoch=7))
        for expected in (1, 2, 3):
            exec(code, state)
            self.assertEqual(state['batch_index'], expected)
        state['trainer'].epoch = 8
        exec(code, state)
        self.assertEqual(state['batch_index'], 1)
        self.assertIsNone(state['last_batch_time'])
