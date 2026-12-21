#!/usr/bin/env python3
"""Alegre Phone: an MCP server that lets an agent drive a real, USB-connected iPhone.

Hands come from Appium WebDriverAgent (BSD-3-Clause; built by setup.sh, patched so both of its
ports bind to one address: the phone's loopback, or its end of the CoreDevice tunnel). Eyes and meters come from Apple's own devicectl and xctrace.
Input only runs while an allowlisted app is in front; any other app needs a time-limited
consent recorded after the person says yes in chat. Passcodes and password fields are never
typed. The adapter sends tool results to its host and has no telemetry.
Python standard library only, newline-delimited JSON-RPC over stdio.

CLI for sessions where the MCP tools are not loaded:
    python3 phone_mcp.py phone_status
    python3 phone_mcp.py phone_tap '{"x": 200, "y": 400}'
"""
import base64
import fcntl
import ipaddress
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from pathlib import Path

STATE = Path(os.environ.get('PHONE_USE_STATE', Path.home() / '.local/share/alegre-phone')).expanduser()
WDA_DIR = STATE / 'WebDriverAgent'
LOCAL_PORT = int(os.environ.get('PHONE_USE_PORT', '18100'))
DEVICE_PORT = 8100
MJPEG_PORT = 9100
# How the Mac reaches WDA: "usbmux" (iproxy to WDA bound on the phone's loopback) or "tunnel"
# (WDA bound to the phone's end of the CoreDevice tunnel that Xcode keeps over the cable).
# "auto" uses usbmux when usbmuxd lists the phone, else the tunnel (macOS 27 lists none).
TRANSPORT = os.environ.get('PHONE_USE_TRANSPORT', 'auto')

# The project identifies one test build. Every other app requires explicit session consent.
TEST_APP = os.environ.get('PHONE_USE_TEST_APP', '').strip()
TEST_APP_NAME = os.environ.get('PHONE_USE_TEST_APP_NAME', '').strip()
MAX_CONSENT_MINUTES = 120
SPRINGBOARD = 'com.apple.springboard'
MAX_NODES = 200

os.umask(0o077)  # screenshots, videos, traces and logs are private to this user
STATE.mkdir(parents=True, exist_ok=True)
os.chmod(STATE, 0o700)
# Consent never carries to a fresh process or MCP session.
_consents = {}
_consent_lock = threading.Lock()


class ToolError(Exception):
    pass


class Cancelled(ToolError):
    pass


# ---------- one action at a time, and every action can be stopped ----------
# Each tools/call runs on its own thread as an Op. The phone lock (in this process and, through
# operation.lock, across processes) is taken with a short wait and a clear "busy" error instead of
# blocking. The waits (phone_wait, phone_wait_for) take it only for each poll. Every WDA request,
# subprocess and sleep checks the op's cancel flag, which notifications/cancelled, phone_stop,
# phone_start or a newer call sets, so a stopped call ends at its next step and frees the lock.

LOCK_WAIT = float(os.environ.get('PHONE_USE_LOCK_WAIT', '10'))
PREEMPT_WAIT = 5.0  # phone_stop / phone_start wait this long for a stopped op before taking over
STALE_GRACE = 30.0  # an op past its own time limit by this much is stuck
NO_LOCK = {'phone_status', 'phone_say', 'phone_checkpoint', 'phone_consent', 'phone_revoke'}
WAITS = {'phone_wait', 'phone_wait_for'}  # take the lock per poll; any newer phone call ends them
PREEMPT = {'phone_stop', 'phone_start'}
# Upper bound of each tool's own run time (its HTTP and subprocess timeouts added up).
OP_MAX = {'phone_start': 150, 'phone_stop': 60, 'phone_observe': 75, 'phone_screenshot': 90, 'phone_type': 300,
          'phone_launch': 120, 'phone_wait': 45, 'phone_wait_for': 330, 'phone_record_stop': 30,
          'phone_reboot': 2700, 'phone_resume': 2000, 'phone_measure_stop': 800}
OP_MAX_DEFAULT = 60
_ctx = threading.local()
INFLIGHT = {}  # id(op) -> Op, every tool call running in this process


class Op:
    def __init__(self, tool, rid=None):
        self.tool, self.rid = tool, rid
        self.started = time.time()
        self.max_s = OP_MAX.get(tool, OP_MAX_DEFAULT)
        self.stop = threading.Event()
        self.reason = ''
        self.client_cancelled = False

    def cancel(self, reason):
        if not self.stop.is_set():
            self.reason = reason
            self.stop.set()

    def check(self):
        if self.stop.is_set():
            raise Cancelled(f'{self.tool} stopped: {self.reason}.')

    def age(self):
        return time.time() - self.started

    def stale(self):
        return self.age() > self.max_s + STALE_GRACE


def current_op():
    return getattr(_ctx, 'op', None)


def check_cancel():
    op = current_op()
    if op is not None:
        op.check()


def pause(seconds):
    """time.sleep that a cancel ends at once."""
    op = current_op()
    if op is None:
        time.sleep(max(0.0, seconds))
    elif op.stop.wait(max(0.0, seconds)):
        op.check()


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


class PhoneLock:
    """The phone, one op at a time: a holder in this process plus flock(operation.lock) across processes.

    The lock file names its holder (pid, tool, start, time limit), so a busy error can say who holds
    it, and a holder whose pid is gone or that is past its own time limit is broken instead of waited on."""

    def __init__(self, path):
        self.path = Path(path)
        self.cond = threading.Condition()
        self.holder = None
        self.fd = None

    def _info(self, op):
        return json.dumps({'pid': os.getpid(), 'tool': op.tool, 'started': op.started, 'max_s': op.max_s}).encode()

    def _other(self, fd):
        """Who holds the lock file (another process); stale when it is gone or past its time limit."""
        try:
            info = json.loads(os.pread(fd, 4096, 0) or b'{}')
        except (OSError, ValueError):
            info = {}
        if not isinstance(info, dict) or not info.get('tool'):  # an older phone-use writes nothing
            info = {'tool': 'an older phone-use', 'started': os.fstat(fd).st_mtime, 'max_s': max(OP_MAX.values())}
        pid = info.get('pid')
        age = time.time() - float(info.get('started') or 0)
        dead = isinstance(pid, int) and pid != os.getpid() and not pid_alive(pid)
        return {'tool': info['tool'], 'pid': pid, 'for_s': round(age), 'this_server': False,
                'stale': dead or age > float(info.get('max_s') or OP_MAX_DEFAULT) + STALE_GRACE}

    def _flock(self, op):
        """Take the cross-process lock: None when taken, else the other holder."""
        other = None
        for _ in range(3):
            fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                other = self._other(fd)
                os.close(fd)
                if not other['stale']:
                    return other
                try:  # the holder died or is stuck: a fresh file is a fresh lock
                    os.unlink(self.path)
                except FileNotFoundError:
                    pass
                journal('lock_broken', holder=other['tool'], pid=other['pid'], held_s=other['for_s'])
                continue
            try:
                same = os.fstat(fd).st_ino == os.stat(self.path).st_ino
            except FileNotFoundError:
                same = False
            if not same:  # someone broke this file while we opened it
                os.close(fd)
                continue
            os.ftruncate(fd, 0)
            os.pwrite(fd, self._info(op), 0)
            self.fd = fd
            return None
        return other or {'tool': 'unknown', 'pid': None, 'for_s': 0, 'this_server': False, 'stale': False}

    def _take(self, op):
        self.holder = op
        if self.fd is not None:
            os.ftruncate(self.fd, 0)
            os.pwrite(self.fd, self._info(op), 0)

    @staticmethod
    def _busy(h):
        who = '' if h['this_server'] else (f' in another phone-use process (pid {h["pid"]})' if h.get('pid')
                                          else ' in another phone-use process')
        fix = 'phone_stop stops it' if h['this_server'] else 'phone_status shows it'
        return ToolError(f'busy: {h["tool"]} since {h["for_s"]}s{who}. Try again shortly; {fix}.')

    def acquire(self, op, wait=LOCK_WAIT, preempt=False):
        deadline = time.time() + wait
        takeover_at = None
        with self.cond:
            while True:
                op.check()
                now = time.time()
                h = self.holder
                if h is None:
                    other = self._flock(op)
                    if other is None:
                        self.holder = op
                        return
                    if now >= deadline:
                        raise self._busy(other)
                elif h.stale() or h.stop.is_set() or preempt:
                    if h.stale():
                        h.cancel('stuck past its time limit')
                    elif preempt:
                        h.cancel(f'stopped by {op.tool}')
                    takeover_at = takeover_at or now + PREEMPT_WAIT
                    if now >= takeover_at:  # its next step sees the cancel; it can no longer act
                        self._take(op)
                        return
                    if not preempt and now >= deadline:
                        raise self._busy({'tool': h.tool, 'for_s': round(h.age()), 'this_server': True})
                elif now >= deadline:
                    raise self._busy({'tool': h.tool, 'for_s': round(h.age()), 'this_server': True})
                self.cond.wait(0.1)

    def release(self, op):
        with self.cond:
            if self.holder is not op:
                return  # taken over; the new holder owns the file lock now
            self.holder = None
            if self.fd is not None:
                try:
                    os.ftruncate(self.fd, 0)
                    fcntl.flock(self.fd, fcntl.LOCK_UN)
                finally:
                    os.close(self.fd)
                    self.fd = None
            self.cond.notify_all()

    @contextmanager
    def hold(self, op, wait=LOCK_WAIT, preempt=False):
        self.acquire(op, wait, preempt)
        try:
            yield
        finally:
            self.release(op)

    def describe(self):
        """Who holds the phone right now, for phone_status (never waits)."""
        with self.cond:
            h = self.holder
        if h is not None:
            return {'tool': h.tool, 'for_s': round(h.age()), 'this_server': True, 'stale': h.stale(),
                    'stopping': h.stop.is_set()}
        try:
            fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
        except OSError:
            return None
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
            return None
        except BlockingIOError:
            return self._other(fd)
        finally:
            os.close(fd)


