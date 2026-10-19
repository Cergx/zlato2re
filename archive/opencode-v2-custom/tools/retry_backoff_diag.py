"""Controlled diagnostic for the local retry-delay plugin (.opencode/plugins/retry-backoff.js).

What it proves, without contacting the real provider:

1. the plugin's gate and delay really apply inside a live execution of the installed
   OpenCode 2.0.32 - a local fake provider answers every request with a transient 5xx,
   OpenCode classifies it as a retryable provider failure, and the plugin's own
   `runs/retry-backoff/log.jsonl` decisions show the delay it applied;
2. the effective retry spacing equals 15s, then 30s, ... (measured from the fake
   provider's request timestamps, not from the plugin's own claim);
3. interrupting during a retry wait cancels the execution and no further attempt
   happens. The interrupt is the `POST /api/session/{id}/interrupt` call the TUI's Esc
   keybinding `session.interrupt` (bound to "escape") executes - verified separately
   in the installed bundle.

The fake provider only ever listens on 127.0.0.1; the plugin redirect that points the
primary request at it is env-gated and copied in for the run only. Nothing here starts
an RE iteration, edits plans/accounting, or touches the binary.

    python tools/retry_backoff_diag.py --report runs/retry-backoff/diag-report.json
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from base64 import b64encode
from datetime import datetime, timezone
from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(__file__).resolve().parent.parent
DIAG_PLUGIN_SOURCE = ROOT / 'tools' / 'retry_backoff_diag_plugin.js'
DIAG_PLUGIN_TARGET = ROOT / '.opencode' / 'plugins' / 'retry-backoff-diag.js'
PLUGIN_LOG = ROOT / 'runs' / 'retry-backoff' / 'log.jsonl'
FREE_MODEL = {'providerID': 'opencode', 'id': 'deepseek-v4.1-flash-free'}
PROMPT = ('RETRY-BACKOFF DIAGNOSTIC. Do not use any tool. Reply with the single word PONG.')


def utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


class FakeProvider(http.server.ThreadingHTTPServer):
    """Answers every request with a transient 5xx, recording what it received."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, log_path: Path, status: int, retry_after: int | None):
        super().__init__(address, FakeHandler)
        self.log_path = log_path
        self.status = status
        self.retry_after = retry_after
        self.lock = threading.Lock()
        self.requests: list[dict] = []

    def handle_error(self, request, client_address):
        # A client that aborts mid-request (OpenCode cancels the attempt when the
        # execution is interrupted) is expected here, not an error to print.
        error = sys.exc_info()[1]
        if isinstance(error, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)

    def record(self, entry: dict) -> None:
        with self.lock:
            self.requests.append(entry)
            with self.log_path.open('a', encoding='utf-8') as handle:
                handle.write(json.dumps(entry) + '\n')


class FakeHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):  # keep the console clean; entries go to the JSONL
        pass

    def do_GET(self):
        self._respond('GET')

    def do_POST(self):
        self._respond('POST')

    def _drain_body(self, limit: int = 4_000_000) -> int:
        """Read the whole request body so the client sees a clean status, not a reset."""
        length = int(self.headers.get('Content-Length') or 0)
        if length:
            remaining = min(length, limit)
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
            return length
        if 'chunked' in (self.headers.get('Transfer-Encoding') or '').lower():
            total = 0
            while True:
                line = self.rfile.readline(4096).strip()
                if not line:
                    break
                try:
                    size = int(line.split(b';')[0], 16)
                except ValueError:
                    break
                if size == 0:
                    self.rfile.readline(4096)
                    break
                total += size
                self.rfile.read(size)
                self.rfile.readline(4096)
            return total
        return 0

    def _respond(self, method: str) -> None:
        body_length = self._drain_body()
        entry = {
            'utc': utc(),
            't': time.time(),
            'method': method,
            'path': self.path,
            'bodyBytes': body_length,
            'kind': self.headers.get('x-retry-backoff-diag'),
            'userAgent': self.headers.get('User-Agent'),
            'diagHeader': self.headers.get('x-retry-backoff-diag'),
        }
        self.server.record(entry)
        payload = json.dumps({
            'error': {'message': 'diagnostic transient provider failure', 'type': 'server_error'},
        }).encode()
        self.send_response(self.server.status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(payload)))
        if self.server.retry_after is not None:
            self.send_header('Retry-After', str(self.server.retry_after))
        self.end_headers()
        self.wfile.write(payload)


