import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.host_paths import assert_writable_target, resolve_host_path

RUN_DIR = ROOT / 'runs' / 'iteration1290-c069-terminal-policy'
MARKER = '__C069_POLICY_EDGE_RECORD__='
FULL_ROUTE = (
    'inspect\n3\ninspect\n1\ninspect\n1\nreenter\ninspect\n'
    '2\ninspect\n1\ninspect\nreenter\ninspect\n1\ndismiss\n'
    'reenter\ninspect\nquit\n'
)
CONNECTION_ROUTE = (
    'inspect\n3\ninspect\n1\ninspect\n1\ninspect\n1\n'
    'reenter\ninspect\n2\ninspect\n1\ninspect\n'
    'reenter\ninspect\n1\ndismiss\nreenter\ninspect\nquit\n'
)

PRODUCT_FILES = (
    'automation/host_paths.py',
    'replay/README.md',
    'replay/cs_dialogue.py',
    'replay/dialogue_delivery.py',
    'replay/dialogue_entry.py',
    'replay/dialogue_text.py',
    'replay/host_data.py',
    'replay/input_play.py',
    'replay/interaction.py',
    'replay/pak_reader.py',
    'replay/party.py',
    'replay/save_reader.py',
    'replay/zemfira_terminal.py',
    'tests/run_all.py',
)
OBSERVER_FILES = (
    'tests/test_zemfira_terminal.py',
    'runs/iteration1290-c069-terminal-policy/acceptance.py',
)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def project_pins():
    authoritative = resolve_host_path('authoritative_zlato2', must_exist=True)
    data_dir = resolve_host_path('pak_data_dir', must_exist=True)
    save_dir = authoritative / 'Saves'
    slot_paths = sorted(
        path for path in save_dir.iterdir()
        if path.is_file() and re.fullmatch(r'slot\d+\.sav', path.name,
                                           flags=re.IGNORECASE))
    if not any(path.name.lower() == 'slot1.sav' for path in slot_paths):
        raise AssertionError('configured authoritative slot1.sav is absent')
    input_paths = [data_dir / name for name in
                   ('levels.pak', 'scripts.pak', 'sdb.pak')]
    input_paths.extend(slot_paths)
    return {
        'product_sha256': {
            name: sha256(ROOT / Path(name)) for name in PRODUCT_FILES
        },
        'observer_sha256': {
            name: sha256(ROOT / Path(name)) for name in OBSERVER_FILES
        },
        'configuration': {
            'host_config': 'local/host.json',
            'host_config_sha256': sha256(ROOT / 'local' / 'host.json'),
            'authoritative_root': str(authoritative),
            'pak_data_dir': str(data_dir),
            'save_dir': str(save_dir),
            'name_capture': 'evidence/rl5-hero-name-capture.json',
            'name_capture_sha256': sha256(
                ROOT / 'evidence' / 'rl5-hero-name-capture.json'),
        },
        'input_sha256': {
            str(path): sha256(path) for path in input_paths
        },
    }


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run_process(argv, stdin, extra_env=None):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    environment['PYTHONUTF8'] = '1'
    if extra_env:
        environment.update(extra_env)
    result = subprocess.run(
        argv, input=stdin, cwd=str(ROOT), env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=240)
    return {
        'argv': list(argv),
        'stdin': stdin,
        'cwd': str(ROOT),
        'environment_overrides': dict(extra_env or {}),
        'returncode': result.returncode,
        'stdout': result.stdout,
        'stderr': result.stderr,
    }


def cli_argv(importtime=False):
    argv = [sys.executable, '-B']
    if importtime:
        argv.extend(('-X', 'importtime'))
    argv.extend(('-m', 'replay.zemfira_terminal'))
    return argv


def observations(output):
    policy_records = []
    page_records = []
    for line in output.splitlines():
        if 'Stored policy/readback: ' in line:
            encoded = line.split('Stored policy/readback: ', 1)[1]
            policy_records.append(json.loads(encoded.rstrip('.')))
        if 'Current page payload: ' in line:
            encoded = line.split('Current page payload: ', 1)[1]
            page_records.append(json.loads(encoded))
    return {'policy_records': policy_records, 'page_records': page_records}