LOCK = PhoneLock(STATE / 'operation.lock')


@contextmanager
def turn(wait=LOCK_WAIT):
    """The phone lock for one step of a wait; the wait itself never holds it."""
    with LOCK.hold(current_op(), wait):
        yield


# ---------- voice cues (on-device speech; nothing leaves the Mac) ----------
# Spoken only when the person's hands are needed: passcode, unlock, consent in chat. Under six
# words, the action and not the reason, only what is possible right now, never screen content.
# Goes through an optional local `speak` helper when it exists, else macOS `say`.
# SPEAK=off, ~/.config/speak/off or PHONE_USE_VOICE=off mutes it; PHONE_USE_VOICE=<name> picks a voice.

VOICE = os.environ.get('PHONE_USE_VOICE', 'auto')
VOICE_RATE = os.environ.get('PHONE_USE_VOICE_RATE', '185')
_spoken = {}


def muted():
    return (VOICE == 'off' or os.environ.get('SPEAK', 'on') == 'off'
            or (Path.home() / '.config/speak/off').exists() or sys.platform != 'darwin')


def speak_helper():
    found = shutil.which('speak')
    if found:
        return found
    local = Path.home() / '.local/bin/speak'
    return str(local) if os.access(local, os.X_OK) else None


def best_voice():
    try:
        listing = subprocess.run(['say', '-v', '?'], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    voices = [re.split(r'\s+(?=[a-z]{2}_[A-Z]{2}\b)', line.strip())[0].strip()
              for line in listing.splitlines() if ' en_' in line]
    for tier in ('(Premium)', '(Enhanced)'):
        for v in voices:
            if tier in v:
                return v
    return None  # the system default voice


def speak(text, every=30):
    """Say a short cue without blocking. The same cue is not repeated within `every` seconds."""
    if muted() or time.time() - _spoken.get(text, 0) < every:
        return False
    _spoken[text] = time.time()
    helper = speak_helper() if VOICE == 'auto' else None
    if helper:
        args = [helper, text]
    else:
        voice = best_voice() if VOICE == 'auto' else VOICE
        args = ['say', '-r', VOICE_RATE] + (['-v', voice] if voice else []) + ['--', text]
    try:  # stdout must stay clean: it carries the JSON-RPC stream
        subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


# ---------- shell helpers ----------

def sh(args, timeout=60, env=None):
    """Run a command to completion, killed after timeout s or as soon as the op is cancelled."""
    check_cancel()
    try:
        p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, env=env, start_new_session=True)
    except OSError as e:
        raise ToolError(f'{args[0]} could not start: {e.strerror or e}') from e
    deadline = time.time() + timeout
    while True:
        try:
            out, err = p.communicate(timeout=0.25)
            break
        except subprocess.TimeoutExpired:
            op = current_op()
            stopped = op is not None and op.stop.is_set()
            if stopped or time.time() >= deadline:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except OSError:
                    p.kill()
                p.communicate()
                if stopped:
                    op.check()
                raise ToolError(f'{" ".join(args[:3])} did not finish within {timeout:g} s.')
    if p.returncode != 0:
        raise ToolError(f'{args[0]} failed: {(err or out).strip()[-600:]}')
    return out


def devicectl_json(*args, timeout=30):
    with tempfile.NamedTemporaryFile(suffix='.json', dir=STATE, delete=False) as f:
        out = f.name
    try:
        sh(['xcrun', 'devicectl', *args, '--quiet', '--json-output', out], timeout=timeout)
        return json.loads(Path(out).read_text())['result']
    finally:
        Path(out).unlink(missing_ok=True)


def wired_udid(device):
    hw = device.get('hardwareProperties', {})
    conn = device.get('connectionProperties', {})
    if hw.get('platform') == 'iOS' and hw.get('reality') == 'physical' and conn.get('transportType') == 'wired':
        return hw.get('udid')
    return None


def udid():
    selected = os.environ.get('PHONE_UDID', '').strip()
    if not selected:
        raise ToolError('Set PHONE_UDID to the approved wired device’s Xcode identifier.')
    devices = devicectl_json('list', 'devices', timeout=10).get('devices', [])
    if any(wired_udid(device) == selected for device in devices):
        return selected
    raise ToolError('The selected device is not connected by USB. Check the cable and unlock the device.')


def usbmux_sees(dev):
    try:
        return dev in subprocess.run(['idevice_id', '-l'], capture_output=True, text=True, timeout=10).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        return False


def tunnel_ip(dev):
    """The phone's address on the CoreDevice tunnel (a point-to-point link to this Mac only)."""
    for attempt in range(2):
        for d in devicectl_json('list', 'devices').get('devices', []):
            if wired_udid(d) == dev:
                c = d.get('connectionProperties', {})
                if c.get('tunnelState') == 'connected' and c.get('tunnelIPAddress'):
                    return c['tunnelIPAddress']
        if attempt == 0:
            devicectl_json('device', 'info', 'details', '--device', dev, timeout=60)  # brings the tunnel up
    raise ToolError('No CoreDevice tunnel to the phone. Unlock it, check the cable, open Xcode > Devices, try again.')


def pick_endpoint(dev):
    """Returns (bind address on the phone, WDA base URL, MJPEG URL or None when iproxy is needed)."""
    if TRANSPORT == 'usbmux' or (TRANSPORT == 'auto' and usbmux_sees(dev)):
        return '127.0.0.1', f'http://127.0.0.1:{LOCAL_PORT}', None
    ip = tunnel_ip(dev)
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        raise ToolError('CoreDevice did not report a valid cable-tunnel address.') from None
    if address not in ipaddress.IPv6Network('fc00::/7'):
        raise ToolError('CoreDevice did not report a private IPv6 cable-tunnel address.')
    return ip, f'http://[{ip}]:{DEVICE_PORT}', f'http://[{ip}]:{MJPEG_PORT}'


def endpoint():
    try:
        current = json.loads((STATE / 'endpoint.json').read_text())
    except (OSError, ValueError):
        raise ToolError('No WebDriverAgent session. Call phone_start first.') from None
    if current.get('udid') != os.environ.get('PHONE_UDID', '').strip():
        raise ToolError('The stored WebDriverAgent session belongs to another device.')
    return current


def xctestrun():
    try:
        built_for = (STATE / 'build-device').read_text().strip()
    except OSError:
        built_for = None
    if built_for != os.environ.get('PHONE_UDID', '').strip():
        raise ToolError('Build WebDriverAgent for the selected device with scripts/setup.sh first.')
    # Xcode's build-location preference puts Products under DerivedData/ or next to the project.
    runs = sorted([*WDA_DIR.glob('DerivedData/Build/Products/*.xctestrun'), *WDA_DIR.glob('Build/Products/*.xctestrun')],
                  key=lambda p: p.stat().st_mtime)
    if not runs:
        raise ToolError('WebDriverAgent is not built. Run scripts/setup.sh from the alegre-phone skill first.')
    return runs[-1]


