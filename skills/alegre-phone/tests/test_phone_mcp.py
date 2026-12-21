"""Alegre Phone scope, lock, cancellation and timeouts against fake WebDriverAgent.

No phone, WDA, iproxy or devicectl is touched: state lives in a temporary folder, the endpoint
points at the fake server, and devicectl is replaced where a tool would call it.

    python3 -m unittest discover -s skills/alegre-phone/tests -v
"""
import fcntl
import importlib.util
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parent.parent / 'scripts' / 'phone_mcp.py'
TEMP = tempfile.TemporaryDirectory(prefix='alegre-phone-test-')
STATE = TEMP.name
TEST_APP = 'com.example.shop.debug'
ENV = {'PHONE_USE_STATE': STATE, 'PHONE_UDID': 'FAKE-UDID', 'PHONE_USE_PORT': '1', 'SPEAK': 'off',
       'PHONE_USE_VOICE': 'off', 'PHONE_USE_IDLE_MINUTES': '0', 'PHONE_USE_SOURCE_TIMEOUT': '1',
       'PHONE_USE_LOCK_WAIT': '1', 'PHONE_USE_TEST_APP': TEST_APP, 'PHONE_USE_TEST_APP_NAME': 'Sample Shop'}
os.environ.update(ENV)

SOURCE = ('<XCUIElementTypeApplication type="XCUIElementTypeApplication" name="Sample Shop" label="Sample Shop" '
          f'bundleId="{TEST_APP}" x="0" y="0" width="390" height="844">'
          '<XCUIElementTypeButton type="XCUIElementTypeButton" label="Hello" name="Hello" '
          'x="10" y="10" width="100" height="40" enabled="true"/></XCUIElementTypeApplication>')


class FakeWDA(BaseHTTPRequestHandler):
    source_delay = 0.0
    bundle = TEST_APP
    posted = []

    def log_message(self, *_):
        pass

    def reply(self, value, **extra):
        body = json.dumps({'value': value, **extra}).encode()
        try:
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the client gave up (a timeout test)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/status':
            return self.reply({'ready': True})
        if path.endswith('/window/size'):
            return self.reply({'width': 390, 'height': 844})
        if path.endswith('/source'):
            time.sleep(FakeWDA.source_delay)
            return self.reply(SOURCE)
        if path == '/wda/locked':
            return self.reply(False)
        if path == '/wda/activeAppInfo':
            return self.reply({'bundleId': FakeWDA.bundle})
        self.send_error(404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)) or b'{}')
        FakeWDA.posted.append((self.path, body))
        if self.path == '/session':
            return self.reply({}, sessionId='S')
        if self.path.endswith('/element'):
            return self.reply({'ELEMENT': 'W'})
        if self.path.endswith(('/appium/settings', '/tap')):
            return self.reply({})
        self.send_error(404)


SERVER = ThreadingHTTPServer(('127.0.0.1', 0), FakeWDA)
SERVER.daemon_threads = True
threading.Thread(target=SERVER.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{SERVER.server_address[1]}'


def point_at_fake(state):
    Path(state, 'endpoint.json').write_text(json.dumps({'base': BASE, 'mjpeg': None, 'udid': 'FAKE-UDID'}))
    Path(state, 'session').write_text('S')


def physical_device(identifier, transport='wired'):
    return {'hardwareProperties': {'platform': 'iOS', 'reality': 'physical', 'udid': identifier},
            'connectionProperties': {'transportType': transport}}


point_at_fake(STATE)  # before the import: the server must never see the real endpoint
spec = importlib.util.spec_from_file_location('phone_mcp', SCRIPT)
mcp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mcp)
assert str(mcp.STATE) == STATE and mcp.endpoint()['base'] == BASE


def in_thread(fn, *args):
    out = {}

    def run():
        try:
            out['result'] = fn(*args)
        except Exception as e:  # noqa: BLE001
            out['error'] = e
    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t, out


