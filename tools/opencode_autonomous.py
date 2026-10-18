"""One primary external invocation at a time; no RE accounting invented here."""
from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.host_paths import ROOT, assert_writable_target
from automation.goldenctl import process_rows
from tools.re_workflow import status

MODEL = 'opencode/deepseek-v4.1-flash-free'
FREE_MODEL_ID = MODEL.split('/', 1)[1]  # 'deepseek-v4.1-flash-free'
# V1 stays pinned by its provider whitelist; both V1 and V2 allow the free
# opencode provider plus the OpenAI connection added in opencode.json.
ALLOWED_ENABLED_PROVIDERS = (['opencode'], ['opencode', 'openai'])
CONTROL = ROOT / 'runs' / 'opencode-control'
CHECK_FILES = ['AUTONOMOUS_RE_STATE.md', 'AUTONOMOUS_RE_REPORTS.md',
               'AUTONOMOUS_RE_TASK_PLAN.md', 'AUTONOMOUS_RE_GLOBAL_PLAN.md',
               'AUTONOMOUS_RE_LOOP.md', 'AUTONOMOUS_RE_USER_ACTIONS.md',
               'AUTONOMOUS_RE_RESULTS_RU.md', 'reviews/workflow-status.json']


def save(path, value):
    p = assert_writable_target(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def hashes():
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in CHECK_FILES}


def runtime_clear():
    rows = [r for r in process_rows() if r['name'].lower() in ('goldenland.exe', 'dxwnd.exe')]
    if rows:
        raise RuntimeError('Native runtime ownership unresolved; inspect/clean only verified owned processes before continuing')


def alive(pid):
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return ctypes.get_last_error() != 87  # Access denied is unresolved, not dead.
    k.CloseHandle(ctypes.c_void_p(h))
    return True


def diagnostic_prompt():
    return ('MIGRATION CHECK ONLY; no RE, no begin/finish, no strategy revision, no cycle result. '
            'Read AGENTS.md, AUTONOMOUS_RE_STATE.md, AUTONOMOUS_RE_TASK_PLAN.md and '
            'docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md using read tools. Run python tools/re_workflow.py status '
            'using bash. State repository path, current cycle, consumed/N and next iteration. '
            'Do not modify any files. End with MIGRATION_TOOLS_OK.')


def work_prompt():
    return ('This is one new authorized external invocation in this repository. Read AGENTS.md, '
            'docs/OPENCODE_AUTONOMOUS.md and the existing cycle protocol. Continue from authoritative '
            'STATE and the active plan, not a numeric ID in this prompt. Resolve pending review/reporting '
            'by dispatching the native re-strategist / re-results-reporter subagents (the configured '
            'subagent allowlist) and verify their real routing from session usage before accepting a '
            'result; tools/omp_specialist_bridge.py is only the documented fallback. Keep all '
            'accounting/recovery rules. Complete at most '
            'one meaningful RE milestone, durable begin before substantive work, meaningful verification, '
            'owned runtime cleanup, exactly one report, factual STATE/single NEXT and scoped commit. '
            'Do not start another milestone or /loop. Current-invocation todos only. Standing authorization '
            'and all safety boundaries remain active. Read runs/opencode-control/STOP before starting RE; '
            'if present, stop safely without new work.')


def model_ref(value):
    # Root/agent model may be a string or the V2 expanded object form.
    if isinstance(value, dict):
        return f"{value.get('providerID')}/{value.get('model')}"
    return value


def opencode_major(exe):
    out = subprocess.run([exe, '--version'], cwd=ROOT, capture_output=True,
                         text=True, encoding='utf-8', timeout=60, check=True).stdout.strip()
    match = re.search(r'(\d+)\.', out)
    if not match:
        raise RuntimeError('Cannot determine OpenCode major version from: ' + out)
    return int(match.group(1))


