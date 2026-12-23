"""SIB-EXP-ONBOARD-001 B-T1..B-T5: read_brief answers locally from SIBAMBO_BRIEF_ROOT."""
import json
import os
import tempfile
import unittest
from pathlib import Path

from service.brief_reader import MAX_JSON, MAX_MD, NARRATIVE, PARTS, brief_result, read_brief

BRIEF_ID = 'b-20261209-101500-ab12'
PNG = b'\x89PNG\r\n\x1a\n' + b'\x00\x00\x00\rIHDR' + b'\x00' * 32


NARRATIVE_TEXT = '# Brief desain — Rumah contoh\n\n## 1. Cerita pemilik (kata-kata asli)\n> langsung adem\n'


def make_brief(root: Path, *, parts=('profile', 'site', 'program', 'story', 'summary'), snapshot=True, narrative=True, brief_id=BRIEF_ID):
    d = root / brief_id
    d.mkdir(parents=True)
    (d / 'brief.json').write_text(json.dumps({'schemaVersion': 'brief-v1', 'briefId': brief_id, 'createdAt': '2026-12-09T10:15:00+07:00'}), encoding='utf-8')
    for name in parts:
        file, schemas = PARTS[name]
        (d / file).write_text(json.dumps({'schemaVersion': schemas[0], 'dataClass': 'dummy', 'marker': f'{name}-content'}), encoding='utf-8')
    if narrative:
        (d / NARRATIVE).write_bytes(NARRATIVE_TEXT.encode('utf-8'))
    if snapshot:
        (d / 'site-snapshot.png').write_bytes(PNG)
    (root / 'active.json').write_text(json.dumps({'schemaVersion': 'brief-active-v1', 'briefId': brief_id, 'activatedAt': '2026-12-09T10:20:00+07:00'}), encoding='utf-8')
    return d


def texts(result):
    return ' '.join(c.text for c in result.content if getattr(c, 'type', '') == 'text')


class BriefReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.env = {'SIBAMBO_BRIEF_ROOT': str(self.root)}

    def code(self, reply):
        self.assertFalse(reply['ok'])
        return reply['error']['code']

    # B-T1
    def test_no_env_or_missing_root_is_unavailable(self):
        self.assertEqual(self.code(read_brief('index', env={})), 'BRIEF_UNAVAILABLE')
        self.assertEqual(self.code(read_brief('index', env={'SIBAMBO_BRIEF_ROOT': str(self.root / 'nope')})), 'BRIEF_UNAVAILABLE')
        self.assertEqual(self.code(read_brief('everything', env={})), 'INVALID_REQUEST')

    # B-T2
    def test_no_active_json_is_unavailable(self):
        reply = read_brief('index', env=self.env)
        self.assertEqual(self.code(reply), 'BRIEF_UNAVAILABLE')
        self.assertIn('Mulai desain', reply['error']['message'])
        self.assertTrue(reply['error']['retryable'])

    # B-T3
    def test_valid_brief_index_and_every_json_part(self):
        make_brief(self.root, parts=('profile', 'site', 'program'), snapshot=False, narrative=False)
        index = read_brief(env=self.env)
        self.assertTrue(index['ok'])
        self.assertEqual(index['result']['briefId'], BRIEF_ID)
        self.assertEqual(index['result']['createdAt'], '2026-12-09T10:15:00+07:00')
        self.assertEqual(index['result']['activatedAt'], '2026-12-09T10:20:00+07:00')
        self.assertEqual(index['result']['parts'], {'narrative': 'missing', 'profile': 'present', 'site': 'present', 'program': 'present', 'story': 'missing', 'summary': 'missing', 'snapshot': 'missing'})
        for name in ('profile', 'site', 'program'):
            reply = read_brief(name, env=self.env)
            self.assertTrue(reply['ok'], name)
            self.assertEqual(reply['result']['part'], name)
            self.assertEqual(reply['result']['document']['marker'], f'{name}-content')
            self.assertEqual(json.loads(reply['result']['text'])['schemaVersion'], PARTS[name][1][0])
        missing = read_brief('summary', env=self.env)
        self.assertEqual(self.code(missing), 'NOT_FOUND')
        self.assertEqual(self.code(read_brief('snapshot', env=self.env)), 'NOT_FOUND')
        # no absolute path in any returned text
        roots = {str(self.root), self.root.as_posix(), str(self.root.resolve())}
        for name in ('index', 'narrative', 'profile', 'site', 'program', 'story', 'summary', 'snapshot', 'bogus'):
            result = brief_result(read_brief(name, env=self.env))
            blob = texts(result) + json.dumps(result.structured_content, ensure_ascii=False)
            for r in roots:
                self.assertNotIn(r, blob, name)
                self.assertNotIn(r.replace('\\', '\\\\'), blob, name)
        self.assertFalse(brief_result(read_brief('profile', env=self.env)).is_error)

    # B-T4
    def test_bad_id_wrong_schema_and_oversize_are_invalid_without_content(self):
        d = make_brief(self.root)
        active = self.root / 'active.json'
        for body in ({'schemaVersion': 'brief-active-v1', 'briefId': '../x'},
                     {'schemaVersion': 'brief-active-v2', 'briefId': BRIEF_ID},
                     {'schemaVersion': 'brief-active-v1', 'briefId': 'b-20261209-101500-AB12'}):
            active.write_text(json.dumps(body), encoding='utf-8')
            self.assertEqual(self.code(read_brief(env=self.env)), 'BRIEF_INVALID')
        active.write_text('not json', encoding='utf-8')
        self.assertEqual(self.code(read_brief(env=self.env)), 'BRIEF_INVALID')
        active.write_text(json.dumps({'schemaVersion': 'brief-active-v1', 'briefId': BRIEF_ID}), encoding='utf-8')

        (d / 'occupant-profile.json').write_text(json.dumps({'schemaVersion': 'site-context-v1', 'marker': 'secret-profile'}), encoding='utf-8')
        reply = read_brief('profile', env=self.env)
        self.assertEqual(self.code(reply), 'BRIEF_INVALID')
        self.assertNotIn('secret-profile', json.dumps(reply))
        (d / 'site-context.json').write_text('{"schemaVersion": "site-context-v1", "pad": "' + 'x' * MAX_JSON + '"}', encoding='utf-8')
        reply = read_brief('site', env=self.env)
        self.assertEqual(self.code(reply), 'BRIEF_INVALID')
        self.assertNotIn('xxxx', json.dumps(reply))
        (d / 'room-program.json').write_text('{broken', encoding='utf-8')
        self.assertEqual(self.code(read_brief('program', env=self.env)), 'BRIEF_INVALID')

    def test_linked_brief_folder_is_invalid_without_content(self):
        make_brief(self.root)
        active = self.root / 'active.json'
        other = Path(tempfile.mkdtemp(dir=os.environ.get('TEMP')))
        self.addCleanup(lambda: __import__('shutil').rmtree(other, ignore_errors=True))
        make_brief(other, brief_id='b-20261209-101500-cd34')
        link = self.root / 'b-20261209-101500-cd34'
        try:
            os.symlink(other / 'b-20261209-101500-cd34', link, target_is_directory=True)
        except (OSError, NotImplementedError):
            if os.name != 'nt':
                self.skipTest('symlinks are not available to this user')
            import _winapi  # Windows without symlink privilege: a junction is the same escape attempt
            _winapi.CreateJunction(str(other / 'b-20261209-101500-cd34'), str(link))
        active.write_text(json.dumps({'schemaVersion': 'brief-active-v1', 'briefId': 'b-20261209-101500-cd34'}), encoding='utf-8')
        reply = read_brief('profile', env=self.env)
        self.assertEqual(self.code(reply), 'BRIEF_INVALID')
        self.assertNotIn('profile-content', json.dumps(reply))

    # B-T5
    def test_snapshot_is_image_content_and_non_png_is_invalid(self):
        d = make_brief(self.root)
        result = brief_result(read_brief('snapshot', env=self.env))
        self.assertFalse(result.is_error)
        image = result.content[0]
        self.assertEqual(image.type, 'image')
        self.assertEqual(image.mime_type, 'image/png')
        import base64
        self.assertEqual(base64.b64decode(image.data), PNG)
        self.assertEqual(result.structured_content, {'ok': True, 'part': 'snapshot', 'mimeType': 'image/png', 'bytes': len(PNG)})
        self.assertIn('north up', result.content[1].text)
        (d / 'site-snapshot.png').write_bytes(b'GIF89a' + b'\x00' * 20)
        self.assertEqual(self.code(read_brief('snapshot', env=self.env)), 'BRIEF_INVALID')
        self.assertTrue(brief_result(read_brief('snapshot', env=self.env)).is_error)

    # B1
    def test_narrative_is_plain_text_and_structured_content_has_no_copy(self):
        d = make_brief(self.root)
        result = brief_result(read_brief('narrative', env=self.env))
        self.assertFalse(result.is_error)
        self.assertEqual([c.text for c in result.content], [NARRATIVE_TEXT])
        self.assertEqual(result.structured_content, {'ok': True, 'part': 'narrative', 'bytes': len(NARRATIVE_TEXT.encode('utf-8'))})
        self.assertNotIn(str(self.root), texts(result))
        self.assertEqual(read_brief(env=self.env)['result']['parts']['narrative'], 'present')
        (d / NARRATIVE).write_bytes(b'x' * MAX_MD)
        self.assertTrue(read_brief('narrative', env=self.env)['ok'])

    # B2
    def test_narrative_missing_too_large_or_not_utf8(self):
        d = make_brief(self.root, narrative=False)
        self.assertEqual(self.code(read_brief('narrative', env=self.env)), 'NOT_FOUND')
        for data in (b'x' * (MAX_MD + 1), b'secret-\xff\xfe'):
            (d / NARRATIVE).write_bytes(data)
            reply = read_brief('narrative', env=self.env)
            self.assertEqual(self.code(reply), 'BRIEF_INVALID')
            self.assertNotIn('secret-', json.dumps(reply))

    # B3
    def test_program_accepts_v1_and_v2_and_story_is_served(self):
        d = make_brief(self.root)
        for version in ('room-program-v1', 'room-program-v2'):
            (d / 'room-program.json').write_text(json.dumps({'schemaVersion': version}), encoding='utf-8')
            self.assertEqual(read_brief('program', env=self.env)['result']['document']['schemaVersion'], version)
        (d / 'room-program.json').write_text(json.dumps({'schemaVersion': 'room-program-v3'}), encoding='utf-8')
        self.assertEqual(self.code(read_brief('program', env=self.env)), 'BRIEF_INVALID')
        self.assertEqual(read_brief('story', env=self.env)['result']['document']['marker'], 'story-content')


if __name__ == '__main__':
    unittest.main()
