"""Bounded supervisor for one ordinary Kotar terminal-main process."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
os.chdir(ROOT)

from automation.host_paths import resolve_host_path

project_root = Path(resolve_host_path('project_root')).resolve()
assert ROOT.resolve() == project_root, (ROOT, project_root)
assert RUN_DIR.resolve().is_relative_to(project_root)
for protected_name in ('authoritative_zlato2', 'authoritative_dxwnd', 'legacy_zlato2'):
    protected = Path(resolve_host_path(protected_name)).resolve()
    assert not RUN_DIR.resolve().is_relative_to(protected), (RUN_DIR, protected)

from host_data import pak_data_dir

run_path = RUN_DIR.resolve()
input_text = (
    'reenter\n'          # active-page refusal
    'dismiss\n'          # injected shared-edge failure
    'dismiss\n'          # exact same-command retry
    'inspect\n'
    'dismiss\n'          # repeated dismissal refusal
    '1\n'                # reply while dismissed refusal
    'reenter\n'
    'dismiss\n'
    'reenter\n'
    'reenter\n'          # active-page refusal
    '1\n'                # first ordinary generated reply
    'dismiss\n'          # later-page refusal
    '1\n1\n'              # finish the source-supported farewell route
    'repeat\n'
    '1\n'                # retained reply 0x321A
    'inspect\n'
    'journal\n'
    'quit\n'
)
(run_path / 'input.txt').write_bytes(input_text.encode('ascii'))

code_paths = [
    ROOT / 'replay' / 'kotar_terminal.py',
    ROOT / 'replay' / 'input_play.py',
    ROOT / 'replay' / 'interaction.py',
    ROOT / 'replay' / 'dialogue_delivery.py',
    ROOT / 'AUTONOMOUS_RE_TASK_PLAN.md',
    ROOT / 'local' / 'host.json',
    run_path / 'ordinary_launcher.py',
    run_path / 'supervisor.py',
]
resource_root = Path(pak_data_dir()).resolve()
resource_paths = [resource_root / name for name in (
    'levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]


def fingerprint(paths):
    result = {}
    for path in paths:
        path = Path(path).resolve()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result[str(path)] = {'bytes': path.stat().st_size, 'sha256': digest}
    return result


pinned_paths = code_paths + resource_paths
pins_before = fingerprint(pinned_paths)
command = [
    sys.executable, '-B', '-u', str(run_path / 'ordinary_launcher.py'),
    '--checkpoint-path', str(run_path / 'checkpoint.json'),
]
environment = os.environ.copy()
environment['PYTHONUTF8'] = '1'
existing_pythonpath = environment.get('PYTHONPATH', '')
environment['PYTHONPATH'] = os.pathsep.join(
    value for value in (str(ROOT), str(ROOT / 'replay'), existing_pythonpath) if value)
process = subprocess.Popen(
    command, cwd=ROOT, env=environment,
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
pid = process.pid
try:
    stdout_bytes, stderr_bytes = process.communicate(
        input_text.encode('ascii'), timeout=180)
except subprocess.TimeoutExpired:
    process.kill()  # exact child process created above
    stdout_bytes, stderr_bytes = process.communicate()
    (run_path / 'stdout.txt').write_bytes(stdout_bytes)
    (run_path / 'stderr.txt').write_bytes(stderr_bytes)
    (run_path / 'process.json').write_text(json.dumps({
        'pid': pid, 'command': command, 'exit_code': process.returncode,
        'timed_out': True,
    }, indent=2), encoding='utf-8')
    raise
exit_code = process.returncode
(run_path / 'stdout.txt').write_bytes(stdout_bytes)
(run_path / 'stderr.txt').write_bytes(stderr_bytes)
pins_after = fingerprint(pinned_paths)
observations_path = run_path / 'observations.json'
observations = json.loads(observations_path.read_text(encoding='utf-8'))
stdout_text = stdout_bytes.decode('utf-8')
stderr_text = stderr_bytes.decode('utf-8')

process_record = {
    'pid': pid,
    'command': command,
    'cwd': str(ROOT),
    'exit_code': exit_code,
    'timed_out': False,
    'entrypoint': observations['metadata']['entrypoint'],
    'stdin_path': str(run_path / 'input.txt'),
    'stdout_path': str(run_path / 'stdout.txt'),
    'stderr_path': str(run_path / 'stderr.txt'),
    'stdin_sha256': hashlib.sha256(input_text.encode('ascii')).hexdigest(),
    'stdout_sha256': hashlib.sha256(stdout_bytes).hexdigest(),
    'stderr_sha256': hashlib.sha256(stderr_bytes).hexdigest(),
    'pins_before': pins_before,
    'pins_after': pins_after,
    'pins_unchanged': pins_before == pins_after,
}
(run_path / 'process.json').write_text(
    json.dumps(process_record, indent=2), encoding='utf-8')


def check(name, condition, evidence=None):
    checks.append({'name': name, 'passed': bool(condition), 'evidence': evidence})


def same_core(left, right):
    keys = ('owner_binding_identity', 'owner', 'money', 'item_count_1019',
            'inventory_items', 'script_state', 'quests', 'diary', 'clock')
    return all(left.get(key) == right.get(key) for key in keys)


def page_signature(state):
    page = state['page']
    if page is None:
        return None
    return {key: page.get(key) for key in (
        'source', 'speaker', 'keys', 'display_keys', 'selectable_keys',
        'lines', 'source_lines', 'selected_reply_key', 'current_person_owner')}


events = observations['events']
method_events = [event for event in events if event.get('kind') == 'method']
run_start = next(event['state'] for event in events
                 if event.get('kind') == 'run' and event.get('boundary') == 'before')
run_end = next(event['state'] for event in events
               if event.get('kind') == 'run' and event.get('boundary') == 'after')
dismiss_events = [event for event in method_events if event['method'] == '_dismiss']
reenter_events = [event for event in method_events if event['method'] == '_reenter']
choose_events = [event for event in method_events if event['method'] == '_choose']
repeat_events = [event for event in method_events if event['method'] == '_start_repeat']
stdout_checks = {
    'admission': 'Admission: PORT_ONLY calculated L1_3 Kotar' in stdout_text,
    'help_scope': 'only available on the unanswered, effect-free initial page' in stdout_text,
    'two_dismissals': stdout_text.count('Dismissed unanswered initial Kotar page') == 2,
    'initial_close': stdout_text.count('Session settled: closed_initial') == 1,
    'repeat_close': stdout_text.count('Session settled: closed_repeat') == 1,
    'retained_321A_selected': 'Selected generated reply 0x321A (PORT_ONLY).' in stdout_text,
    'grant_readback': 'Item reference 1019 count: 1' in stdout_text,
    'journal_readback': 'key 482 |' in stdout_text,
    'dated_journal_readback': any(
        row.get('key') == 482 and row.get('date_text')
        for row in run_end.get('journal_rows', [])),
    'quit_no_autosave': 'Session closed; no autosave performed.' in stdout_text,
}
checks = []
check('ordinary_main_entrypoint',
      observations['metadata']['entrypoint'] == 'replay.kotar_terminal.main'
      and observations['metadata']['entrypoint_module'] == 'replay.kotar_terminal'
      and observations['metadata']['entrypoint_name'] == 'main'
      and 'Admission: PORT_ONLY calculated L1_3 Kotar' in stdout_text,
      observations['metadata'])
check('child_exit_zero', exit_code == 0 and not stderr_text,
      {'exit_code': exit_code, 'stderr': stderr_text})
check('finite_code_config_resource_pins_unchanged',
      process_record['pins_unchanged'], process_record['pins_before'])
check('fault_exact_callable_restored',
      observations['fault']['injected_calls'] == 1
      and observations['fault']['restored_exact'] is True
      and observations['fault']['restored_after_run'] is True,
      observations['fault'])
first_dismiss = dismiss_events[0] if dismiss_events else None
second_dismiss = dismiss_events[1] if len(dismiss_events) > 1 else None
check('fault_preserves_full_snapshot',
      first_dismiss is not None and first_dismiss['result'] is False
      and first_dismiss['before'] == first_dismiss['after'], first_dismiss)
check('same_command_retry_succeeds_once',
      second_dismiss is not None and second_dismiss['result'] is True
      and first_dismiss is not None
      and first_dismiss['before'] == second_dismiss['before']
      and second_dismiss['after']['delivery']['generation']
      == first_dismiss['before']['delivery']['generation'] + 1
      and second_dismiss['after']['delivery']['active'] is False
      and second_dismiss['after']['presentation_ids']['cached']
      == second_dismiss['after']['presentation_ids']['mirror']
      == second_dismiss['after']['delivery']['generation'],
      {'first': first_dismiss, 'retry': second_dismiss})
success_dismissals = [event for event in dismiss_events if event['result'] is True]
success_reentries = [event for event in reenter_events if event['result'] is True]
check('two_successful_dismiss_reentry_cycles',
      len(success_dismissals) == 2 and len(success_reentries) == 2
      and all(same_core(event['before'], event['after']) for event in success_dismissals)
      and all(same_core(event['before'], event['after']) for event in success_reentries),
      {'dismissals': len(success_dismissals), 'reentries': len(success_reentries)})
initial_page = page_signature(run_start)
reentered_pages = [page_signature(event['after']) for event in success_reentries]
check('same_source_page_and_owner_each_reentry',
      initial_page is not None and initial_page.get('source') == 'CSCRIPT_CALCULATED'
      and initial_page.get('speaker') == 'Верховный Жрец Котар'
      and len(reentered_pages) == 2
      and all(page == initial_page for page in reentered_pages)
      and all(event['after']['owner_binding_identity']
              == run_start['owner_binding_identity'] for event in success_reentries),
      {'initial': initial_page, 'reentered': reentered_pages,
       'owner_binding_identity': run_start['owner_binding_identity']})
expected_generations = {'dismiss': [2, 4], 'reenter': [3, 5]}
all_boundaries = [run_start, run_end]
for event in method_events:
    all_boundaries.extend((event['before'], event['after']))
check('shared_generation_sequence',
      [event['after']['delivery']['generation'] for event in success_dismissals]
      == expected_generations['dismiss']
      and [event['after']['delivery']['generation'] for event in success_reentries]
      == expected_generations['reenter']
      and all(state['delivery']['generation']
              == state['presentation_ids']['cached']
              == state['presentation_ids']['mirror']
              for state in all_boundaries),
      {'dismiss': expected_generations['dismiss'],
       'reenter': expected_generations['reenter'],
       'all_boundaries_synchronized': all(
           state['delivery']['generation']
           == state['presentation_ids']['cached']
           == state['presentation_ids']['mirror'] for state in all_boundaries)})
active_reentry_refusals = [event for event in reenter_events
                           if event['result'] is False and event['before']['page'] is not None]
double_dismiss_refusals = [event for event in dismiss_events
                           if event['result'] is False and event is not first_dismiss
                           and event['before']['admission'] == 'dismissed_initial']
later_page_dismissals = [event for event in dismiss_events
                         if event['result'] is False and event['before']['dialogue_index'] == 1]
dismissed_reply_refusals = [event for event in choose_events
                            if event['before']['page'] is None
                            and event['before']['admission'] == 'dismissed_initial']
check('invalid_contexts_refuse_without_mutation',
      len(active_reentry_refusals) >= 1 and len(double_dismiss_refusals) >= 1
      and len(later_page_dismissals) == 1 and len(dismissed_reply_refusals) == 1
      and all(event['before'] == event['after'] for event in
              active_reentry_refusals + double_dismiss_refusals
              + later_page_dismissals + dismissed_reply_refusals),
      {'active_reenter': len(active_reentry_refusals),
       'double_dismiss': len(double_dismiss_refusals),
       'later_page_dismiss': len(later_page_dismissals),
       'reply_while_dismissed': len(dismissed_reply_refusals)})
retained_page = repeat_events[0]['after']['page'] if repeat_events else None
retained_choice = next((event for event in choose_events
                        if event['before']['phase'] == 'retained_repeat'), None)
check('farewell_and_retained_321A_close_without_duplicates',
      stdout_checks['initial_close'] and stdout_checks['repeat_close']
      and retained_page is not None and 0x321A in retained_page.get('display_keys', [])
      and retained_choice is not None
      and retained_choice['before']['page']['display_keys'][1] == 0x321A
      and run_end['phase'] == 'closed_repeat'
      and run_end['item_count_1019'] == 1
      and sum(row.get('key') == 482 for row in run_end['journal_rows']) == 1,
      {'retained_page': retained_page, 'final_phase': run_end['phase'],
       'final_item_count_1019': run_end['item_count_1019'],
       'final_journal_rows': run_end['journal_rows']})
for name, result in stdout_checks.items():
    check('stdout_' + name, result, name)
check('checkpoint_not_written', not (run_path / 'checkpoint.json').exists(),
      str(run_path / 'checkpoint.json'))
acceptance = {
    'schema': 1,
    'iteration': 1406,
    'pid': pid,
    'checks': checks,
    'passed': sum(item['passed'] for item in checks),
    'total': len(checks),
    'errors': [item['name'] for item in checks if not item['passed']],
    'process_record': 'process.json',
    'observation_record': 'observations.json',
}
(run_path / 'acceptance.json').write_text(
    json.dumps(acceptance, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({
    'pid': pid, 'exit_code': exit_code,
    'passed': acceptance['passed'], 'total': acceptance['total'],
    'errors': acceptance['errors'], 'stdout_tail': stdout_text.splitlines()[-10:],
}, ensure_ascii=False, indent=2))
if acceptance['errors']:
    raise SystemExit(1)