class Base(unittest.TestCase):
    def setUp(self):
        point_at_fake(STATE)
        FakeWDA.source_delay = 0.0
        FakeWDA.bundle = TEST_APP
        FakeWDA.posted = []
        mcp.PREEMPT_WAIT = 0.3
        mcp._screens.update(until=float('-inf'), value=None, single=False, aimed=None)
        self.devicectl = mcp.devicectl_json
        mcp.devicectl_json = lambda *a, **k: (
            {'devices': [physical_device('FAKE-UDID')]} if a[:2] == ('list', 'devices')
            else {'passcodeRequired': True, 'unlockedSinceBoot': True}
        )

    def tearDown(self):
        mcp.devicectl_json = self.devicectl
        with mcp.LOCK.cond:
            holder = mcp.LOCK.holder
        if holder is not None:
            mcp.LOCK.release(holder)
        mcp.INFLIGHT.clear()
        mcp._consents.clear()


class LockTests(Base):
    def test_busy_error_names_the_holder_instead_of_blocking(self):
        tap = mcp.Op('phone_tap')
        mcp.LOCK.acquire(tap)
        t0 = time.time()
        with self.assertRaisesRegex(mcp.ToolError, r'busy: phone_tap since \d+s'):
            mcp.LOCK.acquire(mcp.Op('phone_observe'), wait=0.5)
        self.assertLess(time.time() - t0, 1.5)
        mcp.LOCK.release(tap)
        mcp.LOCK.acquire(mcp.Op('phone_observe'), wait=0.5)  # free again

    def test_holder_past_its_time_limit_is_taken_over(self):
        stuck = mcp.Op('phone_tap')
        stuck.started -= 1000
        mcp.LOCK.acquire(stuck)
        fresh = mcp.Op('phone_observe')
        mcp.LOCK.acquire(fresh, wait=5)
        self.assertIs(mcp.LOCK.holder, fresh)
        self.assertTrue(stuck.stop.is_set())
        mcp.LOCK.release(stuck)  # the stuck op finishing later does not free the new holder's lock
        self.assertIs(mcp.LOCK.holder, fresh)
        self.assertEqual(json.loads(mcp.LOCK.path.read_text())['tool'], 'phone_observe')

    def hold_in_other_process(self, started):
        code = ('import fcntl, json, os, sys, time\n'
                'fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o600)\n'
                'fcntl.flock(fd, fcntl.LOCK_EX)\n'
                'os.ftruncate(fd, 0)\n'
                'os.write(fd, json.dumps({"pid": os.getpid(), "tool": "phone_tap", "started": float(sys.argv[2]),'
                ' "max_s": 60}).encode())\n'
                'print("held", flush=True)\n'
                'time.sleep(30)\n')
        p = subprocess.Popen([sys.executable, '-c', code, str(mcp.LOCK.path), str(started)], stdout=subprocess.PIPE,
                             text=True)
        self.addCleanup(lambda: (p.kill(), p.wait(), p.stdout.close()))
        self.assertEqual(p.stdout.readline().strip(), 'held')
        return p

    def test_other_process_holder_is_named(self):
        p = self.hold_in_other_process(time.time())
        with self.assertRaisesRegex(mcp.ToolError, rf'busy: phone_tap since \d+s in another phone-use process \(pid {p.pid}\)'):
            mcp.LOCK.acquire(mcp.Op('phone_observe'), wait=0.3)
        self.assertEqual(mcp.LOCK.describe()['pid'], p.pid)

    def test_stale_lock_of_other_process_is_broken(self):
        self.hold_in_other_process(time.time() - 1000)
        op = mcp.Op('phone_observe')
        mcp.LOCK.acquire(op, wait=0.3)
        self.assertIs(mcp.LOCK.holder, op)
        self.assertTrue(any(e['step'] == 'lock_broken' for e in mcp.read_journal()))

    def test_phone_stop_clears_a_held_op(self):
        held = mcp.Op('phone_observe')
        mcp.LOCK.acquire(held)
        t0 = time.time()
        mcp.call('phone_stop', {})
        self.assertLess(time.time() - t0, 3)
        self.assertTrue(held.stop.is_set())
        self.assertIsNone(mcp.LOCK.holder)

    def test_status_answers_and_reports_the_held_op(self):
        held = mcp.Op('phone_tap')
        mcp.LOCK.acquire(held)
        t0 = time.time()
        status = json.loads(mcp.call('phone_status', {})[0]['text'])
        self.assertLess(time.time() - t0, 3)
        self.assertEqual(status['busy']['tool'], 'phone_tap')
        self.assertTrue(status['busy']['this_server'])
        self.assertIs(mcp.LOCK.holder, held)