class Server:
    """Minimal client for the local 2.0.32 API.

    The v2 server always requires a password; it accepts HTTP basic auth with the
    user `opencode` and the password the `serve` process was started with (the same
    convention `opencode serve` prints as `server password ...`).
    """

    def __init__(self, base_url: str, password: str):
        self.base_url = base_url.rstrip('/')
        self.auth = 'Basic ' + b64encode(f'opencode:{password}'.encode()).decode()

    def call(self, method: str, path: str, body=None, timeout: float = 30.0):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base_url + path, data=data, method=method)
        request.add_header('Authorization', self.auth)
        if data is not None:
            request.add_header('Content-Type', 'application/json')
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read()
                return response.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as error:
            raw = error.read()
            try:
                parsed = json.loads(raw) if raw else None
            except ValueError:
                parsed = raw[:400].decode('utf-8', 'replace')
            return error.code, parsed

    def wait_ready(self, seconds: float) -> bool:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                status, _ = self.call('GET', '/api/session?limit=1', timeout=5)
                if status == 200:
                    return True
            except (urllib.error.URLError, OSError, TimeoutError):
                pass
            time.sleep(0.5)
        return False


def read_plugin_log(session_id: str) -> list[dict]:
    entries = []
    if not PLUGIN_LOG.exists():
        return entries
    for line in PLUGIN_LOG.read_text('utf-8', 'replace').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get('sessionID') == session_id or entry.get('event') != 'decision':
            entries.append(entry)
    return entries


