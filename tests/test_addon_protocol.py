"""Official MCP stdio client -> TCP discovery -> ASGI scripted Editor (no LLM)."""
import asyncio
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

from mcp import Client, StdioServerParameters
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from service.bridge import bridge_call_addon
from service.local_demo import LocalDemo
from service.tools import OwnerApi
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
NAMES = {'read_guide', 'describe_scene', 'describe_element', 'query_region', 'measure',
         'check_model', 'get_floor_plan', 'edit_model', 'model_ops', 'undo', 'read_brief', 'render_view'}


def make_demo():
    return LocalDemo(project='addon-test', port=8765, owner_secret='s' * 40,
                     editor_origins=('http://localhost:5175',), clients=('codex',), no_record=True)


def hello(demo):
    actor = demo.host.actor('local', demo.project)
    return {'type': 'HELLO', **demo.host.drafts.issue_ticket(actor), 'projectId': demo.project,
            'epoch': None, 'lastAppliedRevision': 0, 'lastRenderedRevision': 0}


class BridgeTimeoutTests(unittest.TestCase):
    def test_transport_timeout_warns_that_a_write_might_still_finish(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'private/bridge-codex.json'
            path.parent.mkdir()
            path.write_text(json.dumps({'addr': '127.0.0.1:8765', 'secret': 'a' * 64,
                                        'project': 'addon-test', 'epoch': 'epoch', 'slot': 'codex'}))
            with patch('service.bridge.socket.create_connection', side_effect=TimeoutError):
                reply = bridge_call_addon('edit_model', {'changes': []}, tmp, 'codex', 'a' * 32)
            self.assertEqual(reply['error']['code'], 'EDITOR_TIMEOUT')
            self.assertIn('describe_scene', reply['error']['nextAction'])


class AddonProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_official_client_exact_inventory_roundtrip_and_offline_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            demo = make_demo()
            demo.start_bridges()
            try:
                demo.write_client_files(Path(tmp))
                params = StdioServerParameters(command=sys.executable, args=['-m', 'service.stdio_bridge'], cwd=str(ROOT),
                    env={**os.environ, 'PYTHONPATH': str(ROOT), 'SIBAMBO_LOCAL_RUN_ROOT': tmp, 'SIBAMBO_CLIENT_SLOT': 'codex'})
                with TestClient(demo.app, base_url='http://127.0.0.1:8765') as http:
                    async with Client(params) as client:
                        tools = (await client.list_tools()).tools
                        self.assertEqual({t.name for t in tools}, NAMES)
                        self.assertTrue(all(len(t.description) <= 2048 for t in tools))
                        guide = await client.call_tool('read_guide', {})
                        self.assertFalse(guide.is_error)
                        offline = await client.call_tool('describe_scene', {})
                        self.assertEqual(offline.structured_content['error']['code'], 'EDITOR_OFFLINE')
                        with http.websocket_connect('ws://127.0.0.1:8765/agent', headers={'origin': 'http://localhost:5175'}) as ws:
                            ws.send_json(hello(demo))
                            for _ in range(100):
                                if demo.relay.primary is not None:
                                    break
                                await asyncio.sleep(.01)
                            self.assertIsNotNone(demo.relay.primary)
                            pending = asyncio.create_task(client.call_tool('describe_scene', {'limit': 7}))
                            call = await asyncio.to_thread(ws.receive_json)
                            self.assertEqual(call['tool'], 'describe_scene')
                            self.assertEqual(call['slot'], 'codex')
                            self.assertEqual(call['args']['limit'], 7)
                            ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True,
                                          'result': {'revision': 12, 'text': 'Owner selection: none'}})
                            result = await pending
                            self.assertEqual(result.structured_content['revision'], 12)
                            # Add-on result payload may be text as well as a dict; preserve it.
                            pending = asyncio.create_task(client.call_tool('get_floor_plan', {'moduleId': 'house/ground'}))
                            call = await asyncio.to_thread(ws.receive_json)
                            ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True, 'result': 'Floor plan pending'})
                            result = await pending
                            self.assertIn('Floor plan pending', result.content[0].text)
                            pending = asyncio.create_task(client.call_tool('get_floor_plan', {'moduleId': 'house/ground', 'format': 'svg'}))
                            call = await asyncio.to_thread(ws.receive_json)
                            large = 'x' * (1024 * 1024 + 512)
                            ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True, 'result': large})
                            result = await pending
                            self.assertEqual(result.structured_content['result'], large)
                            pending = asyncio.create_task(client.call_tool('render_view', {'view': 'eye', 'position': [1, 2, 1.6], 'target': [4, 2, 1.6]}))
                            call = await asyncio.to_thread(ws.receive_json)
                            self.assertEqual((call['tool'], call['args']['view'], call['args']['position'], call['args']['edges']), ('render_view', 'eye', [1, 2, 1.6], True))
                            ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True,
                                          'result': {'revision': 13, 'mimeType': 'image/jpeg', 'bytes': 3, 'image': 'QUJD'}})
                            result = await pending
                            self.assertFalse(result.is_error)
                            self.assertEqual((result.content[0].type, result.content[0].data, result.content[0].mime_type), ('image', 'QUJD', 'image/jpeg'))
                            self.assertEqual(result.structured_content, {'ok': True, 'revision': 13, 'mimeType': 'image/jpeg', 'bytes': 3})
                            self.assertNotIn('QUJD', result.content[1].text)
                            pending = asyncio.create_task(client.call_tool('render_view', {}))
                            call = await asyncio.to_thread(ws.receive_json)
                            ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True, 'result': {'revision': 13}})
                            result = await pending
                            self.assertTrue(result.is_error)
                        (Path(tmp) / 'private/bridge-codex.json').unlink()
                        offline = await client.call_tool('describe_scene', {})
                        self.assertEqual(offline.structured_content['error']['code'], 'SERVICE_OFFLINE')
                        self.assertFalse((await client.call_tool('read_guide', {'topic': 'errors'})).is_error)
                        missing = await client.call_tool('read_guide', {'topic': '../../auth'})
                        self.assertEqual(missing.structured_content['error']['code'], 'NOT_FOUND')
            finally:
                demo.stop()

    async def test_read_brief_works_with_the_service_stopped(self):
        """B-T6: official MCP client, no relay running, brief answered locally from SIBAMBO_BRIEF_ROOT."""
        from tests.test_brief_reader import BRIEF_ID, NARRATIVE_TEXT, PNG, make_brief
        with tempfile.TemporaryDirectory() as run_root, tempfile.TemporaryDirectory() as brief_root:
            make_brief(Path(brief_root))
            params = StdioServerParameters(command=sys.executable, args=['-m', 'service.stdio_bridge'], cwd=str(ROOT),
                env={**os.environ, 'PYTHONPATH': str(ROOT), 'SIBAMBO_LOCAL_RUN_ROOT': run_root, 'SIBAMBO_CLIENT_SLOT': 'codex',
                     'SIBAMBO_BRIEF_ROOT': brief_root})
            async with Client(params) as client:
                tools = (await client.list_tools()).tools
                self.assertEqual(len(tools), 12)
                self.assertEqual({t.name for t in tools}, NAMES)
                offline = await client.call_tool('describe_scene', {})
                self.assertEqual(offline.structured_content['error']['code'], 'SERVICE_OFFLINE')
                index = await client.call_tool('read_brief', {})
                self.assertFalse(index.is_error)
                self.assertEqual(index.structured_content['briefId'], BRIEF_ID)
                site = await client.call_tool('read_brief', {'part': 'site'})
                self.assertEqual(site.structured_content['document']['schemaVersion'], 'site-context-v1')
                snap = await client.call_tool('read_brief', {'part': 'snapshot'})
                self.assertEqual(snap.content[0].type, 'image')
                bad = await client.call_tool('read_brief', {'part': 'secrets'})
                self.assertEqual(bad.structured_content['error']['code'], 'INVALID_REQUEST')
                narrative = await client.call_tool('read_brief', {'part': 'narrative'})
                self.assertEqual(narrative.content[0].text, NARRATIVE_TEXT)
                guide = await client.call_tool('read_guide', {'topic': 'design-process'})
                self.assertFalse(guide.is_error)
            # CP2: both local reads are visible to the owner, without their content.
            logs = list((Path(run_root) / 'local-calls').glob('*.jsonl'))
            self.assertEqual(len(logs), 1)
            raw = logs[0].read_text(encoding='utf-8')
            calls = [json.loads(line) for line in raw.splitlines()]
            self.assertEqual([(c['tool'], c['args'], c['ok'], c['slot']) for c in calls[-2:]], [
                ('read_brief', {'part': 'narrative'}, True, 'codex'), ('read_guide', {'topic': 'design-process'}, True, 'codex')])
            self.assertEqual(calls[-2]['bytes'], len(NARRATIVE_TEXT.encode('utf-8')))
            self.assertNotIn('langsung adem', raw)

    async def test_bad_discovery_never_connects_outside_loopback_or_reads_oversized_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'private/bridge-codex.json'
            path.parent.mkdir()
            for body in ({'addr': 'example.com:1234', 'secret': 'a' * 64, 'project': 'x', 'epoch': 'x', 'slot': 'codex'},
                         {'addr': '127.0.0.1:1'}, [], 'x' * 4097):
                path.write_text(json.dumps(body))
                reply = bridge_call_addon('measure', {}, tmp, 'codex', 'a' * 32)
                self.assertEqual(reply['error']['code'], 'SERVICE_OFFLINE')
            reply = bridge_call_addon('measure', {}, tmp, '../../escape', 'a' * 32)
            self.assertEqual(reply['error']['code'], 'SERVICE_OFFLINE')


