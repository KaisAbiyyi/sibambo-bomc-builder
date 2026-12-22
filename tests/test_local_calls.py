"""SIB-EXP-ONBOARD-001 B6: the stdio process logs read_guide/read_brief calls without their content."""
import json
import os
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from service.local_calls import log_local_call


class LocalCallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'run'
        self.env = {'SIBAMBO_LOCAL_RUN_ROOT': str(self.root), 'SIBAMBO_CLIENT_SLOT': 'claude-code'}

    def test_line_format_and_jakarta_date_file(self):
        now = datetime(2026, 12, 20, 18, 30, 1, 234567, tzinfo=timezone.utc)  # 21 December 01:30 in Jakarta
        log_local_call('read_brief', {'part': 'narrative'}, True, 1234, env=self.env, now=now)
        log_local_call('read_guide', {'topic': None}, False, 0, env=self.env, now=now)
        self.assertEqual([p.name for p in (self.root / 'local-calls').iterdir()], ['2026-12-21.jsonl'])
        raw = (self.root / 'local-calls/2026-12-21.jsonl').read_bytes()
        self.assertTrue(raw.endswith(b'\n') and b'\r' not in raw)
        first, second = [json.loads(line) for line in raw.decode('utf-8').splitlines()]
        self.assertEqual(first, {'t': '2026-12-21T01:30:01.234+07:00', 'slot': 'claude-code', 'pid': os.getpid(),
                                 'tool': 'read_brief', 'args': {'part': 'narrative'}, 'ok': True, 'bytes': 1234})
        self.assertEqual((second['tool'], second['args'], second['ok']), ('read_guide', {'topic': None}, False))

    def test_default_time_has_milliseconds_and_plus_seven(self):
        log_local_call('read_guide', {'topic': 'index'}, True, 1, env=self.env)
        file, = (self.root / 'local-calls').iterdir()
        self.assertRegex(json.loads(file.read_text(encoding='utf-8'))['t'], re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}\+07:00$'))

    def test_no_run_root_writes_nothing_and_oserror_is_swallowed(self):
        log_local_call('read_guide', {}, True, 1, env={})
        self.assertFalse(self.root.exists())
        with mock.patch('service.local_calls.Path.mkdir', side_effect=OSError('disk full')):
            log_local_call('read_guide', {}, True, 1, env=self.env)
        self.assertFalse(self.root.exists())


if __name__ == '__main__':
    unittest.main()