PROCS = {}  # name -> Popen started by this server process
EXPECT = {'wda': ('xcodebuild',), 'iproxy': ('iproxy',), 'iproxy-mjpeg': ('iproxy',),
          'ffmpeg': ('ffmpeg',), 'xctrace': ('xctrace', 'xcrun')}


def ps(pid, field):
    try:
        return subprocess.run(['ps', '-p', str(pid), '-o', f'{field}='], capture_output=True, text=True,
                              timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ''


def started_at(pid):
    return ps(pid, 'lstart')


def spawn(name, args, env=None):
    proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=open(STATE / f'{name}.log', 'w'),
                            stderr=subprocess.STDOUT, env=env, start_new_session=True)
    PROCS[name] = proc
    (STATE / f'{name}.pid').write_text(json.dumps({'pid': proc.pid, 'started': started_at(proc.pid)}))
    return proc


def alive(name):
    proc = PROCS.get(name)
    if proc is not None:
        return proc.pid if proc.poll() is None else None
    try:  # left by an earlier run: trust the pid only if the same process still holds it
        rec = json.loads((STATE / f'{name}.pid').read_text())
        pid, started = int(rec['pid']), rec['started']
    except (OSError, ValueError, KeyError, TypeError):
        return None
    comm = ps(pid, 'comm')
    same = comm and os.path.basename(comm).startswith(EXPECT[name]) and started and started_at(pid) == started
    return pid if same else None


def kill(name, sig=signal.SIGTERM, wait=5.0):
    pid = alive(name)
    if pid:
        for target in (lambda: os.killpg(pid, sig), lambda: os.kill(pid, sig)):
            try:
                target()
                break
            except OSError:
                continue
        deadline = time.time() + wait
        while time.time() < deadline and alive(name):
            time.sleep(0.2)
        if alive(name):
            try:
                os.killpg(pid, signal.SIGKILL)
            except OSError:
                pass
            if name in PROCS:
                try:
                    PROCS[name].wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
    PROCS.pop(name, None)
    (STATE / f'{name}.pid').unlink(missing_ok=True)
    return bool(pid)


# ---------- WebDriverAgent HTTP ----------

# Never route loopback traffic through a system proxy (Proxyman would answer instead of WDA).
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class WDATimeout(ToolError):
    pass


def http(method, path, body=None, timeout=15):
    """One WDA request, bounded by timeout s; refused once the op is cancelled."""
    check_cancel()
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(endpoint()['base'] + path, data=data, method=method, headers={'Content-Type': 'application/json'})
    try:
        with _opener.open(req, timeout=timeout) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            message = json.loads(raw or b'{}').get('value', {}).get('message', e.reason)
        except (ValueError, AttributeError):
            message = f'{e.code} {e.reason}: {raw[:200]!r}'
        raise ToolError(f'WDA {method} {path}: {message}')
    except (socket.timeout, TimeoutError) as e:
        raise WDATimeout(f'WDA {method} {path.split("?")[0]} did not answer within {timeout:g} s ({e}).')
    except (urllib.error.URLError, ConnectionError, OSError) as e:
        if isinstance(getattr(e, 'reason', None), (socket.timeout, TimeoutError)):
            raise WDATimeout(f'WDA {method} {path.split("?")[0]} did not answer within {timeout:g} s.')
        raise ToolError(f'WebDriverAgent is not reachable ({e}). Call phone_start first.')


def wda_ready():
    try:
        return bool(http('GET', '/status', timeout=2).get('value', {}).get('ready'))
    except Cancelled:
        raise
    except ToolError:
        return False


def session():
    sid_file = STATE / 'session'
    if sid_file.exists():
        sid = sid_file.read_text().strip()
        try:
            http('GET', f'/session/{sid}/window/size', timeout=5)
            return sid
        except Cancelled:
            raise
        except ToolError:
            pass
    caps = {'capabilities': {'alwaysMatch': {'shouldWaitForQuiescence': False, 'shouldTerminateApp': False,
                                             'waitForIdleTimeout': 0, 'maxTypingFrequency': 30}}}
    sid = http('POST', '/session', caps, timeout=30)['sessionId']
    http('POST', f'/session/{sid}/appium/settings', {'settings': {
        'waitForIdleTimeout': 0, 'animationCoolOffTimeout': 0, 'snapshotMaxDepth': 50}})
    sid_file.write_text(sid)
    return sid


# ---------- screens (an iPhone Duo has an outer and an inner screen; one is lit) ----------

_screens = {'until': float('-inf'), 'value': None, 'single': False, 'aimed': None}


def screens():
    """The lit screen in points, the posture it implies, and the outer (primary) screen. None on a one-screen
    phone or when CoreDevice cannot tell. Asked at most once a second, once a minute after a failure, and never
    again once it lists a single screen."""
    if _screens['single']:
        return None
    if time.monotonic() < _screens['until']:
        return _screens['value']
    try:
        found = devicectl_json('device', 'info', 'displays', '--device', os.environ.get('PHONE_UDID', '').strip(),
                               timeout=15).get('displays') or []
    except ToolError:
        found = None
    value = None
    if found is not None and len(found) < 2:
        _screens['single'] = True
    elif found:
        def describe(d):
            (_, _), (w, h) = d['bounds']
            scale = d.get('pointScale') or 1
            turned = d.get('currentOrientation') in ('rot90', 'rot270')
            return {'id': d.get('uniqueId'), 'size': [round((h if turned else w) / scale), round((w if turned else h) / scale)],
                    'outer': bool(d.get('primary')), 'lit': bool(d.get('active'))}
        all_ = [describe(d) for d in found]
        lit = next((s for s in all_ if s['lit']), None)
        outer = next((s for s in all_ if s['outer']), all_[0])
        value = {'posture': 'dark' if lit is None else 'closed' if lit['outer'] else 'open',
                 'lit': lit, 'outer': outer}
    _screens.update(until=time.monotonic() + (60 if found is None else 1), value=value)
    return value


def aim(sid):
    """Points WDA's active-app detection at the lit screen (no-op on a one-screen phone).

    WDA finds the app in front by hit-testing one point, and only the outer screen answers hit tests. While the
    inner screen is lit, a point past the outer screen's corner finds nothing and WDA takes the most recently
    active app instead: the one on the inner screen. Closed, the outer screen's centre is WDA's own default."""
    s = screens()
    if not s or not s['lit']:
        return s
    ow, oh = s['outer']['size']
    point = f'{ow // 2},{oh // 2}' if s['posture'] == 'closed' else f'{ow + 1},{oh + 1}'
    if _screens['aimed'] != (sid, point):
        http('POST', f'/session/{sid}/appium/settings', {'settings': {'activeAppDetectionPoint': point}})
        _screens['aimed'] = (sid, point)
    return s


def gesture_path(sid):
    """Where coordinate taps and drags go. On an open iPhone Duo, a point taken relative to the app lands on the
    dark outer screen; taken relative to the app's window (origin 0,0, same points as the tree) it lands right."""
    s = screens()
    if not s or s['posture'] != 'open':
        return f'/session/{sid}/wda'
    window = http('POST', f'/session/{sid}/element', {'using': 'class name', 'value': 'XCUIElementTypeWindow'})['value']
    return f'/session/{sid}/wda/element/{window.get("ELEMENT") or next(iter(window.values()))}'


def foreground():
    if screens():
        aim(session())
    return http('GET', '/wda/activeAppInfo').get('value', {}).get('bundleId', '')


def ensure_unlocked():
    if http('GET', '/wda/locked').get('value'):
        speak('Unlock your iPhone, please.')
        raise ToolError('The phone is locked. Ask the person to unlock it. Never type the passcode.')


# ---------- screen reading ----------

SOURCE_TIMEOUT = float(os.environ.get('PHONE_USE_SOURCE_TIMEOUT', '15'))


def source_xml(sid):
    aim(sid)
    try:
        return http('GET', f'/session/{sid}/source?format=xml&excluded_attributes=visible,accessible',
                    timeout=SOURCE_TIMEOUT)['value']
    except WDATimeout:
        raise WDATimeout(f'Reading the screen took longer than {SOURCE_TIMEOUT:g} s (a long web page in Safari does '
                         'this; WDA finishes that read in the background before it answers the next request). Use '
                         'phone_screenshot and tap by x/y, or scroll to a shorter part of the page and observe again.')