def check_full_route(record, label, connection_retry=False):
    check(record['returncode'] == 0,
          '%s exit=%s stderr=%s stdout=%s' %
          (label, record['returncode'], record['stderr'], record['stdout']))
    if '-X' not in record['argv']:
        check(record['stderr'] == '', '%s wrote unexpected stderr' % label)
    output = record['stdout']
    check('Applied generated reply 0x1127' in output,
          '%s did not select the authored 4391 edge' % label)
    check('Applied generated reply 0x115B' in output,
          '%s did not apply the authored 4443 order' % label)
    check('Applied generated reply 0x238' in output,
          '%s did not select the source-supported 568 close' % label)
    check('Applied generated reply 0x19F5' in output and
          'Applied generated reply 0x384' in output,
          '%s did not complete C068 topic 6645 and reply 900' % label)
    check('Phrase 0x112A: Конечно. Что ты хотел?' in output,
          '%s lacked the exact generated 4394 page' % label)
    check('Phrase 0x260D: Хорошо, я так и сделаю.' in output,
          '%s lacked the exact generated 9741 page' % label)
    check('reply 0x116E] [not offered:' in output and
          'reply 0x1196] [not offered:' in output,
          '%s offered the unsupported 4462/4502 rows' % label)
    check('Phrase 0x383: Как скажешь, Cergx . Только возвращайся, ладно?' in output,
          '%s did not retain scoped Cergx presentation' % label)
    check(output.count('Phrase 0x376:') == 2,
          '%s did not return to the initial page after 568' % label)
    check(output.count('Phrase 0x3AF2:') == 2,
          '%s did not complete the C068 add-back and repeat entry' % label)
    check('Admitted party roster: empty (companion count 0).' in output,
          '%s did not expose the absent roster member' % label)
    check('reply 0x3AF0] [not offered:' in output,
          '%s offered the unsupported 15088 row' % label)
    check('Page dismissed by explicit PORT_ONLY policy' in output,
          '%s omitted the explicit PORT_ONLY dismissal' % label)
    check('Session closed; no persistence performed.' in output,
          '%s did not terminate through the ordinary read-only command' % label)
    check('tkinter' not in record['stderr'].casefold(),
          '%s loaded Tk' % label)

    observed = observations(output)
    policies = observed['policy_records']
    pages = observed['page_records']
    extra = 1 if connection_retry else 0
    check(len(policies) == 8 + extra,
          '%s inspection count differs from the route' % label)
    check(len(pages) == 8 + extra,
          '%s structured page count differs from the route' % label)
    expected_status = ['unknown', 'unknown'] + (['unknown'] if extra else []) + ['stored'] * 6
    expected_active = ([True, True] + ([True] if extra else [])
                       + [True, True, True, False, True, True])
    check([item['status'] for item in policies] == expected_status,
          '%s did not keep the initial order unknown until the actual setter' % label)
    check([item['active_in_roster'] for item in policies] == expected_active,
          '%s did not distinguish policy state from active roster membership' % label)
    check(policies[0]['policy_code'] is None and
          policies[1]['policy_code'] is None,
          '%s defaulted an unknown policy code' % label)
    for item in policies[2 + extra:]:
        check(item['policy_code'] == 1 and
              item['policy_name'] == 'CMD_ALLY_ALL_TARGET',
              '%s lost the stored named code-1 order' % label)
        check(item['readback']['readback'] == 'POLICY_SET' and
              item['readback']['policy_code'] == 1 and
              item['readback']['decision_supported'] is False and
              item['readback']['decision'] is None and
              item['state_flag'] is None,
              '%s fabricated or misread the bounded policy decision' % label)
    expected_pages = [
        [886, 892, 6645, 4391],
        [4394, 4443, 4462, 4502],
    ]
    if extra:
        expected_pages.append([4394, 4443, 4462, 4502])
    expected_pages.extend([
        [9741, 568],
        [886, 892, 6645, 4391],
        [899, 900],
        None,
        [15090, 15088],
        [15090, 15088],
    ])
    actual_pages = [item['keys'] if item is not None else None for item in pages]
    check(actual_pages == expected_pages,
          '%s source-generated page sequence differs: expected=%r actual=%r'
          % (label, expected_pages, actual_pages))
    start = 2 + extra
    check(pages[start]['source_lines'] ==
          ['Хорошо, я так и сделаю.', '*уйти*'] and
          pages[start]['presented_lines'] ==
          ['Хорошо, я так и сделаю.', '*уйти*'],
          '%s lost the exact 9741/568 source and presentation' % label)
    c068 = start + 2
    check(pages[c068]['source_lines'][0] ==
          'Как скажешь, %%HeroName . Только возвращайся, ладно?' and
          pages[c068]['presented_lines'][0] ==
          'Как скажешь, Cergx . Только возвращайся, ладно?',
          '%s conflated raw and presented Cergx source' % label)
    check(output.count('Persisted RL_5 inputs: '
                       'L23_zevfira_povtor=10.0, HeroHasParty=2.0.')
          == 8 + extra,
          '%s inspection changed or omitted persisted save values' % label)
    return observed