class AgentHandshakeTests(unittest.TestCase):
    def test_wrong_project_expired_revoked_and_consumed_tickets_fail_closed(self):
        demo = make_demo()
        try:
            socket = demo.app
            # A valid owner ticket for a different project must not hijack this relay.
            OwnerApi(demo.host).open(demo.owner, 'other-project')
            actor = demo.host.actor('local', 'other-project')
            other = {'type': 'HELLO', **demo.host.drafts.issue_ticket(actor), 'projectId': 'other-project',
                     'epoch': None, 'lastAppliedRevision': 0, 'lastRenderedRevision': 0}
            with self.assertRaises(ValueError):
                socket._consume(other)
            valid = hello(demo)
            channel, _ = socket._consume(valid)
            with self.assertRaises(ValueError):
                socket._consume(valid)
            stale = hello(demo)
            channel.authority += 1
            with self.assertRaises(ValueError):
                socket._consume(stale)
            expired = hello(demo)
            import hashlib
            key = hashlib.sha256(expired['ticket'].encode()).hexdigest()
            _, channel, authority = demo.host.drafts.tickets[key]
            demo.host.drafts.tickets[key] = (0, channel, authority)
            with self.assertRaises(ValueError):
                socket._consume(expired)
        finally:
            demo.stop()

    def test_origin_host_query_ticket_replay_and_legacy_primary_is_untouched(self):
        demo = make_demo()
        try:
            with TestClient(demo.app, base_url='http://127.0.0.1:8765') as client:
                for path, headers in [('/agent', {'origin': 'http://evil.test'}),
                                      ('/agent?ticket=secret', {'origin': 'http://localhost:5175'}),
                                      ('/agent', {'origin': 'http://localhost:5175', 'host': 'evil.test'})]:
                    with self.assertRaises(WebSocketDisconnect):
                        with client.websocket_connect(path, headers=headers):
                            pass
                ticket = hello(demo)
                with client.websocket_connect('ws://127.0.0.1:8765/agent', headers={'origin': 'http://localhost:5175'}) as ws:
                    ws.send_json(ticket)
                    import time
                    for _ in range(100):
                        if demo.relay.primary is not None:
                            break
                        time.sleep(.01)
                    self.assertIsNotNone(demo.relay.primary)
                    # A deterministic round trip establishes that HELLO was consumed.
                    pending = asyncio.run_coroutine_threadsafe(demo.relay.call('codex', 'a' * 32, 'measure', {}), demo.relay.loop)
                    call = ws.receive_json()
                    ws.send_json({'type': 'agent_result', 'id': call['id'], 'ok': True, 'result': {}})
                    self.assertTrue(pending.result(2)['ok'])
                    channel = demo.host.drafts.channel(demo.host.actor('local', demo.project))
                    self.assertIsNone(channel.primary)
                    with client.websocket_connect('ws://127.0.0.1:8765/agent', headers={'origin': 'http://localhost:5175'}) as replay:
                        replay.send_json(ticket)
                        with self.assertRaises(WebSocketDisconnect):
                            replay.receive_json()
        finally:
            demo.stop()