def compact(xml_text, limit=MAX_NODES, size=None):
    """size: the lit screen in points. WDA gives a turned app its unturned frame (669x951 on a landscape 951x669)."""
    root = ET.fromstring(xml_text)
    app = root if root.tag.endswith('Application') else root.find('.//*[@type="XCUIElementTypeApplication"]')
    vw = float(app.get('width', 0)) if app is not None else 0
    vh = float(app.get('height', 0)) if app is not None else 0
    if size:
        vw, vh = size
    nodes, total = [], 0
    for el in root.iter():
        kind = (el.get('type') or el.tag).replace('XCUIElementType', '')
        if kind in ('Application', 'Window', 'Other') and not el.get('label') and not el.get('name'):
            continue
        label, name, value = el.get('label'), el.get('name'), el.get('value')
        if not (label or name or value) and kind not in ('Alert', 'Sheet', 'Button', 'TextField', 'SecureTextField'):
            continue
        try:
            x, y, w, h = (float(el.get(k, 0)) for k in ('x', 'y', 'width', 'height'))
        except ValueError:
            continue
        if w <= 0 or h <= 0 or x + w <= 0 or y + h <= 0 or (vw and x >= vw) or (vh and y >= vh):
            continue
        total += 1
        if len(nodes) >= limit:
            continue
        node = {'i': len(nodes), 'type': kind, 'label': label or name}
        if name and name != label:
            node['id'] = name
        if value and value not in (label, name) and kind != 'SecureTextField':
            node['value'] = value
        if el.get('enabled') == 'false':
            node['enabled'] = False
        node['rect'] = [round(x), round(y), round(w), round(h)]
        nodes.append(node)
    return {'bundle': app.get('bundleId') if app is not None else None, 'size': [vw, vh],
            'nodes': nodes, 'total': total, 'truncated': total > len(nodes)}


def read_screen(sid, limit=MAX_NODES):
    xml_text = source_xml(sid)  # aims WDA at the lit screen first
    s = screens()
    lit = s and s['lit']
    tree = compact(xml_text, limit, lit and lit['size'])
    if s:
        tree['posture'] = s['posture']
    return tree


def screenshot_png():
    """WDA screenshot (fast) or devicectl (works without WDA). Returns the PNG path."""
    png = STATE / 'screen.png'
    try:
        png.write_bytes(base64.b64decode(http('GET', '/screenshot', timeout=20)['value']))
    except Cancelled:
        raise
    except ToolError:
        # devicectl captures the outer screen unless told otherwise: black while an iPhone Duo is open.
        s = screens()
        which = ['--display-unique-id', s['lit']['id']] if s and s['lit'] and s['lit']['id'] else []
        sh(['xcrun', 'devicectl', 'device', 'capture', 'screenshot', '--device', udid(), '--destination', str(png),
            *which], timeout=45)
    os.chmod(png, 0o600)
    return png


def pixel_size(path):
    dims = sh(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(path)], timeout=15)
    w, h = (int(v) for v in re.findall(r'pixel(?:Width|Height): (\d+)', dims))
    return w, h


def screenshot_jpeg():
    """Returns (jpeg bytes, png size, jpeg size)."""
    png = screenshot_png()
    jpg = STATE / 'screen.jpg'
    sh(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '75', '-Z', '1400', str(png), '--out', str(jpg)], timeout=20)
    os.chmod(jpg, 0o600)
    return jpg.read_bytes(), pixel_size(png), pixel_size(jpg)


# ---------- guardrails ----------

PASSCODE_RE = re.compile(r'\b(enter|type|confirm|verify)\b[^|]{0,30}\bpasscode\b', re.I)


def passcode_screen(tree):
    """A passcode prompt is on screen (lock screen, Settings, a system sheet).

    Digits there are entered by tapping keypad buttons, so taps are refused too, except Cancel."""
    nodes = tree['nodes']
    if any(PASSCODE_RE.search(n.get('label') or '') for n in nodes):
        return True
    if any(n['type'] == 'SecureTextField' and 'passcode' in (n.get('label') or '').lower() for n in nodes):
        return True
    keypad = [n for n in nodes if n['type'] == 'Button' and re.match(r'^\d(\s|$)', n.get('label') or '')]
    return len(keypad) >= 10


def refuse_passcode(tree, point=None):
    if not passcode_screen(tree):
        return
    if point is not None:
        x, y = point
        for n in tree['nodes']:
            rx, ry, rw, rh = n['rect']
            if (n['type'] == 'Button' and (n.get('label') or '').lower() in ('cancel', 'back')
                    and rx <= x <= rx + rw and ry <= y <= ry + rh):
                return
    speak('Type your passcode on the phone.', every=60)
    raise ToolError('Refused: a passcode prompt is on screen. Never enter a passcode, by typing or by tapping the '
                    'keypad. Ask the person to type it, or tap Cancel.')


def consents():
    with _consent_lock:
        now = time.monotonic()
        return {bundle for bundle, until in _consents.items() if until > now}


def require_test_app():
    if not TEST_APP or TEST_APP == SPRINGBOARD or ',' in TEST_APP:
        raise ToolError('Set PHONE_USE_TEST_APP to the project’s test build bundle ID.')


def require_consent(bundle):
    if bundle not in consents():
        speak('This app needs your OK in chat.', every=120)
        raise ToolError(f'{bundle or "This app"} is outside the configured test app {TEST_APP}. Ask the person in chat '
                        'whether you may act in it, and why. Only after a clear yes, call phone_consent with the '
                        'bundle id and their exact words.')


def check_app(bundle):
    require_test_app()
    if bundle != TEST_APP:
        require_consent(bundle)


def alert_owner(label):
    names = re.findall(r'[“"]([^”"]+)[”"]', label or '')
    return TEST_APP if TEST_APP_NAME and set(names) == {TEST_APP_NAME} else ''


def guard_mutation(sid, tree=None, point=None):
    """Allow input only in allowed (or consented) apps, or as a tap inside a system alert raised over one.

    A tap can still race an app switch that happens in the milliseconds after this check.
    Typing is bound to the checked element instead (see t_type)."""
    bundle = foreground()
    ensure_unlocked()
    if bundle != SPRINGBOARD:
        check_app(bundle)
        return bundle
    tree = tree or read_screen(sid)
    alerts = [n for n in tree['nodes'] if n['type'] == 'Alert']
    if not alerts or point is None:
        raise ToolError('Input refused on the home screen. Only taps inside a system alert are allowed.')
    x, y = point
    hit = [n for n in alerts if n['rect'][0] <= x <= n['rect'][0] + n['rect'][2]
           and n['rect'][1] <= y <= n['rect'][1] + n['rect'][3]]
    if not hit:
        raise ToolError('Input refused: the tap is outside the system alert.')
    owner = alert_owner(hit[0].get('label'))
    if not owner:
        raise ToolError(f'Input refused: cannot tell which app raised this alert ({hit[0].get("label")!r}).')
    check_app(owner)
    return bundle


def t_consent(args):
    require_test_app()
    bundle = (args.get('bundle_id') or '').strip()
    words = (args.get('user_words') or '').strip()
    if not bundle or bundle == SPRINGBOARD:
        raise ToolError('Pass the bundle_id of the app the person approved.')
    if len(words) < 2:
        raise ToolError("Pass the person's own words that approved acting in this app.")
    minutes = max(1, min(int(args.get('minutes', 30)), MAX_CONSENT_MINUTES))
    with _consent_lock:
        _consents[bundle] = time.monotonic() + minutes * 60
    journal('consent', bundle=bundle, minutes=minutes, user_words=words)
    return {'allowed': bundle, 'minutes': minutes,
            'note': 'Never type credentials into this app; the person signs in themselves.'}


def t_revoke(args):
    bundle = args.get('bundle_id')
    with _consent_lock:
        if bundle:
            _consents.pop(bundle, None)
        else:
            _consents.clear()
    journal('consent_revoked', bundle=bundle or 'all')
    return {'consented': sorted(consents())}


# ---------- tools ----------

def busy_report():
    me = current_op()
    running = [{'tool': o.tool, 'for_s': round(o.age()), **({'stopping': o.reason} if o.stop.is_set() else {})}
               for o in list(INFLIGHT.values()) if o is not me]
    return {'busy': LOCK.describe(), 'in_flight': running}