def _policy_edge_child():
    import replay.zemfira_terminal as terminal

    session = terminal.ZemfiraTerminalSession()
    original = terminal.apply_zemfira_branch
    original_choose = session._choose
    record = {
        'injection_count': 0,
        'effect_edge_suppressed': False,
        'restored_exact_callable': False,
        'before': None,
        'after': None,
    }

    def disconnect_once(candidate, calculated):
        if (calculated.get('selected_reply_key') == 4443
                and calculated.get('policy_commands')
                and record['injection_count'] == 0):
            record['injection_count'] += 1
            record['effect_edge_suppressed'] = True
            terminal.apply_zemfira_branch = original
            record['restored_exact_callable'] = (
                terminal.apply_zemfira_branch is original)
            return None
        return original(candidate, calculated)

    def observe_choice(row, stream):
        observe_failure = (
            record['before'] is None
            and session.page is not None
            and tuple(session.page.get('keys', ()))[0] == 4394
            and row == 1)
        if not observe_failure:
            return original_choose(row, stream)
        record['before'] = session.snapshot()
        try:
            return original_choose(row, stream)
        finally:
            record['after'] = session.snapshot()

    terminal.apply_zemfira_branch = disconnect_once
    session._choose = observe_choice
    try:
        result = session.run()
        record['final_snapshot'] = session.snapshot()
        record['returncode'] = result
        sys.stderr.write(MARKER + json.dumps(
            record, ensure_ascii=False, sort_keys=True) + '\n')
        sys.stderr.flush()
        return result
    finally:
        terminal.apply_zemfira_branch = original
        session._choose = original_choose


def run_connection_case():
    script = Path(__file__).resolve()
    process = run_process(
        [sys.executable, '-B', str(script), '--policy-edge-child'],
        CONNECTION_ROUTE)
    before_marker, marker, json_record = process['stderr'].rpartition(MARKER)
    check(marker == MARKER, 'policy-edge child omitted its state record')
    process['stderr'] = before_marker
    details = json.loads(json_record.strip())
    check(process['returncode'] == 0,
          'policy-edge child failed: %s' % process)
    check(details['injection_count'] == 1 and
          details['effect_edge_suppressed'] is True,
          'shared policy-application edge was not disconnected once at 4443')
    check(details['restored_exact_callable'] is True,
          'exact shared effect callable was not restored before retry')
    check(details['before'] == details['after'],
          'refused 4443 changed the immediate supported state')
    check(details['before']['page_keys'] == [4394, 4443, 4462, 4502],
          'effect disconnection did not occur on the 4394 page')
    check(details['before']['delivery'] == {
        'generation': 2, 'active': True},
        'effect refusal changed the active delivery context')
    check(details['before']['policy_state']['status'] == 'unknown' and
          details['before']['policy_state']['policy_code'] is None,
          'effect refusal exposed a cached/fabricated policy')
    output = process['stdout']
    refusal = 'Refused: shared ally-policy effect did not update stored state'
    refusal_at = output.find(refusal)
    success_at = output.find('Phrase 0x260D:')
    check(refusal_at >= 0 and success_at > refusal_at,
          'the same-process retry did not publish success only after restoration')
    check('Phrase 0x260D:' not in output[:refusal_at],
          'the ablated route published its success page before the refusal')
    observed = check_full_route(process, 'same-process policy-edge recovery',
                                connection_retry=True)
    final = details['final_snapshot']
    check(details['returncode'] == 0 and
          final['party_members'] == ['L2_1.P143_Zemfira'] and
          final['session_state'] == {
              'L23_zevfira_povtor': 4.0, 'HeroHasParty': 2.0} and
          final['save_inputs'] == {
              'L23_zevfira_povtor': 10.0, 'HeroHasParty': 2.0} and
          final['policy_state']['policy_code'] == 1 and
          final['policy_state']['readback']['readback'] == 'POLICY_SET',
          'same-process retry did not finish with retained party and policy state')
    return {'process': process, 'connection_record': details,
            'observations': observed}