class WaitTests(Base):
    def test_wait_for_lets_other_calls_in_and_a_newer_call_ends_it(self):
        t, out = in_thread(mcp.call, 'phone_wait_for', {'until': 'text', 'text': 'never', 'timeout': 30, 'interval': 1})
        time.sleep(0.5)
        t0 = time.time()
        tree = json.loads(mcp.call('phone_observe', {})[0]['text'])
        self.assertLess(time.time() - t0, 3)
        self.assertIn('Hello', [n['label'] for n in tree['nodes']])
        t.join(3)
        self.assertFalse(t.is_alive())
        self.assertIsInstance(out.get('error'), mcp.Cancelled)
        self.assertIn('superseded by phone_observe', str(out['error']))
        self.assertIsNone(mcp.LOCK.holder)

    def test_cancel_ends_wait_for_promptly(self):
        op = mcp.Op('phone_wait_for', rid=7)
        t, out = in_thread(mcp.call, 'phone_wait_for', {'until': 'text', 'text': 'never', 'timeout': 30, 'interval': 2}, op)
        time.sleep(0.5)
        t0 = time.time()
        mcp.cancel_request({'requestId': 7, 'reason': 'test'})
        t.join(3)
        self.assertLess(time.time() - t0, 2.5)
        self.assertIn('cancelled by the client', str(out.get('error')))
        self.assertTrue(op.client_cancelled)
        self.assertIsNone(mcp.LOCK.holder)

    def test_wait_for_sees_text(self):
        result = json.loads(mcp.call('phone_wait_for', {'until': 'text', 'text': 'hello', 'timeout': 5})[0]['text'])
        self.assertEqual(result['seen'], 'text')


class TimeoutTests(Base):
    def test_slow_screen_read_fails_fast_with_advice(self):
        FakeWDA.source_delay = 3
        t0 = time.time()
        with self.assertRaisesRegex(mcp.ToolError, 'phone_screenshot'):
            mcp.call('phone_observe', {})
        self.assertLess(time.time() - t0, 2.5)
        self.assertIsNone(mcp.LOCK.holder)

    def test_subprocess_timeout(self):
        t0 = time.time()
        with self.assertRaisesRegex(mcp.ToolError, 'did not finish within 0.5 s'):
            mcp.sh(['sleep', '5'], timeout=0.5)
        self.assertLess(time.time() - t0, 2)

    def test_missing_tool_is_a_tool_error(self):
        with self.assertRaisesRegex(mcp.ToolError, 'alegre-phone-no-such-tool could not start'):
            mcp.sh(['alegre-phone-no-such-tool'])

    def test_subprocess_stops_on_cancel(self):
        op = mcp.Op('phone_reboot')

        def run():
            mcp._ctx.op = op
            return mcp.sh(['sleep', '5'], timeout=60)
        t, out = in_thread(run)
        time.sleep(0.3)
        op.cancel('test')
        t.join(2)
        self.assertFalse(t.is_alive())
        self.assertIsInstance(out.get('error'), mcp.Cancelled)