def t_status(_):
    """Never takes the phone lock, so it answers while another call is stuck."""
    out = busy_report()
    dev = udid()
    lock = devicectl_json('device', 'info', 'lockState', '--device', dev, timeout=20)
    out.update({'udid': dev, 'passcode_required': lock.get('passcodeRequired'),
                'unlocked_since_boot': lock.get('unlockedSinceBoot'), 'wda_running': wda_ready(),
                'allowed_apps': [TEST_APP] if TEST_APP else [], 'consented_apps': sorted(consents()),
                'system_ui': 'test-app-alerts-only',
                'measuring': bool(alive('xctrace')), 'journal': read_journal()[-5:]})
    two = screens()
    if two:  # an iPhone Duo: closed lights the outer screen, open (or half open) the inner one
        out['posture'], out['lit_screen_points'] = two['posture'], two['lit'] and two['lit']['size']
    if out['wda_running']:
        out['wda'] = endpoint()['base']
        out['locked'] = http('GET', '/wda/locked', timeout=5).get('value')
        # Raw, so status never opens a session; WDA keeps the detection point the last tool call aimed.
        out['foreground'] = http('GET', '/wda/activeAppInfo', timeout=5).get('value', {}).get('bundleId', '')
    if out['busy'] and out['busy'].get('stale'):
        out['note'] = 'The phone lock is held past its time limit; the next call breaks it, phone_stop clears it.'
    return out


def t_start(_):
    require_test_app()
    dev = udid()
    if alive('wda'):
        endpoint()  # stop the existing helper first if the device changed
        if wda_ready():
            return {'ready': True, 'note': 'already running'}
    run = xctestrun()
    # Both WDA ports bind to one address only (the patch covers the video port): never the phone's Wi-Fi.
    bind, base, mjpeg = pick_endpoint(dev)
    for name in ('iproxy-mjpeg', 'iproxy', 'wda'):
        kill(name)
    (STATE / 'endpoint.json').write_text(json.dumps({'base': base, 'mjpeg': mjpeg, 'udid': dev}))
    env = dict(os.environ, TEST_RUNNER_USE_IP=bind, TEST_RUNNER_USE_PORT=str(DEVICE_PORT),
               TEST_RUNNER_MJPEG_SERVER_PORT=str(MJPEG_PORT))
    try:
        xb = spawn('wda', ['xcodebuild', 'test-without-building', '-xctestrun', str(run),
                           '-destination', f'id={dev}'], env=env)
        speak('Type your passcode on the phone.')
        if mjpeg is None:
            spawn('iproxy', ['iproxy', f'{LOCAL_PORT}:{DEVICE_PORT}', '-u', dev, '-s', '127.0.0.1'])
        deadline = time.time() + 120
        while time.time() < deadline:
            if wda_ready():
                (STATE / 'session').unlink(missing_ok=True)
                session()
                speak('Thanks. I am in.')
                return {'ready': True, 'wda': base, 'foreground': foreground()}
            if xb.poll() is not None:
                tail = (STATE / 'wda.log').read_text()[-1200:]
                hint = ''
                if 'automation mode' in tail.lower() or 'ui automation' in tail.lower():
                    speak('Passcode prompt timed out.')
                    hint = (' Check Settings > Developer > Enable UI Automation, then watch the phone and'
                            ' type the passcode when iOS asks.')
                raise ToolError('WebDriverAgent exited before it was ready.' + hint + '\n' + tail)
            pause(2)
        raise ToolError('WebDriverAgent did not become ready in 120 s. Is the phone unlocked?')
    except Exception:
        t_stop({})
        raise


def t_stop(_):
    stopped = []
    if alive('ffmpeg'):
        kill('ffmpeg', signal.SIGINT, wait=10)  # SIGINT lets ffmpeg finish the mp4
        stopped.append('ffmpeg')
    for name in ('iproxy-mjpeg', 'iproxy', 'wda'):
        if kill(name):
            stopped.append(name)
    (STATE / 'session').unlink(missing_ok=True)
    return {'stopped': stopped, 'measuring': bool(alive('xctrace')),
            'note': 'Nothing listens on the phone now. A running measurement continues until phone_measure_stop.'}


def t_observe(args):
    require_test_app()
    sid = session()
    tree = read_screen(sid, min(int(args.get('max_nodes', MAX_NODES)), 500))
    content = [{'type': 'text', 'text': json.dumps(tree, ensure_ascii=False)}]
    if args.get('screenshot'):
        jpg, _, (jw, jh) = screenshot_jpeg()
        vw, vh = tree['size']
        content.append({'type': 'text', 'text': json.dumps({'image_px': [jw, jh],
                        'pixel_to_point': [round(vw / jw, 4), round(vh / jh, 4)] if vw else None})})
        content.append({'type': 'image', 'data': base64.b64encode(jpg).decode(), 'mimeType': 'image/jpeg'})
    return content


def t_screenshot(args):
    require_test_app()
    jpg, (pw, ph), (jw, jh) = screenshot_jpeg()
    info = {'device_px': [pw, ph], 'image_px': [jw, jh]}
    two = screens()
    if two:
        info['posture'] = two['posture']
    if args.get('path'):
        dest = Path(args['path']).expanduser()
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(STATE / 'screen.png', dest)
        os.chmod(dest, 0o600)
        info['saved'] = str(dest)
    return [{'type': 'text', 'text': json.dumps(info)},
            {'type': 'image', 'data': base64.b64encode(jpg).decode(), 'mimeType': 'image/jpeg'}]


INTERACTIVE = {'Button', 'TextField', 'SearchField', 'SecureTextField', 'Cell', 'Link', 'Switch', 'Key', 'Tab'}


def find(tree, query, index=None):
    q = query.lower()
    hits = [n for n in tree['nodes'] if q in (n.get('label') or '').lower() or q == (n.get('id') or '').lower()]
    exact = [n for n in hits if (n.get('label') or '').lower() == q or (n.get('id') or '').lower() == q]
    hits = exact or hits
    if not hits:
        raise ToolError(f'No element matches "{query}". Call phone_observe with screenshot=true and tap by x/y.')
    if index is not None:
        if not 0 <= int(index) < len(hits):
            raise ToolError(f'index {index} out of range: {len(hits)} match(es) for "{query}".')
        return hits[int(index)]
    if len(hits) > 1:
        # A control and its own text label share a name; when every match sits inside one
        # element, they are the same target. Prefer the control.
        def inside(a, b):
            x, y, w, h = a['rect']
            bx, by, bw, bh = b['rect']
            return bx <= x + w / 2 <= bx + bw and by <= y + h / 2 <= by + bh
        outer = [o for o in hits if all(inside(n, o) for n in hits)]
        if outer:
            controls = [n for n in hits if n['type'] in INTERACTIVE]
            return controls[0] if controls else outer[0]
        raise ToolError('Ambiguous target, pass index: ' + json.dumps(
            [{'index': k, 'type': n['type'], 'label': n.get('label'), 'rect': n['rect']} for k, n in enumerate(hits[:10])]))
    return hits[0]


def t_tap(args):
    sid = session()
    tree = read_screen(sid, 500)
    if 'target' in args:
        n = find(tree, args['target'], args.get('index'))
        x, y, w, h = n['rect']
        x, y = x + w / 2, y + h / 2
    else:
        x, y = float(args['x']), float(args['y'])
    refuse_passcode(tree, (x, y))
    guard_mutation(sid, tree, (x, y))
    http('POST', gesture_path(sid) + '/tap', {'x': x, 'y': y})
    return {'tapped': [round(x), round(y)], 'note': 'Taps are never retried. Observe before acting again.'}


def t_swipe(args):
    sid = session()
    guard_mutation(sid)
    w, h = (http('GET', f'/session/{sid}/window/size')['value'][k] for k in ('width', 'height'))
    if 'direction' in args:
        cx, cy, dx, dy = w / 2, h / 2, w * 0.3, h * 0.3
        fx, fy, tx, ty = {'up': (cx, cy + dy, cx, cy - dy), 'down': (cx, cy - dy, cx, cy + dy),
                          'left': (cx + dx, cy, cx - dx, cy), 'right': (cx - dx, cy, cx + dx, cy)}[args['direction']]
    else:
        fx, fy, tx, ty = (float(args[k]) for k in ('from_x', 'from_y', 'to_x', 'to_y'))
    http('POST', gesture_path(sid) + '/dragfromtoforduration',
         {'fromX': fx, 'fromY': fy, 'toX': tx, 'toY': ty, 'duration': float(args.get('duration', 0.1))})
    return {'swiped': [round(fx), round(fy), round(tx), round(ty)]}


