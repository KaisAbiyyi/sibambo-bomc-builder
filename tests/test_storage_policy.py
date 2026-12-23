"""WP11A storage policy switch and local-demo run-root validation."""
import os
import tempfile
import unittest
from pathlib import Path, PureWindowsPath
from types import SimpleNamespace
from unittest.mock import patch

from service.local_demo import _refuse_c_drive
from service.storage_policy import ENV, allow_any_drive


class StoragePolicyTests(unittest.TestCase):
    def test_t_s1_only_exact_one_enables_override_at_call_time(self):
        with patch.dict(os.environ):
            os.environ.pop(ENV, None)
            self.assertFalse(allow_any_drive())
            for value, expected in [('1', True), ('true', False), ('', False)]:
                with self.subTest(value=value), patch.dict(os.environ, {ENV: value}):
                    self.assertIs(allow_any_drive(), expected)
            self.assertFalse(allow_any_drive())

    def test_t_s2_c_drive_run_root_requires_override(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ):
            root = Path(tmp) / 'run'
            os.environ.pop(ENV, None)
            with (
                patch('service.local_demo.os', SimpleNamespace(name='nt')),
                patch.object(Path, 'resolve', return_value=PureWindowsPath('C:/x')),
            ):
                with self.assertRaisesRegex(
                    SystemExit, r'must not be on C:.*SIBAMBO_ALLOW_ANY_DRIVE=1'
                ):
                    _refuse_c_drive(root)
                self.assertFalse(root.exists())
                with patch.dict(os.environ, {ENV: '1'}):
                    self.assertIsNone(_refuse_c_drive(root))
            self.assertFalse(root.exists())