class DeviceTests(Base):
    def test_requires_explicit_device_even_when_one_is_connected(self):
        with patch.dict(os.environ, PHONE_UDID=''):
            with self.assertRaisesRegex(mcp.ToolError, 'Set PHONE_UDID'):
                mcp.udid()

    def test_rejects_selected_wireless_device_when_a_different_phone_is_wired(self):
        devices = [physical_device('FAKE-UDID', 'wireless'), physical_device('OTHER-UDID')]
        with patch.object(mcp, 'devicectl_json', return_value={'devices': devices}):
            with self.assertRaisesRegex(mcp.ToolError, 'not connected by USB'):
                mcp.udid()
        self.assertEqual(mcp.udid(), 'FAKE-UDID')

    def test_rejects_cached_endpoint_for_a_different_device(self):
        with patch.dict(os.environ, PHONE_UDID='OTHER-UDID'):
            with self.assertRaisesRegex(mcp.ToolError, 'belongs to another device'):
                mcp.endpoint()

    def test_coredevice_transport_requires_a_private_ipv6_link(self):
        with patch.object(mcp, 'TRANSPORT', 'tunnel'):
            with patch.object(mcp, 'tunnel_ip', return_value='192.0.2.10'):
                with self.assertRaisesRegex(mcp.ToolError, 'private IPv6'):
                    mcp.pick_endpoint('FAKE-UDID')
            with patch.object(mcp, 'tunnel_ip', return_value='fd01::2'):
                self.assertEqual(mcp.pick_endpoint('FAKE-UDID'),
                                 ('fd01::2', 'http://[fd01::2]:8100', 'http://[fd01::2]:9100'))


class ScopeTests(Base):
    def test_missing_test_app_refuses_to_start_before_looking_for_device(self):
        with patch.object(mcp, 'TEST_APP', ''), patch.object(mcp, 'udid') as select:
            with self.assertRaisesRegex(mcp.ToolError, 'Set PHONE_USE_TEST_APP'):
                mcp.t_start({})
        select.assert_not_called()

    def test_only_test_app_accepts_input_by_default(self):
        mcp.call('phone_tap', {'x': 35, 'y': 25})
        self.assertEqual(FakeWDA.posted, [('/session/S/wda/tap', {'x': 35, 'y': 25})])
        FakeWDA.bundle = 'com.apple.Preferences'
        with self.assertRaisesRegex(mcp.ToolError, 'outside the configured test app'):
            mcp.call('phone_tap', {'x': 35, 'y': 25})
        self.assertEqual(len(FakeWDA.posted), 1)

    def test_additional_app_requires_session_consent_until_expiry_or_revocation(self):
        bundle = 'com.apple.Preferences'
        FakeWDA.bundle = bundle
        with self.assertRaisesRegex(mcp.ToolError, "person's own words"):
            mcp.call('phone_consent', {'bundle_id': bundle})
        with patch.object(mcp.time, 'monotonic', return_value=100):
            mcp.call('phone_consent', {'bundle_id': bundle, 'user_words': 'Yes, use Settings.', 'minutes': 1})
            mcp.call('phone_tap', {'x': 35, 'y': 25})
        with patch.object(mcp.time, 'monotonic', return_value=161):
            with self.assertRaisesRegex(mcp.ToolError, 'outside the configured test app'):
                mcp.call('phone_tap', {'x': 35, 'y': 25})
            mcp.call('phone_consent', {'bundle_id': bundle, 'user_words': 'Yes, use Settings.'})
            mcp.call('phone_revoke', {'bundle_id': bundle})
            with self.assertRaisesRegex(mcp.ToolError, 'outside the configured test app'):
                mcp.call('phone_tap', {'x': 35, 'y': 25})
        self.assertEqual(len(FakeWDA.posted), 1)

    def test_springboard_allows_only_tap_inside_the_test_apps_alert(self):
        FakeWDA.bundle = mcp.SPRINGBOARD
        alert = {'type': 'Alert', 'label': 'Allow “Sample Shop” to send notifications?', 'rect': [20, 20, 200, 100]}
        tree = {'nodes': [alert]}
        self.assertEqual(mcp.guard_mutation('S', tree, (35, 25)), mcp.SPRINGBOARD)
        with self.assertRaisesRegex(mcp.ToolError, 'outside the system alert'):
            mcp.guard_mutation('S', tree, (5, 5))
        with self.assertRaisesRegex(mcp.ToolError, 'Only taps inside a system alert'):
            mcp.guard_mutation('S', tree)
        alert['label'] = 'Allow “Another Shop” to send notifications?'
        with self.assertRaisesRegex(mcp.ToolError, 'cannot tell which app'):
            mcp.guard_mutation('S', tree, (35, 25))
        self.assertEqual(FakeWDA.posted, [])

    def test_passcode_prompt_refuses_keypad_input(self):
        passcode_tree = {'nodes': [{'type': 'StaticText', 'label': 'Enter Passcode', 'rect': [20, 20, 200, 100]}]}
        with patch.object(mcp, 'compact', return_value=passcode_tree):
            with self.assertRaisesRegex(mcp.ToolError, 'passcode prompt'):
                mcp.call('phone_tap', {'x': 35, 'y': 25})
        self.assertEqual(FakeWDA.posted, [])

    def test_secure_focused_field_refuses_typing(self):
        http = mcp.http

        def secure_field(method, path, *args, **kwargs):
            if path.endswith('/element/active'):
                return {'value': {'ELEMENT': 'password'}}
            if path.endswith('/element/password/attribute/type'):
                return {'value': 'XCUIElementTypeSecureTextField'}
            return http(method, path, *args, **kwargs)

        with patch.object(mcp, 'http', side_effect=secure_field):
            with self.assertRaisesRegex(mcp.ToolError, 'password field'):
                mcp.call('phone_type', {'text': 'fixture'})
        self.assertEqual(FakeWDA.posted, [])