def verify_config(exe):
    major = opencode_major(exe)
    resolved = subprocess.run([exe, 'debug', 'config'], cwd=ROOT, capture_output=True,
                              text=True, encoding='utf-8-sig', timeout=60, check=True)
    data = json.loads(resolved.stdout)
    if isinstance(data, dict):
        # V1 resolves one merged configuration object.
        config = data
    else:
        # V2 lists the configuration sources in precedence order and shows the
        # validated config for each under `info`; later documents override earlier.
        config = {}
        for source in data:
            info = source.get('info') if isinstance(source, dict) else None
            if isinstance(info, dict):
                config.update({k: v for k, v in info.items() if k != '$schema'})
    agents = config.get('agent') or config.get('agents') or {}
    agent = agents.get('re-executor', {})
    if (model_ref(config.get('model')) != MODEL
            or model_ref(agent.get('model')) != MODEL
            or config.get('default_agent') != 're-executor'):
        raise RuntimeError('Effective config no longer pins the primary agent to the exact free model')
    if major < 2:
        # V1-only guards. V2 drops provider `whitelist` and renames enabled_providers
        # to a provider policy; the actual route is still checked via session export.
        if (config.get('small_model') != MODEL
                or config.get('enabled_providers') not in ALLOWED_ENABLED_PROVIDERS
                or config.get('provider', {}).get('opencode', {}).get('whitelist') != [FREE_MODEL_ID]):
            raise RuntimeError('Effective V1 config no longer pins primary/background requests to the exact free model')
    else:
        title = agents.get('title') or {}
        if title.get('model') and model_ref(title['model']) != MODEL:
            raise RuntimeError('V2 title/background agent no longer pinned to the exact free model')
        allows = {str(s.get('resource')) for s in (config.get('policies') or [])
                  if s.get('action') == 'provider.use' and s.get('effect') == 'allow'}
        if allows and not {'opencode'} <= allows:
            raise RuntimeError('V2 provider policy no longer allows the free opencode provider: ' + str(sorted(allows)))


def api_get(exe, path):
    proc = subprocess.run([exe, 'api', 'get', path], cwd=ROOT, capture_output=True,
                          text=True, encoding='utf-8-sig', timeout=120)
    if proc.returncode:
        raise RuntimeError('Cannot read OpenCode API ' + path + ': ' + proc.stderr.strip())
    payload = json.loads(proc.stdout)
    return payload.get('data') if isinstance(payload, dict) and 'data' in payload else payload


def usage_routing(exe, session):
    """Every assistant usage record the local server reports for a session, plus
    that session's own agent/model record. This is observed usage, not the argv we
    asked for: the V2 `session export` transcript no longer carries provider data."""
    record = api_get(exe, f'/api/session/{session}') or {}
    models = set()
    cursor = None
    for _ in range(200):
        path = f'/api/session/{session}/message'
        if cursor:
            path += '?cursor=' + quote(cursor)
        proc = subprocess.run([exe, 'api', 'get', path], cwd=ROOT, capture_output=True,
                              text=True, encoding='utf-8-sig', timeout=120)
        if proc.returncode:
            raise RuntimeError('Cannot read OpenCode session messages: ' + proc.stderr.strip())
        page = json.loads(proc.stdout)
        items = page.get('data') if isinstance(page, dict) else page
        for item in items or []:
            model = item.get('model') if isinstance(item, dict) else None
            if item.get('type') == 'assistant' and isinstance(model, dict):
                models.add((model.get('providerID'), model.get('id')))
        cursor = (page.get('cursor') or {}).get('next') if isinstance(page, dict) else None
        if not cursor:
            break
    else:
        raise RuntimeError('Session message pagination did not terminate')
    session_model = record.get('model') or {}
    return {'agent': record.get('agent'), 'models': models,
            'session_model': (session_model.get('providerID'), session_model.get('id'))}


def route_receipt(routing):
    return {'agent': routing['agent'], 'models': sorted(list(m) for m in routing['models']),
            'session_model': list(routing['session_model'])}