def message_summary(server: Server, session_id: str) -> list[dict]:
    status, body = server.call('GET', f'/api/session/{session_id}/message?limit=40')
    rows = []
    if status != 200 or not body:
        return rows
    data = body.get('data')
    if isinstance(data, dict):
        messages = data.get('messages') or []
    elif isinstance(data, list):
        messages = data
    else:
        messages = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        info = message.get('info') if isinstance(message.get('info'), dict) else message
        row = {
            'id': info.get('id'),
            'type': info.get('type'),
            'finish': info.get('finish'),
            'error': info.get('error'),
            'retry': info.get('retry'),
        }
        rows.append({k: v for k, v in row.items() if v is not None})
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', default='runs/retry-backoff/diag-report.json')
    parser.add_argument('--status', type=int, default=503, help='status the fake provider returns')
    parser.add_argument('--retry-after', type=int, default=None, help='optional Retry-After header')
    parser.add_argument('--requests-before-interrupt', type=int, default=2,
                        help='how many attempts to let happen before interrupting a wait')
    parser.add_argument('--interrupt-after-seconds', type=float, default=5.0,
                        help='seconds into the current retry wait before interrupting')
    parser.add_argument('--post-seconds', type=float, default=75.0,
                        help='observation window after the interrupt (must exceed the interrupted wait)')
    parser.add_argument('--keep-plugin', action='store_true',
                        help='leave the env-gated diagnostic plugin copy in .opencode/plugins/')
    parser.add_argument('--opencode', default=None)
    args = parser.parse_args()

    exe = args.opencode or shutil.which('opencode2') or shutil.which('opencode')
    if not exe:
        print('opencode executable not found on PATH', file=sys.stderr)
        return 2

    report_path = ROOT / args.report
    run_dir = report_path.parent
    run_dir.mkdir(parents=True, exist_ok=True)
    requests_log = run_dir / 'diag-requests.jsonl'
    serve_log = run_dir / 'diag-serve.log'
    requests_log.write_text('', encoding='utf-8')
    serve_log.write_text('', encoding='utf-8')

    report: dict = {
        'utc': utc(), 'opencode': exe, 'fakeProviderStatus': args.status,
        'retryAfter': args.retry_after, 'prompt': PROMPT,
    }
    fake = FakeProvider(('127.0.0.1', 0), requests_log, args.status, args.retry_after)
    fake_thread = threading.Thread(target=fake.serve_forever, daemon=True)
    fake_thread.start()
    fake_port = fake.server_address[1]
    base_url = f'http://127.0.0.1:{fake_port}/v1'
    report['fakeProviderURL'] = base_url
    print(f'[diag] fake provider on {base_url} -> status {args.status}')

    subprocess_env = dict(os.environ)
    subprocess_env['ZLATO2RE_RETRY_DIAG_BASE_URL'] = base_url
    server_password = token_urlsafe(32)
    subprocess_env['OPENCODE_PASSWORD'] = server_password
    server_port = free_port()
    server_url = f'http://127.0.0.1:{server_port}'
    report['serverURL'] = server_url

    copied_plugin = False
    proc = None
    try:
        shutil.copyfile(DIAG_PLUGIN_SOURCE, DIAG_PLUGIN_TARGET)
        copied_plugin = True
        print(f'[diag] installed env-gated redirect plugin at {DIAG_PLUGIN_TARGET.relative_to(ROOT)}')

        with serve_log.open('wb') as sink:
            proc = subprocess.Popen(
                [exe, 'serve', '--hostname', '127.0.0.1', '--port', str(server_port), '--print-logs'],
                cwd=str(ROOT), env=subprocess_env, stdout=sink, stderr=subprocess.STDOUT,
            )
        report['servePid'] = proc.pid
        server = Server(server_url, server_password)
        if not server.wait_ready(90):
            raise RuntimeError('opencode serve did not become ready (see ' + str(serve_log) + ')')
        print(f'[diag] opencode serve ready at {server_url} (pid {proc.pid})')

        status, created = server.call('POST', '/api/session', {
            'title': 'retry-backoff diagnostic (not an RE iteration)',
            'agent': 're-executor',
            'model': FREE_MODEL,
        })
        if status != 200 or not created:
            raise RuntimeError(f'session.create failed: {status} {created}')
        session_id = created['data']['id']
        report['sessionID'] = session_id
        print(f'[diag] session {session_id}')

        status, prompted = server.call('POST', f'/api/session/{session_id}/prompt', {'text': PROMPT})
        if status != 200:
            raise RuntimeError(f'session.prompt failed: {status} {prompted}')
        started = time.time()
        report['promptUtc'] = utc()

        interrupt = None
        samples = []
        deadline = time.monotonic() + args.post_seconds + 300
        while time.monotonic() < deadline:
            time.sleep(0.5)
            with fake.lock:
                requests = list(fake.requests)
            primary = [row for row in requests if row.get('kind') == 'primary']
            rows = message_summary(server, session_id) if not interrupt else []
            if primary:
                samples.append({
                    'utc': utc(),
                    'attempts': len(primary),
                    'sinceLastRequest': round(time.time() - primary[-1]['t'], 2),
                    'retry': next((row.get('retry') for row in reversed(rows) if row.get('retry')), None),
                })
            if interrupt is None:
                if len(primary) >= args.requests_before_interrupt:
                    since_last = time.time() - primary[-1]['t']
                    if since_last >= args.interrupt_after_seconds:
                        print(f'[diag] interrupting during the retry wait '
                              f'({since_last:.1f}s after attempt {len(primary)})')
                        code, body = server.call('POST', f'/api/session/{session_id}/interrupt')
                        interrupt = {
                            'utc': utc(),
                            't': time.time(),
                            'offsetSeconds': round(time.time() - started, 2),
                            'status': code,
                            'response': body,
                            'attemptsBefore': len(primary),
                            'secondsIntoWait': round(since_last, 2),
                        }
                        report['interrupt'] = interrupt
                        print(f'[diag] interrupt response {code} {body}')
                continue
            if time.time() - interrupt['t'] >= args.post_seconds:
                break

        with fake.lock:
            requests = list(fake.requests)
        primary = [row for row in requests if row.get('kind') == 'primary']
        report['attempts'] = [
            {'utc': row['utc'], 'offsetSeconds': round(row['t'] - started, 2),
             'path': row['path'], 'kind': row.get('kind')}
            for row in primary
        ]
        report['gapsSeconds'] = [
            round(primary[i + 1]['t'] - primary[i]['t'], 2) for i in range(len(primary) - 1)
        ]
        report['otherRequests'] = [
            {'utc': row['utc'], 'offsetSeconds': round(row['t'] - started, 2),
             'kind': row.get('kind'), 'path': row['path']}
            for row in requests if row not in primary
        ]
        if interrupt:
            after = [row for row in primary if row['t'] > interrupt['t']]
            report['requestsAfterInterrupt'] = len(after)
            report['observedSecondsAfterInterrupt'] = round(time.time() - interrupt['t'], 2)
            report['lastRequestBeforeInterruptUtc'] = primary[-1]['utc'] if primary else None
        report['pluginLog'] = read_plugin_log(session_id)
        status, info = server.call('GET', f'/api/session/{session_id}')
        report['sessionAfter'] = {
            'status': status,
            'outcome': (info or {}).get('data', {}).get('outcome'),
            'time': (info or {}).get('data', {}).get('time'),
        }
        report['messages'] = message_summary(server, session_id)
        report['sampleTail'] = samples[-12:]

        decisions = [entry for entry in report['pluginLog'] if entry.get('event') == 'decision']
        applied = [entry for entry in decisions if entry.get('applied')]
        schedule_seconds = [15000, 30000, 60000, 120000]
        gaps = report['gapsSeconds']
        expected_gaps = [
            max(schedule_seconds[min(index, len(schedule_seconds) - 1)], (args.retry_after or 0) * 1000) / 1000
            for index in range(len(gaps))
        ]
        checks = {
            'pluginRegistered': any(entry.get('event') == 'registered' for entry in report['pluginLog']),
            'hookFired': bool(decisions),
            'delayApplied': [entry.get('delay') for entry in applied],
            'attempt1RequestsSeen': len(primary) >= 1,
            'interruptObserved': bool(interrupt),
            'noAttemptAfterInterrupt': report.get('requestsAfterInterrupt') == 0,
            'postWindowLongerThanInterruptedWait':
                args.post_seconds > args.interrupt_after_seconds + 1,
            'sessionOutcomeInterrupted': report['sessionAfter'].get('outcome') == 'interrupted',
            'measuredGapsSeconds': gaps,
            'expectedGapsSeconds': expected_gaps,
            'gapsMatchSchedule': bool(gaps) and all(
                abs(gap - expected) <= 3 for gap, expected in zip(gaps, expected_gaps)),
            'everyAppliedDelayNotShorterThanProposed': all(
                (entry.get('delay') or 0) >= (entry.get('proposed') or 0) for entry in applied),
            'retryAfterPreserved': args.retry_after is None or all(
                entry.get('applied') is False for entry in decisions
                if (entry.get('proposed') or 0) >= args.retry_after * 1000),
        }
        report['checks'] = checks
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print('\n[diag] summary')
        print(json.dumps({k: v for k, v in checks.items()}, indent=2, ensure_ascii=False))
        print('[diag] gaps between attempts (s): ' + json.dumps(report['gapsSeconds']))
        print('[diag] report: ' + str(report_path.relative_to(ROOT)))
        return 0
    finally:
        cleanup = {'pluginRemoved': not copied_plugin, 'serveExited': proc is None or proc.poll() is not None}
        if proc is not None and proc.poll() is None:
            # Terminate the whole tree: on Windows the launcher can outlive a plain
            # terminate(), and an orphaned diagnostic server must never be left behind.
            try:
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                               capture_output=True, timeout=60)
            except Exception as error:  # noqa: BLE001 - cleanup must not mask the run
                print(f'[diag] WARNING: taskkill failed: {error}', file=sys.stderr)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
            cleanup['serveExited'] = proc.poll() is not None
        fake.shutdown()
        fake.server_close()
        if copied_plugin and not args.keep_plugin:
            try:
                DIAG_PLUGIN_TARGET.unlink()
                cleanup['pluginRemoved'] = True
                print(f'[diag] removed {DIAG_PLUGIN_TARGET.relative_to(ROOT)}')
            except OSError as error:
                print(f'[diag] WARNING: could not remove the diagnostic plugin: {error}', file=sys.stderr)
        cleanup['diagnosticPluginStillPresent'] = DIAG_PLUGIN_TARGET.exists()
        if report_path.exists():
            try:
                written = json.loads(report_path.read_text('utf-8'))
                written['cleanup'] = cleanup
                report_path.write_text(json.dumps(written, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            except (OSError, ValueError):
                pass
        print('[diag] cleanup: ' + json.dumps(cleanup))
        if not cleanup['serveExited'] or cleanup['diagnosticPluginStillPresent']:
            print('[diag] WARNING: diagnostic left state behind', file=sys.stderr)


if __name__ == '__main__':
    sys.exit(main())