def t_type(args):
    sid = session()
    ensure_unlocked()
    bundle = guard_mutation(sid)
    refuse_passcode(read_screen(sid, 500))
    try:
        active = http('GET', f'/session/{sid}/element/active')['value']
        eid = active.get('ELEMENT') or next(iter(active.values()))
        kind = http('GET', f'/session/{sid}/element/{eid}/attribute/type')['value']
    except (ToolError, StopIteration, AttributeError):
        raise ToolError('No text field has focus. Tap the field first.')
    if 'Secure' in (kind or ''):
        raise ToolError('Refused: the focused field is a password field. The person types passwords themselves.')
    if guard_mutation(sid) != bundle:
        raise ToolError('Refused: the foreground app changed while choosing a text field.')
    text = args['text'] + ('\n' if args.get('submit') else '')
    # Element-scoped: if the app or focus changed after the checks, WDA fails instead of typing elsewhere.
    http('POST', f'/session/{sid}/element/{eid}/value', {'text': text, 'frequency': 30},
         timeout=max(15, len(text) / 10 + 10))
    return {'typed': len(args['text']), 'submitted': bool(args.get('submit'))}


def t_button(args):
    require_test_app()
    name = args['name']
    if name == 'home':  # leaving the app is always safe
        ensure_unlocked()
        http('POST', '/wda/homescreen', {})
    elif name in ('volumeup', 'volumedown'):
        sid = session()
        guard_mutation(sid)
        http('POST', f'/session/{sid}/wda/pressButton', {'name': name})
    else:
        raise ToolError('name must be home, volumeup or volumedown')
    return {'pressed': name}


def t_launch(args):
    bundle = args['bundle_id']
    check_app(bundle)
    sid = session()
    ensure_unlocked()
    if args.get('restart'):
        http('POST', f'/session/{sid}/wda/apps/terminate', {'bundleId': bundle}, timeout=30)
    http('POST', f'/session/{sid}/wda/apps/activate', {'bundleId': bundle}, timeout=45)
    for _ in range(20):
        if foreground() == bundle:
            return {'foreground': bundle}
        pause(0.25)
    raise ToolError(f'{bundle} did not come to the front in 5 s.')


POLL_LOCK_WAIT = 2.0  # a wait skips a poll rather than queue behind another call


def t_wait(args):
    """Holds the phone lock only while it reads the screen; any newer phone call ends it."""
    want, deadline = args.get('text'), time.time() + min(float(args.get('seconds', 2)), 30)
    if not want:
        pause(deadline - time.time())
        return {'waited': args.get('seconds', 2)}
    sid = None
    while time.time() < deadline:
        with turn(POLL_LOCK_WAIT):
            sid = sid or session()
            tree = read_screen(sid, 500)
        if any(want.lower() in (n.get('label') or '').lower() for n in tree['nodes']):
            return {'found': want}
        pause(min(0.5, max(0.0, deadline - time.time())))
    return {'found': None}


def t_wait_for(args):
    """Watch the phone until the person has done the asked step, instead of asking them to report back.

    Each poll takes the phone lock for itself only; between polls other calls run, and a cancel, a
    newer phone call, phone_stop or phone_start ends the wait (and its spoken cue) at once."""
    until, want = args['until'], (args.get('text') or args.get('bundle_id') or '').lower()
    cue = args.get('cue')
    timeout, every = min(float(args.get('timeout', 120)), 300), max(float(args.get('interval', 2)), 1)
    start = time.time()
    sid = None
    seen = None
    while time.time() - start < timeout:
        check_cancel()
        if cue:
            speak(cue, every=30)  # repeats every 30 s until the step is seen
        try:
            with turn(POLL_LOCK_WAIT):
                locked = http('GET', '/wda/locked', timeout=5).get('value')
                if until == 'locked' and locked:
                    seen = 'locked'
                elif until == 'unlocked' and not locked:
                    seen = 'unlocked'
                elif until in ('home', 'app') and not locked:
                    fg = foreground()
                    if (until == 'home' and fg == SPRINGBOARD) or (until == 'app' and fg.lower() == want):
                        seen = fg
                elif until in ('text', 'text_gone'):
                    sid = sid or session()
                    labels = ' | '.join((n.get('label') or '') for n in read_screen(sid, 500)['nodes']).lower()
                    if (until == 'text') == (want in labels):
                        seen = until
        except Cancelled:
            raise
        except ToolError:
            pass  # busy, or the helper blipped during lock and unlock; keep polling
        if seen:
            return {'seen': seen, 'after_s': round(time.time() - start, 1)}
        pause(min(every, max(0.0, timeout - (time.time() - start))))
    return {'seen': None, 'after_s': round(time.time() - start, 1),
            'note': 'Not seen yet. Call again to keep waiting, or ask the person.'}


# ---------- video (WDA MJPEG stream -> ffmpeg; devicectl screen-record is unsupported on iPhone) ----------
# The "Automation Running" banner is drawn only on the device; it does not appear in the stream.

MJPEG_LOCAL = LOCAL_PORT + 1000


