from __future__ import annotations

import hashlib
import io
import json
import os
from dataclasses import asdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
REPLAY = ROOT / 'replay'
sys.path[:0] = [str(ROOT), str(REPLAY)]
import dialogue_text
from dialogue_text import (UnsupportedDialogueToken,
                           expand_native_lines as expected_formatter,
                           token_names)
from replay.kotar_terminal import KotarTerminalSession

OUT = Path(__file__).resolve().parent
scenario = json.loads((ROOT / 'evidence' / 'scenarios' /
                       'kotar-stage2-selection.json').read_text(encoding='utf-8'))
captured_name = scenario['captured_player_name']
checkpoint = Path(sys.argv[1]).resolve()
session = KotarTerminalSession(checkpoint_path=checkpoint)
original = dialogue_text.expand_native_lines
state = {'injection_hits': 0, 'before_failure': None,
         'after_failure': None, 'formatter_restored_before_retry': False,
         'refusal_seen_before_retry': False}
presentations = []


def snapshot(value):
    return {'admission': value.admission, 'phase': value.phase,
            'page': repr(value.page), 'owner': asdict(value.current_person_owner),
            'script_state': dict(value.script_state),
            'quests': asdict(value.quests), 'diary': asdict(value.diary),
            'clock': asdict(value.clock), 'delivery': asdict(value.delivery)}


native_print_page = session._print_page


def capture_page(stream):
    page = session.page
    raw = list(page['source_lines'])
    shown = list(page['lines'])
    expected = expected_formatter(raw, captured_name)
    presentations.append({
        'display_keys': list(page['display_keys']),
        'selectable_keys': list(page.get('selectable_keys', ())),
        'source_lines': raw, 'presented_lines': shown,
        'expected_lines_from_scoped_capture': expected,
        'token_names': [token_names(line) for line in raw],
        'source_unchanged_for_plain_lines': all(
            raw_line == shown_line for raw_line, shown_line in zip(raw, shown)
            if not token_names(raw_line)),
        'matches_shared_strict_formatter': shown == expected,
    })
    native_print_page(stream)


session._print_page = capture_page


def disconnected_formatter(lines, name):
    state['injection_hits'] += 1
    state['before_failure'] = snapshot(session)
    state['failed_source_lines'] = list(lines)
    state['failed_name'] = name
    dialogue_text.expand_native_lines = original
    state['formatter_restored_at_failure'] = (
        dialogue_text.expand_native_lines is original)
    raise UnsupportedDialogueToken('injected formatter call-edge failure')


class SnapshotInput(io.StringIO):
    def readline(self, *args, **kwargs):
        if (state['injection_hits'] == 1 and state['after_failure'] is None):
            state['after_failure'] = snapshot(session)
            state['formatter_restored_before_retry'] = (
                dialogue_text.expand_native_lines is original)
            state['refusal_seen_before_retry'] = (
                'Refused: Kotar packaged dialogue text is not expandable:'
                in console.getvalue())
            state['refusal_output_before_retry'] = console.getvalue()
        return super().readline(*args, **kwargs)


dialogue_text.expand_native_lines = disconnected_formatter
console = io.StringIO()
commands = '1\n1\n1\n1\nsave\nquit\n'
returncode = session.run(stdin=SnapshotInput(commands), stdout=console)
if dialogue_text.expand_native_lines is not original:
    dialogue_text.expand_native_lines = original

items = {row.item_reference: row.amount
         for row in session.current_person_owner.current_owner.items}
record = {
    'commands': commands, 'returncode': returncode,
    'captured_name_from_required_input': captured_name,
    'injection_hits': state['injection_hits'],
    'failed_source_lines': state.get('failed_source_lines'),
    'failed_name': state.get('failed_name'),
    'formatter_restored_at_failure': state.get('formatter_restored_at_failure'),
    'formatter_restored_before_retry': state['formatter_restored_before_retry'],
    'refusal_seen_before_retry': state['refusal_seen_before_retry'],
    'before_failure': state['before_failure'],
    'after_failure': state['after_failure'],
    'snapshots_equal': state['before_failure'] == state['after_failure'],
    'presentations': presentations, 'stdout': console.getvalue(),
    'phase_after_retry_and_close': session.phase,
    'owner_person_name': session.current_person_owner.person_name,
    'owner_items': items,
    'diary_roots': asdict(session.diary)['roots'],
    'checkpoint_exists': checkpoint.is_file(),
    'checkpoint_sha256': hashlib.sha256(checkpoint.read_bytes()).hexdigest()
        if checkpoint.is_file() else None,
    'selected_keys': re.findall(
        r'Selected generated reply (0x[0-9A-F]+)', console.getvalue()),
}
checks = {
    'one_injected_call': record['injection_hits'] == 1,
    'exact_callable_restored_before_retry': record['formatter_restored_at_failure'] and record['formatter_restored_before_retry'],
    'refusal_and_supported_state_unchanged': record['refusal_seen_before_retry'] and record['snapshots_equal'],
    'same_choice_retry_and_close': record['returncode'] == 0 and record['selected_keys'] == ['0x3551', '0x3AAD', '0x3AAD', '0x3583'] and session.phase == 'closed_initial',
    'ordinary_retry_expanded_farewell': 'А теперь - удачи тебе, Вертас .' in record['stdout'] and '%%HeroName' not in record['stdout'] and 'Cergx' not in record['stdout'],
    'every_visible_line_matches_strict_source_expansion': all(page['matches_shared_strict_formatter'] for page in presentations),
    'no_token_lines_are_byte_identical': all(page['source_unchanged_for_plain_lines'] for page in presentations),
    'earned_owner_and_journal_preserved': session.current_person_owner.person_name == 'Hero' and items.get(1019) == 1 and len(record['diary_roots']) == 1 and record['diary_roots'][0]['key'] == 482,
    'explicit_checkpoint_saved': checkpoint.is_file() and 'Saved ' in record['stdout'],
}
record['checks'] = checks
record['status'] = 'passed' if all(checks.values()) else 'failed'
output = OUT / 'formatter-recovery.json'
output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                   encoding='utf-8')
print(json.dumps({'status': record['status'], 'checks': checks,
                  'artifact': str(output)}, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