class StdioTests(unittest.TestCase):
    """The real server process over stdin/stdout, as the agent host runs it."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='alegre-phone-stdio-')
        self.addCleanup(temp.cleanup)
        self.state = temp.name
        point_at_fake(self.state)
        self.proc = subprocess.Popen([sys.executable, str(SCRIPT)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, env=dict(os.environ, PHONE_USE_STATE=self.state))
        self.lines = queue.Queue()
        threading.Thread(target=lambda: [self.lines.put(json.loads(l)) for l in self.proc.stdout], daemon=True).start()

    def tearDown(self):
        self.proc.stdin.close()
        self.proc.wait(15)
        self.proc.stdout.close()

    def send(self, msg):
        self.proc.stdin.write(json.dumps({'jsonrpc': '2.0', **msg}) + '\n')
        self.proc.stdin.flush()

    def replies(self, seconds):
        got, end = {}, time.time() + seconds
        while time.time() < end:
            try:
                r = self.lines.get(timeout=max(0.01, end - time.time()))
                got[r.get('id')] = r
            except queue.Empty:
                break
        return got

    def test_cancelled_wait_for_frees_the_phone_and_sends_no_reply(self):
        self.send({'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18'}})
        self.assertIn(1, self.replies(3))
        self.send({'id': 2, 'method': 'tools/call', 'params': {'name': 'phone_wait_for', 'arguments': {
            'until': 'text', 'text': 'never', 'timeout': 60, 'interval': 1}}})
        self.send({'id': 3, 'method': 'ping'})
        self.assertIn(3, self.replies(1))  # stdin is read while the wait runs
        self.send({'method': 'notifications/cancelled', 'params': {'requestId': 2, 'reason': 'TaskStop'}})
        t0 = time.time()
        self.send({'id': 4, 'method': 'tools/call', 'params': {'name': 'phone_observe', 'arguments': {}}})
        got = self.replies(4)
        self.assertIn(4, got)
        self.assertLess(time.time() - t0, 4.5)
        self.assertNotIn('isError', got[4]['result'], got[4])
        self.assertNotIn(2, got)  # no response to a cancelled request
        fd = os.open(Path(self.state, 'operation.lock'), os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # nobody holds the phone now
        finally:
            os.close(fd)

    def test_abandoned_wait_for_does_not_block_the_next_call(self):
        """TaskStop without a cancel notification: the next call still runs and ends the wait."""
        self.send({'id': 1, 'method': 'tools/call', 'params': {'name': 'phone_wait_for', 'arguments': {
            'until': 'text', 'text': 'never', 'timeout': 60, 'interval': 1}}})
        time.sleep(0.5)
        self.send({'id': 2, 'method': 'tools/call', 'params': {'name': 'phone_observe', 'arguments': {}}})
        got = self.replies(4)
        self.assertIn(2, got)
        self.assertIn(1, got)
        self.assertIn('superseded by phone_observe', got[1]['result']['content'][0]['text'])


def duo(lit):
    """CoreDevice's displays on an iPhone Duo: the outer (primary) screen and the inner one, turned landscape."""
    return {'displays': [
        {'uniqueId': 'outer', 'primary': True, 'active': lit == 'outer', 'pointScale': 3,
         'bounds': [[0, 0], [1398, 2034]], 'currentOrientation': 'rot0'},
        {'uniqueId': 'inner', 'primary': False, 'active': lit == 'inner', 'pointScale': 3,
         'bounds': [[0, 0], [2007, 2853]], 'currentOrientation': 'rot90'}]}