def t_record_start(args):
    if alive('ffmpeg'):
        raise ToolError('A video is already recording. Call phone_record_stop first.')
    sid = session()
    guard_mutation(sid)
    http('POST', f'/session/{sid}/appium/settings', {'settings': {
        'mjpegServerFramerate': 30, 'mjpegServerScreenshotQuality': 60, 'mjpegScalingFactor': 50}})
    src = endpoint().get('mjpeg')
    if not src:
        src = f'http://127.0.0.1:{MJPEG_LOCAL}'
        if not alive('iproxy-mjpeg'):
            spawn('iproxy-mjpeg', ['iproxy', f'{MJPEG_LOCAL}:{MJPEG_PORT}', '-u', udid(), '-s', '127.0.0.1'])
            pause(1.5)
    out = Path(args.get('path') or STATE / f'video-{time.strftime("%Y%m%d-%H%M%S")}.mp4').expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    os.close(os.open(out, os.O_CREAT | os.O_WRONLY, 0o600))
    os.chmod(out, 0o600)  # also when overwriting an existing file
    spawn('ffmpeg', ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'mjpeg',
                     '-i', src, '-t', str(int(args.get('max_seconds', 600))),
                     '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                     str(out)])
    (STATE / 'ffmpeg.out').write_text(str(out))
    return {'recording': str(out)}


def t_record_stop(_):
    kill('ffmpeg', signal.SIGINT, wait=10)  # ffmpeg finalizes the mp4 on SIGINT
    out = Path((STATE / 'ffmpeg.out').read_text().strip())
    if not out.exists():
        raise ToolError(f'No video was written. See {STATE / "ffmpeg.log"}.')
    os.chmod(out, 0o600)
    return {'video': str(out), 'mb': round(out.stat().st_size / 2**20, 1)}


# ---------- journal, reboot and resume ----------
# A test survives a reboot because all its state lives on the Mac: this journal, the trace
# files and the MCP process. After boot the phone stays locked until a human unlocks it once
# (the agent never types the passcode); everything after that unlock is automatic.

def read_journal():
    try:
        return json.loads((STATE / 'journal.json').read_text())
    except (OSError, ValueError):
        return []


_journal_lock = threading.Lock()


def journal(step, **data):
    with _journal_lock:
        entries = read_journal()[-200:] + [{'at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'step': step, **data}]
        (STATE / 'journal.json').write_text(json.dumps(entries, ensure_ascii=False, indent=1))


def t_say(args):
    text = ' '.join(str(args.get('text', '')).split())[:160]
    if not text:
        raise ToolError('Pass the text to speak.')
    return {'spoken': speak(text), 'muted': muted()}


def t_checkpoint(args):
    journal(args['step'], note=args.get('note', ''))
    return {'saved': args['step'], 'note': 'phone_status shows the last 5 checkpoints, also after a reboot.'}


def wait_unlocked(dev, seconds):
    deadline = time.time() + seconds
    while time.time() < deadline:
        speak('Phone restarted. Unlock it now.', every=60)
        try:
            if devicectl_json('device', 'info', 'lockState', '--device', dev, timeout=20).get('unlockedSinceBoot'):
                # Unlock comes first; developer services come up after it.
                devicectl_json('device', 'info', 'processes', '--device', dev, timeout=30)
                speak('Thanks. Continuing.')
                return True
        except Cancelled:
            raise
        except (ToolError, subprocess.TimeoutExpired):
            pass  # device still booting or tunnel not up yet
        pause(5)
    return False


def t_reboot(args):
    require_test_app()
    dev = udid()
    if not devicectl_json('device', 'info', 'lockState', '--device', dev).get('unlockedSinceBoot'):
        raise ToolError('The phone has not been unlocked since boot. Ask the person to unlock it first.')
    wda_was_running = wda_ready()
    if alive('xctrace'):
        raise ToolError('A measurement is running. Call phone_measure_stop before a reboot.')
    t_stop({})
    speak('Rebooting the phone in 10 seconds.')
    pause(10)
    journal('reboot', style=args.get('style', 'full'), wda_was_running=wda_was_running)
    sh(['xcrun', 'devicectl', 'device', 'reboot', '--device', dev, '--style', args.get('style', 'full'),
        '--wait-for-device', '--timeout', '600'], timeout=660)
    return t_resume({'wait_seconds': args.get('wait_seconds', 120), 'start_wda': wda_was_running})


def t_resume(args):
    """Wait for the first unlock after boot, then bring the helper back."""
    dev = udid()
    if not wait_unlocked(dev, min(float(args.get('wait_seconds', 600)), 1800)):
        journal('waiting_for_unlock')
        return {'state': 'waiting_for_unlock',
                'note': 'The phone rebooted and needs one human unlock. Ask the person to unlock it, then call phone_resume.'}
    out = {'state': 'unlocked'}
    if args.get('start_wda', True):
        out.update(t_start({}))
    journal('resumed', wda=bool(out.get('ready')))
    return out


# ---------- measurement (Apple Instruments; works without WDA) ----------

def t_measure_start(args):
    require_test_app()
    process = (args.get('process') or '').strip()
    if not process:
        raise ToolError('Pass the test build’s process name.')
    if alive('xctrace'):
        raise ToolError('A measurement is already running. Call phone_measure_stop first.')
    trace = STATE / f'run-{time.strftime("%Y%m%d-%H%M%S")}.trace'
    cmd = ['xcrun', 'xctrace', 'record', '--device', udid(), '--template', 'Activity Monitor',
           '--instrument', 'Thermal State', '--all-processes', '--output', str(trace),
           '--time-limit', f'{int(args.get("max_minutes", 60))}m']
    if args.get('power'):
        cmd += ['--instrument', 'Power Profiler']
    spawn('xctrace', cmd)
    (STATE / 'xctrace.trace').write_text(str(trace))
    (STATE / 'xctrace.process').write_text(process)
    return {'recording': str(trace), 'note': 'Heat + per-process CPU and memory. Stop with phone_measure_stop.'}


def table(trace, schema_name):
    out = sh(['xcrun', 'xctrace', 'export', '--input', trace, '--xpath',
              f'/trace-toc/run[@number="1"]/data/table[@schema="{schema_name}"]'], timeout=300)
    root = ET.fromstring(out)
    cols = [c.findtext('mnemonic') for c in root.iter('col')]
    ids, rows = {}, []
    for row in root.iter('row'):
        vals = []
        for cell in row:
            if 'ref' in cell.attrib:
                cell = ids.get(cell.get('ref'), cell)
            elif 'id' in cell.attrib:
                ids[cell.get('id')] = cell
            vals.append(cell)
        rows.append(dict(zip(cols, vals)))
    return rows


def num(cell):
    try:
        return float(cell.text)
    except (AttributeError, TypeError, ValueError):
        return None


def t_measure_stop(_):
    kill('xctrace', signal.SIGINT, wait=120)  # SIGINT makes xctrace save the trace
    trace = (STATE / 'xctrace.trace').read_text().strip()
    proc = (STATE / 'xctrace.process').read_text().strip().lower()
    thermal = [{'state': r['thermal-state'].text, 'seconds': round(int(r['duration'].text) / 1e9, 1)}
               for r in table(trace, 'device-thermal-state-intervals') if r.get('thermal-state') is not None]
    series = {}  # one entry per matching process (app, widget, extensions)
    for r in table(trace, 'activity-monitor-process-live'):
        p = r.get('process')
        name = re.sub(r'\s*\(\d+\)$', '', (p.get('fmt') or '') if p is not None else '')
        if proc not in name.lower():
            continue
        cpu, mem = series.setdefault(name, ([], []))
        c, m = num(r.get('cpu-percent')), num(r.get('memory-physical-footprint'))
        if c is not None:
            cpu.append(c)
        if m is not None:
            mem.append(int(m))
    procs = {}
    for name, (cpu, mem) in series.items():
        s = {'samples': len(cpu)}
        if cpu:
            srt = sorted(cpu)
            s['cpu_percent'] = {'avg': round(sum(cpu) / len(cpu), 1), 'p95': round(srt[max(0, int(len(srt) * .95) - 1)], 1),
                                'max': round(srt[-1], 1)}
        if mem:
            s['memory_mb'] = {'start': round(mem[0] / 2**20), 'max': round(max(mem) / 2**20), 'end': round(mem[-1] / 2**20)}
        procs[name] = s
    return {'trace': trace, 'thermal': thermal, 'match': proc, 'processes': procs}


# ---------- MCP plumbing ----------

def schema(props=None, required=()):
    return {'type': 'object', 'properties': props or {}, 'required': list(required)}


S, N, B = {'type': 'string'}, {'type': 'number'}, {'type': 'boolean'}
TOOLS = {
    'phone_status': (t_status, 'Device, lock state, helper running, foreground app, allowlist, consents, last journal steps.', schema()),
    'phone_start': (t_start, 'Start WebDriverAgent on the phone (cable only) and open a session. Needed before tap/type/observe.', schema()),
    'phone_stop': (t_stop, 'Stop WebDriverAgent and the port forward. Always call when done.', schema()),
    'phone_observe': (t_observe, 'Read the screen as a short element list (label, type, rect in points). screenshot=true adds an image and pixel_to_point.',
                      schema({'screenshot': B, 'max_nodes': N})),
    'phone_screenshot': (t_screenshot, 'Screenshot only; works even when WebDriverAgent is stopped. path saves the full PNG there too.',
                         schema({'path': S})),
    'phone_tap': (t_tap, 'Tap by element label/id (target, optional index) or by point (x, y). Allowed apps only; refused on a passcode prompt. Never retried.',
                  schema({'target': S, 'index': N, 'x': N, 'y': N})),
    'phone_swipe': (t_swipe, 'Swipe by direction (up/down/left/right moves the finger that way) or from/to points.',
                    schema({'direction': {'type': 'string', 'enum': ['up', 'down', 'left', 'right']},
                            'from_x': N, 'from_y': N, 'to_x': N, 'to_y': N, 'duration': N})),
    'phone_type': (t_type, 'Type into the focused field. Refuses password fields and passcode prompts. submit=true presses return.',
                   schema({'text': S, 'submit': B}, ['text'])),
    'phone_button': (t_button, 'Press home, volumeup or volumedown.', schema({'name': S}, ['name'])),
    'phone_launch': (t_launch, 'Open the configured test app or another app the person approved. '
                     'restart=true force-quits it first.',
                     schema({'bundle_id': S, 'restart': B}, ['bundle_id'])),
    'phone_wait_for': (t_wait_for, 'After asking the person for a physical step, watch the phone until it is done (polls every interval s, up to 300 s; '
                       'until = locked | unlocked | home | app (bundle_id) | text | text_gone). cue is spoken and repeated every 30 s while waiting.',
                       schema({'until': {'type': 'string', 'enum': ['locked', 'unlocked', 'home', 'app', 'text', 'text_gone']},
                               'bundle_id': S, 'text': S, 'cue': S, 'timeout': N, 'interval': N}, ['until'])),
    'phone_wait': (t_wait, 'Wait up to 30 s, optionally until a label containing text appears.', schema({'seconds': N, 'text': S})),
    'phone_record_start': (t_record_start, 'Start recording the phone screen to an mp4 (path optional). The on-device automation banner is not in the video.',
                           schema({'path': S, 'max_seconds': N})),
    'phone_record_stop': (t_record_stop, 'Stop the screen recording and return the mp4 path.', schema()),
    'phone_consent': (t_consent, 'Record that the person said yes in chat to acting in an app outside the allowlist. Only after an explicit yes; '
                      'pass the bundle_id and their exact words. Expires after minutes (default 30, max 120) or when the session ends.',
                      schema({'bundle_id': S, 'user_words': S, 'minutes': N}, ['bundle_id', 'user_words'])),
    'phone_revoke': (t_revoke, 'End consent for bundle_id now (all consents when omitted).', schema({'bundle_id': S})),
    'phone_say': (t_say, 'Speak a short cue to the person at the Mac, only when you need their hands. Under six words, the action not the reason, '
                  'only something possible right now ("Plug the phone back in."). Never screen content. Same cue not repeated within 30 s.',
                  schema({'text': S}, ['text'])),
    'phone_checkpoint': (t_checkpoint, 'Save a test step to the on-Mac journal so a test can continue after a reboot or a new session.',
                         schema({'step': S, 'note': S}, ['step'])),
    'phone_reboot': (t_reboot, 'Reboot the phone (style full or userspace), wait for it, wait for the first human unlock, restart the helper if it was running.',
                     schema({'style': {'type': 'string', 'enum': ['full', 'userspace']}, 'wait_seconds': N})),
    'phone_resume': (t_resume, 'After a reboot: wait for the first unlock (up to wait_seconds), then start the helper.',
                     schema({'wait_seconds': N, 'start_wda': B})),
    'phone_measure_start': (t_measure_start, 'Start recording heat state and CPU/memory with Instruments. '
                            'Pass the test build’s process name. power=true adds Power Profiler.',
                            schema({'process': S, 'max_minutes': N, 'power': B}, ['process'])),
    'phone_measure_stop': (t_measure_stop, 'Stop the recording and return heat intervals and CPU/memory for the process.', schema()),
}


IDLE_MINUTES = float(os.environ.get('PHONE_USE_IDLE_MINUTES', '10'))
_last_call = [time.time()]


def idle_watchdog():
    """Stop the helper this run started after IDLE_MINUTES without a phone_* call.

    The automation banner should not stay on the phone after an agent forgets phone_stop.
    A running video or measurement counts as activity."""
    while True:
        time.sleep(30)
        if IDLE_MINUTES <= 0 or 'wda' not in PROCS or alive('ffmpeg') or alive('xctrace') or INFLIGHT:
            continue
        if time.time() - _last_call[0] < IDLE_MINUTES * 60:
            continue
        op = Op('auto_stop_idle')
        _ctx.op = op
        try:
            with LOCK.hold(op, wait=0):
                if 'wda' in PROCS and time.time() - _last_call[0] >= IDLE_MINUTES * 60:
                    t_stop({})
                    journal('auto_stop_idle', minutes=IDLE_MINUTES)
        except ToolError:
            pass  # busy: someone is using the phone after all
        finally:
            _ctx.op = None


def call(name, args, op=None):
    """Run one tool as an Op on this thread: the phone lock (unless the tool needs none), cancel flag."""
    fn = TOOLS[name][0]
    op = op or Op(name)
    INFLIGHT[id(op)] = op
    _ctx.op = op
    _last_call[0] = time.time()
    try:
        if name not in NO_LOCK:
            for other in list(INFLIGHT.values()):
                if other is op or other.tool in NO_LOCK:
                    continue
                if name in PREEMPT:  # phone_stop / phone_start end every other phone call of this server
                    other.cancel(f'stopped by {name}')
                elif other.tool in WAITS:  # a newer phone call means nobody waits on the old wait
                    other.cancel(f'superseded by {name}')
        if name in NO_LOCK or name in WAITS:  # the waits take the lock for each poll themselves
            result = fn(args or {})
        else:
            with LOCK.hold(op, preempt=name in PREEMPT):
                result = fn(args or {})
    finally:
        _last_call[0] = time.time()
        _ctx.op = None
        INFLIGHT.pop(id(op), None)
    if isinstance(result, list):
        return result
    return [{'type': 'text', 'text': json.dumps(result, ensure_ascii=False)}]


def tool_result(params, op=None):
    name = params.get('name')
    if name not in TOOLS:
        return {'content': [{'type': 'text', 'text': f'Error: unknown tool {name}'}], 'isError': True}
    try:
        return {'content': call(name, params.get('arguments'), op)}
    except (ToolError, KeyError, ValueError, TypeError, subprocess.TimeoutExpired) as e:
        return {'content': [{'type': 'text', 'text': f'Error: {e}'}], 'isError': True}


def cancel_request(params):
    """notifications/cancelled: stop the call with that request id; it sends no response."""
    rid = (params or {}).get('requestId')
    for op in list(INFLIGHT.values()):
        if rid is not None and op.rid == rid:
            op.client_cancelled = True
            op.cancel(f'cancelled by the client{": " + str(params["reason"]) if params.get("reason") else ""}')


def handle(msg):
    method, mid = msg.get('method'), msg.get('id')
    if method == 'initialize':
        return {'protocolVersion': msg.get('params', {}).get('protocolVersion', '2025-06-18'),
                'capabilities': {'tools': {}}, 'serverInfo': {'name': 'alegre-phone', 'version': '1.0.0'}}
    if method == 'ping':
        return {}
    if method == 'tools/list':
        return {'tools': [{'name': n, 'description': d, 'inputSchema': s} for n, (_, d, s) in TOOLS.items()]}
    if method == 'tools/call':
        return tool_result(msg.get('params') or {})
    if method == 'notifications/cancelled':
        cancel_request(msg.get('params'))
        return None
    if mid is None:
        return None
    raise LookupError(method)


def parse(line):
    """(message, None) or (None, error reply)."""
    try:
        msg = json.loads(line)
    except ValueError:
        return None, {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Parse error'}}
    if not isinstance(msg, dict) or not isinstance(msg.get('method'), str):
        return None, {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid Request'}}
    return msg, None


def reply_to(msg, result_fn):
    mid, notification = msg.get('id'), 'id' not in msg
    try:
        result = result_fn()
    except LookupError as e:
        return None if notification else {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32601, 'message': f'Method not found: {e}'}}
    except Exception as e:  # noqa: BLE001 - surface any failure to the client
        return None if notification else {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32603, 'message': str(e)}}
    return None if notification else {'jsonrpc': '2.0', 'id': mid, 'result': result}


def reply_for(line):
    """One message handled on the calling thread (tests, and everything but tools/call in main)."""
    msg, error = parse(line)
    return error if error else reply_to(msg, lambda: handle(msg))


_out = threading.Lock()


def send(reply):
    if reply is not None:
        with _out:
            sys.stdout.write(json.dumps(reply) + '\n')
            sys.stdout.flush()


def dispatch(line, workers):
    """stdin stays responsive: tools/call runs on its own thread, so a cancel, ping or phone_status
    is read and answered while a long call (phone_wait_for, a slow phone_observe) is still running."""
    msg, error = parse(line)
    if error:
        return send(error)
    if msg['method'] != 'tools/call' or 'id' not in msg:
        return send(reply_to(msg, lambda: handle(msg)))
    params = msg.get('params') or {}
    op = Op(params.get('name'), msg['id'])
    INFLIGHT[id(op)] = op  # before the thread starts, so an early cancel finds it

    def work():
        try:
            reply = reply_to(msg, lambda: tool_result(params, op))
        finally:
            INFLIGHT.pop(id(op), None)
        if not op.client_cancelled:  # MCP: no response to a cancelled request
            send(reply)

    t = threading.Thread(target=work, name=f'{params.get("name")}#{msg["id"]}', daemon=True)
    workers.append(t)
    t.start()
    workers[:] = [w for w in workers if w.is_alive()]


def cleanup(*_):
    """The host closed the session: stop what this run started (never another run's helpers)."""
    for name in ('ffmpeg', 'xctrace'):
        if name in PROCS:
            kill(name, signal.SIGINT, wait=30)  # both finish their files on SIGINT
    for name in ('iproxy-mjpeg', 'iproxy', 'wda'):
        if name in PROCS:
            kill(name)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    threading.Thread(target=idle_watchdog, daemon=True).start()
    workers = []
    try:
        for line in sys.stdin:
            if line.strip():
                dispatch(line, workers)
    finally:
        for op in list(INFLIGHT.values()):
            op.cancel('the session ended')
        deadline = time.time() + 10  # each cancelled call ends at its next step
        for t in workers:
            t.join(timeout=max(0.1, deadline - time.time()))
        cleanup()


def cli(name, raw):
    """One tool call from a shell. Helpers it starts keep running; phone_stop ends them.
    Images are left out of the printout (phone_screenshot path=... saves the PNG)."""
    if name not in TOOLS:
        sys.exit(f'Unknown tool {name}. Tools: {", ".join(TOOLS)}')
    try:
        content = call(name, json.loads(raw) if raw else {})
    except (ToolError, KeyError, OSError, ValueError, subprocess.TimeoutExpired) as e:
        sys.exit(f'Error: {e}')
    for part in content:
        print(part['text'] if part['type'] == 'text' else f'[{part["mimeType"]} omitted]')


if __name__ == '__main__':
    if sys.argv[1:] == ['--check-device']:
        try:
            udid()
        except (ToolError, OSError) as e:
            sys.exit(f'Error: {e}')
    elif len(sys.argv) > 1:
        cli(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
    else:
        main()