def verify_routing(exe, major, session, out):
    """Independently verify the actual primary route. V1 exported a transcript that
    carried provider identity per message; V2 export is normalized, so the routing
    evidence comes from the session's own recorded usage."""
    if major < 2:
        export = subprocess.run([exe, 'export', session], cwd=ROOT, capture_output=True,
                                text=True, encoding='utf-8', timeout=60)
        if export.returncode:
            raise RuntimeError('Cannot independently verify actual session routing')
        transcript = json.loads(export.stdout)
        save(out / 'session.json', transcript)
        return {(m['info'].get('providerID'), m['info'].get('modelID'))
                for m in transcript['messages'] if m['info']['role'] == 'assistant'}
    export = subprocess.run([exe, 'session', 'export', session], cwd=ROOT, capture_output=True,
                            text=True, encoding='utf-8', timeout=120)
    if export.returncode:
        raise RuntimeError('Cannot export the session transcript')
    save(out / 'session.json', json.loads(export.stdout))
    routing = usage_routing(exe, session)
    save(out / 'routing.json', route_receipt(routing))
    if not routing['models']:
        raise RuntimeError('No actual assistant usage record found for the session')
    if routing['session_model'] not in routing['models']:
        raise RuntimeError('Session model record disagrees with its usage records: ' + str(routing))
    if routing['agent'] != 're-executor':
        raise RuntimeError('Session was not actually run by re-executor: ' + str(routing['agent']))
    return routing['models']