class DuoTests(Base):
    def lit(self, which):
        other = mcp.devicectl_json
        mcp.devicectl_json = lambda *a, **k: duo(which) if a[:3] == ('device', 'info', 'displays') else other(*a, **k)

    def test_open_duo_reads_and_taps_the_inner_screen(self):
        self.lit('inner')
        tree = mcp.read_screen('S')
        self.assertEqual((tree['posture'], tree['size']), ('open', [951, 669]))  # not the app's unturned frame
        mcp.call('phone_tap', {'x': 903, 'y': 464})
        self.assertIn(('/session/S/appium/settings', {'settings': {'activeAppDetectionPoint': '467,679'}}),
                      FakeWDA.posted)
        self.assertEqual(FakeWDA.posted[-1], ('/session/S/wda/element/W/tap', {'x': 903, 'y': 464}))

    def test_closed_duo_keeps_wdas_own_detection_and_taps(self):
        self.lit('outer')
        self.assertEqual(mcp.read_screen('S')['posture'], 'closed')
        mcp.call('phone_tap', {'x': 35, 'y': 25})
        self.assertIn(('/session/S/appium/settings', {'settings': {'activeAppDetectionPoint': '233,339'}}),
                      FakeWDA.posted)
        self.assertEqual(FakeWDA.posted[-1], ('/session/S/wda/tap', {'x': 35, 'y': 25}))

    def test_screenshot_without_wda_captures_the_lit_screen(self):
        self.lit('inner')
        calls = []

        def capture(args, timeout=60, env=None):
            calls.append(args)
            Path(args[args.index('--destination') + 1]).write_bytes(b'')
            return ''
        with patch.object(mcp, 'sh', capture):
            mcp.screenshot_png()  # the fake WDA has no /screenshot, like a stopped helper
        self.assertEqual(calls[0][-2:], ['--display-unique-id', 'inner'])

    def test_one_screen_phone_is_asked_once(self):
        asked = []
        mcp.devicectl_json = lambda *a, **k: asked.append(a) or {'displays': [{}]}
        self.assertIsNone(mcp.screens())
        mcp._screens['until'] = float('-inf')
        self.assertIsNone(mcp.screens())
        self.assertEqual(len(asked), 1)

    def test_coredevice_failure_is_not_asked_again_for_a_minute(self):
        asked = []

        def fail(*a, **k):
            asked.append(a)
            raise mcp.ToolError('devicectl failed')
        mcp.devicectl_json = fail
        with patch.object(mcp.time, 'monotonic', return_value=100):
            self.assertIsNone(mcp.screens())
            self.assertIsNone(mcp.screens())
        with patch.object(mcp.time, 'monotonic', return_value=161):
            self.assertIsNone(mcp.screens())
        self.assertEqual(len(asked), 2)

    def test_one_screen_phone_foreground_opens_no_session(self):
        mcp.devicectl_json = lambda *a, **k: {'displays': [{}]}
        (Path(STATE) / 'session').unlink()
        self.assertEqual(mcp.foreground(), TEST_APP)
        self.assertEqual(FakeWDA.posted, [])


if __name__ == '__main__':
    unittest.main()