def copy_guarded_inputs(source_data, source_saves, guarded_root):
    guarded_data = guarded_root / 'Data'
    guarded_saves = guarded_root / 'Saves'
    for path in (guarded_root, guarded_data, guarded_saves):
        assert_writable_target(path, label='C069 guarded input copy')
    guarded_data.mkdir(parents=True, exist_ok=True)
    guarded_saves.mkdir(parents=True, exist_ok=True)

    paths = [source_data / name for name in
             ('levels.pak', 'scripts.pak', 'sdb.pak')]
    paths.extend(sorted(
        path for path in source_saves.iterdir()
        if path.is_file() and re.fullmatch(r'slot\d+\.sav', path.name,
                                           flags=re.IGNORECASE)))
    copied = {}
    for source in paths:
        target_dir = guarded_data if source.suffix.lower() == '.pak' else guarded_saves
        target = target_dir / source.name
        assert_writable_target(target, label='C069 guarded input file')
        shutil.copy2(source, target)
        copied[str(source)] = {
            'guarded_path': str(target),
            'sha256': sha256(target),
        }
    slot1 = next((guarded_saves / name for name in
                  ('slot1.sav', 'Slot1.sav', 'SLOT1.SAV')
                  if (guarded_saves / name).is_file()), None)
    if slot1 is None:
        raise AssertionError('guarded slot1.sav copy is absent')
    check(all(value['sha256'] == sha256(Path(source))
              for source, value in copied.items()),
          'guarded source copy is not byte-identical')
    return slot1, copied


def run_required_input_case(data_dir, save_dir):
    guarded_root = RUN_DIR / 'guarded-authoritative-copy'
    if guarded_root.exists():
        raise FileExistsError('refusing to overwrite existing guarded run copy: %s'
                              % guarded_root)
    assert_writable_target(guarded_root, label='C069 guarded authoritative copy')
    slot1, copied = copy_guarded_inputs(data_dir, save_dir, guarded_root)
    original = slot1.read_bytes()
    original_hash = hashlib.sha256(original).hexdigest()
    assert_writable_target(slot1, label='C069 corrupt only guarded slot1')
    override = {'ZLATO2RE_AUTHORITATIVE_ZLATO2': str(guarded_root)}
    try:
        slot1.write_bytes(b'')
        corrupted_hash = sha256(slot1)
        refusal = run_process(cli_argv(), 'quit\n', override)
    finally:
        slot1.write_bytes(original)
    restored_hash = sha256(slot1)
    check(restored_hash == original_hash,
          'guarded slot1 bytes did not restore at the same path')
    check(refusal['returncode'] == 2 and refusal['stdout'] == '',
          'corrupted guarded save was not rejected before publication: %s' % refusal)
    check('slot1.sav is unreadable' in refusal['stderr'],
          'actual configured save loader did not identify the corrupt source')

    retry = run_process(cli_argv(), FULL_ROUTE, override)
    retry_observations = check_full_route(retry, 'fresh guarded-source retry')
    restored_copies = {
        str(Path(value['guarded_path'])): sha256(Path(value['guarded_path']))
        for value in copied.values()
    }
    check(all(restored_copies[value['guarded_path']] == value['sha256']
              for value in copied.values()),
          'restored guarded archive/save copy differs from source')
    return {
        'guarded_root': str(guarded_root),
        'configured_override': override,
        'copied_inputs': copied,
        'corrupt_file': {
            'path': str(slot1),
            'original_sha256': original_hash,
            'corrupted_sha256': corrupted_hash,
            'restored_sha256': restored_hash,
            'same_path_restored': True,
        },
        'refusal_process': refusal,
        'fresh_retry_process': retry,
        'fresh_retry_observations': retry_observations,
        'restored_guarded_copy_sha256': restored_copies,
    }


