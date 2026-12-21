"""Read-only access to the owner's confirmed SILABS design brief (SIB-EXP-ONBOARD-001 C-B2).

Answered locally in the stdio process like read_guide: no relay, no Editor. The brief root comes from
env SIBAMBO_BRIEF_ROOT; active.json there names the brief the owner confirmed with "Mulai desain".
No returned string ever contains an absolute path.
"""
import base64
import json
import os
import re
from pathlib import Path

from mcp_types import CallToolResult, ImageContent, TextContent
from service import errors
from service.addon_tools import as_addon_result

PARTS = {
    'profile': ('occupant-profile.json', ('occupant-profile-v1',)),
    'site': ('site-context.json', ('site-context-v1',)),
    'program': ('room-program.json', ('room-program-v1', 'room-program-v2')),
    'story': ('owner-story.json', ('owner-story-v1',)),
    'summary': ('brief-summary.json', ('brief-summary-v1',)),
}
NARRATIVE = 'design-brief.md'
SNAPSHOT = 'site-snapshot.png'
BRIEF_ID = re.compile(r'^b-\d{8}-\d{6}-[0-9a-f]{4}$')
MAX_JSON = 256 * 1024
MAX_PNG = 2 * 1024 * 1024
MAX_MD = 64 * 1024
MAX_ACTIVE = 4 * 1024
PNG_MAGIC = b'\x89PNG\r\n\x1a\n'
SNAPSHOT_TEXT = 'Site snapshot: north up, lot outlined, road side highlighted, scale bar bottom-left.'


def _fail(code, message):
    return {'ok': False, 'error': errors.error_body(code, message)}


def _invalid(message='The brief is not valid.'):
    return _fail('BRIEF_INVALID', message)


def _ok(result, text):
    return {'ok': True, 'result': {**result, 'text': text}}


def _read_json(path, limit):
    """Parsed JSON or None when the file is too large or not JSON. OSError propagates."""
    if path.stat().st_size > limit:
        return None
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError):
        return None


def read_brief(part='index', env=os.environ):
    if part not in PARTS and part not in ('index', 'narrative', 'snapshot'):
        return _fail('INVALID_REQUEST', 'part must be one of index, narrative, profile, site, program, story, summary, snapshot')
    root_text = env.get('SIBAMBO_BRIEF_ROOT', '')
    try:
        if not root_text or not Path(root_text).is_dir():
            return _fail('BRIEF_UNAVAILABLE', 'No brief root is configured; ask the owner to start the launcher with a brief root and finish the SILABS onboarding.')
        root = Path(root_text)
        active_path = root / 'active.json'
        if not active_path.is_file():
            return _fail('BRIEF_UNAVAILABLE', 'The owner has not confirmed a brief yet (Mulai desain).')
        active = _read_json(active_path, MAX_ACTIVE)
        if not isinstance(active, dict) or active.get('schemaVersion') != 'brief-active-v1' \
                or not isinstance(active.get('briefId'), str) or not BRIEF_ID.match(active['briefId']):
            return _invalid('active.json is not a valid brief-active-v1 record.')
        brief_id = active['briefId']
        d = root / brief_id
        if d.is_symlink() or not d.is_dir() or d.resolve().parent != root.resolve():
            return _invalid('The active brief folder is missing or not a plain folder inside the brief root.')

        if part == 'index':
            meta = None
            if (d / 'brief.json').is_file():
                meta = _read_json(d / 'brief.json', MAX_JSON)
            created = meta.get('createdAt') if isinstance(meta, dict) and isinstance(meta.get('createdAt'), str) else None
            parts = {'narrative': 'present' if (d / NARRATIVE).is_file() else 'missing'}
            parts.update({name: ('present' if (d / file).is_file() else 'missing') for name, (file, _schemas) in PARTS.items()})
            parts['snapshot'] = 'present' if (d / SNAPSHOT).is_file() else 'missing'
            result = {'briefId': brief_id, 'createdAt': created,
                      'activatedAt': active.get('activatedAt') if isinstance(active.get('activatedAt'), str) else None,
                      'parts': parts}
            return _ok(result, json.dumps(result, ensure_ascii=False, indent=2))

        if part == 'narrative':
            path = d / NARRATIVE
            if not path.is_file():
                return _fail('NOT_FOUND', 'This brief has no readable text yet; ask the owner to press Mulai desain again, or read the detail parts.')
            if path.stat().st_size > MAX_MD:
                return _invalid('The design brief text is too large.')
            data = path.read_bytes()
            try:
                text = data.decode('utf-8')
            except UnicodeDecodeError:
                return _invalid('The design brief text is not UTF-8.')
            return {'ok': True, 'part': 'narrative', 'bytes': len(data), '_text': text}

        if part == 'snapshot':
            path = d / SNAPSHOT
            if not path.is_file():
                return _fail('NOT_FOUND', 'This part of the brief was not saved; the owner may have skipped the stage.')
            if path.stat().st_size > MAX_PNG:
                return _invalid('The site snapshot is too large.')
            data = path.read_bytes()
            if data[:8] != PNG_MAGIC:
                return _invalid('The site snapshot is not a PNG image.')
            return {'ok': True, 'part': 'snapshot', 'mimeType': 'image/png', 'bytes': len(data), '_png': data}

        file, schemas = PARTS[part]
        path = d / file
        if not path.is_file():
            return _fail('NOT_FOUND', 'This part of the brief was not saved; the owner may have skipped the stage.')
        doc = _read_json(path, MAX_JSON)
        if not isinstance(doc, dict) or doc.get('schemaVersion') not in schemas:
            return _invalid(f'The {part} part is too large, not JSON, or not {" / ".join(schemas)}.')
        return _ok({'part': part, 'document': doc}, json.dumps(doc, ensure_ascii=False, indent=2))
    except OSError:
        return _invalid('Brief file could not be read.')


def brief_result(reply):
    if reply.get('ok') and '_png' in reply:
        png = reply['_png']
        structured = {k: v for k, v in reply.items() if k != '_png'}
        return CallToolResult(
            content=[ImageContent(type='image', data=base64.b64encode(png).decode('ascii'), mime_type='image/png'),
                     TextContent(type='text', text=SNAPSHOT_TEXT)],
            structured_content=structured, is_error=False)
    if reply.get('ok') and '_text' in reply:
        structured = {k: v for k, v in reply.items() if k != '_text'}
        return CallToolResult(content=[TextContent(type='text', text=reply['_text'])], structured_content=structured, is_error=False)
    return as_addon_result(reply)