def invoke(check, timeout):
    before = status(ROOT)
    if before['decision'] in ('reconcile_accounting', 'update_factual_state'):
        raise RuntimeError('Unrecoverable workflow inconsistency requires reconciliation: ' + str(before))
    runtime_clear()
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex[:8]
    out = assert_writable_target(ROOT / 'runs' / 'opencode-invocations' / stamp)
    out.mkdir(parents=True)
    before_hashes = hashes()
    save(out / 'before.json', {'accounting': before, 'hashes': before_hashes, 'check': check})
    exe = shutil.which('opencode')
    if not exe:
        raise RuntimeError('OpenCode not installed on PATH')
    major = opencode_major(exe)
    verify_config(exe)
    # Explicit model/agent on every fresh session; never --continue or --attach latest.
    argv = [exe, 'run', '--model', MODEL, '--agent', 're-executor', '--format', 'json',
            '--title', 'RE migration check' if check else 'Autonomous RE external invocation']
    if major >= 2:
        # V2 no longer prompts for external directories by default; the staged V2
        # config restores an explicit external_directory rule and this flag keeps
        # the unattended run non-interactive. Configured deny policies still apply.
        argv.append('--auto')
    argv.append(diagnostic_prompt() if check else work_prompt())
    env = dict(os.environ)
    child = None
    try:
        with assert_writable_target(out / 'events.jsonl').open('w', encoding='utf-8') as log, \
                assert_writable_target(out / 'stderr.log').open('w', encoding='utf-8') as err:
            child = subprocess.Popen(argv, cwd=ROOT, env=env, stdout=log, stderr=err)
            save(CONTROL / 'owner.json', {'pid': os.getpid(), 'child_pid': child.pid,
                                        'log': str(out), 'status': 'running'})
            child.wait(timeout=timeout)
    except (KeyboardInterrupt, subprocess.TimeoutExpired):
        if child and child.poll() is None:
            # Only this exact child tree, not game processes discovered by name.
            subprocess.run(['taskkill', '/PID', str(child.pid), '/T', '/F'], capture_output=True)
        save(CONTROL / 'owner.json', {'pid': os.getpid(), 'child_pid': child.pid if child else None,
                                    'status': 'interrupted-reconcile', 'log': str(out)})
        raise RuntimeError('Interrupted; logs/accounting retained. Verify cleanup before reconcile')
    events = [json.loads(line) for line in (out / 'events.jsonl').read_text(encoding='utf-8').splitlines() if line.strip().startswith('{')]
    errors = [e for e in events if e.get('type') == 'error']
    failed_tools = [e for e in events if e.get('type') == 'tool_use'
                    and e.get('part', {}).get('state', {}).get('status') == 'error']
    sessions = {e['sessionID'] for e in events if e.get('sessionID')}
    if child.returncode != 0 or errors or len(sessions) != 1:
        raise RuntimeError('Provider/session failure; no automatic retry; see ' + str(out))
    session = sessions.pop()
    models = verify_routing(exe, major, session, out)
    if models != {tuple(MODEL.split('/', 1))}:
        raise RuntimeError('Unexpected actual primary model: ' + str(models))
    after = status(ROOT)
    runtime_clear()
    if check:
        if hashes() != before_hashes or after != before:
            raise RuntimeError('Migration check mutated authoritative state; reconcile before continuation')
        tools = {e.get('part', {}).get('tool') for e in events if e.get('type') == 'tool_use'}
        text = '\n'.join(e.get('part', {}).get('text', '') for e in events if e.get('type') == 'text')
        if not {'read', 'bash'} <= tools or 'MIGRATION_TOOLS_OK' not in text:
            raise RuntimeError('Diagnostic did not exercise required actual tools')
    else:
        if after.get('unfinished') or after.get('unreported_highwater'):
            raise RuntimeError('Unfinished accounting retained; stop and recover, no automatic next invocation')
        if hashes() == before_hashes:
            raise RuntimeError('No durable workflow progress; stop rather than repeat confirmations')
    save(out / 'result.json', {'status': 'passed', 'session_id': session, 'model': MODEL,
                             'accounting_before': before, 'accounting_after': after,
                             'recovered_tool_errors': len(failed_tools), 'check': check})
    save(CONTROL / 'owner.json', {'pid': os.getpid(), 'status': 'idle', 'log': str(out)})
    print(json.dumps({'status': 'passed', 'log': str(out), 'accounting': after}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['once', 'repeat', 'check', 'stop', 'resume', 'reconcile'])
    parser.add_argument('--check', action='store_true', help='repeat diagnostics only; no RE')
    parser.add_argument('--timeout', type=int, default=3600)
    parser.add_argument('--max-invocations', type=int, default=0, help='0 means until stopped')
    args = parser.parse_args()
    os.chdir(ROOT)
    assert_writable_target(CONTROL).mkdir(parents=True, exist_ok=True)
    stop = CONTROL / 'STOP'
    lock = CONTROL / 'executor.lock'
    owner = CONTROL / 'owner.json'
    if args.action == 'stop':
        save(stop, {'requested_utc': dt.datetime.now(dt.timezone.utc).isoformat()})
        print('Stop requested; current invocation may finish, no next one starts.')
        return
    if args.action in ('resume', 'reconcile'):
        if lock.exists():
            data = json.loads(lock.read_text())
            if alive(data['pid']):
                raise RuntimeError('Executor lock still owned by a live/unresolved process')
            if args.action != 'reconcile':
                raise RuntimeError('Stale lock: verify runtime/accounting, then explicitly reconcile')
        if owner.exists():
            child_pid = json.loads(owner.read_text()).get('child_pid')
            if child_pid and alive(child_pid):
                raise RuntimeError('Prior OpenCode child is live/unresolved; do not clear its ownership')
        if list((ROOT / 'runs' / 'opencode-migration').glob('*.lock')):
            raise RuntimeError('Unresolved specialist lock; inspect bridge receipt/process before reconciliation')
        runtime_clear()
        s = status(ROOT)
        if s.get('unfinished') or s.get('unreported_highwater') or s['decision'] in ('recover_interrupted_iteration', 'update_factual_state', 'reconcile_accounting'):
            raise RuntimeError('Recover authoritative accounting before unlocking: ' + str(s))
        if args.action == 'reconcile':
            assert_writable_target(lock).unlink(missing_ok=True)
            save(owner, {'status': 'reconciled', 'pid': os.getpid()})
        assert_writable_target(stop).unlink(missing_ok=True)
        print('Stop cleared; no executor started.')
        return
    if args.timeout < 1 or args.max_invocations < 0:
        parser.error('timeout must be positive; max-invocations must be nonnegative')
    if stop.exists():
        print('Stopped: explicit resume required. No invocation started.')
        return
    if owner.exists() and json.loads(owner.read_text()).get('status') not in ('idle', 'reconciled'):
        raise RuntimeError('Unresolved prior ownership: inspect owner.json, reconcile before restarting')
    fd = os.open(assert_writable_target(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, json.dumps({'pid': os.getpid()}).encode())
    os.close(fd)
    good = False
    try:
        count = 0
        while not stop.exists():
            invoke(args.check or args.action == 'check', args.timeout)
            count += 1
            if args.action != 'repeat' or (args.max_invocations and count >= args.max_invocations):
                break
            # Interruptible pacing, not automatic error retry or busy polling.
            for _ in range(20):
                if stop.exists():
                    break
                time.sleep(.25)
        good = True
    finally:
        if good:
            assert_writable_target(lock).unlink(missing_ok=True)
        else:
            print('Stopped on failure; ownership/log marker retained for explicit reconciliation.', file=sys.stderr)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, FileExistsError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