def write_record(record):
    target = RUN_DIR / 'acceptance.json'
    assert_writable_target(target, label='C069 acceptance record')
    if target.exists():
        raise FileExistsError('refusing to overwrite acceptance record: %s' % target)
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                      encoding='utf-8')
    parsed = json.loads(target.read_text(encoding='utf-8'))
    check(parsed == record, 'acceptance record did not round-trip')


def main():
    if sys.argv[1:] == ['--policy-edge-child']:
        return _policy_edge_child()
    if sys.argv[1:]:
        raise SystemExit('unsupported harness argument')
    assert_writable_target(RUN_DIR, label='C069 acceptance run directory')
    if not RUN_DIR.is_dir():
        raise FileNotFoundError('run directory was not pre-created')
    if (RUN_DIR / 'acceptance.json').exists() or \
            (RUN_DIR / 'guarded-authoritative-copy').exists():
        raise FileExistsError('refusing to overwrite prior acceptance artifacts')

    before = project_pins()
    authoritative = resolve_host_path('authoritative_zlato2', must_exist=True)
    data_dir = resolve_host_path('pak_data_dir', must_exist=True)
    save_dir = authoritative / 'Saves'

    ordinary = run_process(cli_argv(importtime=True), FULL_ROUTE)
    ordinary_observations = check_full_route(ordinary, 'ordinary configured-input process')
    connection = run_connection_case()
    required_input = run_required_input_case(data_dir, save_dir)

    after = project_pins()
    check(before == after,
          'product/observer/configuration/authoritative-input pins changed')
    record = {
        'schema': 'c069-zemfira-terminal-policy-acceptance-v1',
        'iteration': 1290,
        'cycle': 'RE-C069',
        'scope': 'configured RL_5, packaged Zemfira D143, foreground-free PORT_ONLY terminal',
        'source_route': {
            '4391_to': [4394, 4443, 4462, 4502],
            'offered_from_4394': [4443],
            '4443_to': [9741, 568],
            'policy_command_id': '0x0400000A',
            'person': 'L2_1.P143_Zemfira',
            'policy': 'CMD_ALLY_ALL_TARGET',
            'stored_code': 1,
            'readback': 'POLICY_SET',
            'decision_supported': False,
            '568_requests_close': True,
        },
        'before_pins': before,
        'after_pins': after,
        'pins_unchanged': True,
        'ordinary_process': ordinary,
        'ordinary_observations': ordinary_observations,
        'connection_only_recovery': connection,
        'required_input_refusal_restoration_retry': required_input,
        'side_effects': {
            'authoritative_inputs_modified': False,
            'legacy_inputs_modified': False,
            'configured_durable_saves_modified': False,
            'game_or_dxwnd_process_started': False,
            'tk_loaded': False,
            'audio_playback': False,
            'intentional_mutation': required_input['corrupt_file']['path'],
            'intentional_mutation_scope': 'run-local guarded copy; exact same-path bytes restored',
        },
    }
    write_record(record)
    print(json.dumps({
        'acceptance': 'PASS',
        'ordinary_exit': ordinary['returncode'],
        'connection_exit': connection['process']['returncode'],
        'source_refusal_exit': required_input['refusal_process']['returncode'],
        'fresh_retry_exit': required_input['fresh_retry_process']['returncode'],
        'pins_unchanged': True,
        'record': str(RUN_DIR / 'acceptance.json'),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
