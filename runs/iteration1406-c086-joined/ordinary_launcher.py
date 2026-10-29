"""One-process passive acceptance launcher for Iter1406; calls the real CLI main."""
import dataclasses
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
os.chdir(ROOT)

import replay.kotar_terminal as terminal


def plain(value):
    if dataclasses.is_dataclass(value):
        return {field.name: plain(getattr(value, field.name))
                for field in dataclasses.fields(value)}
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in sorted(
            value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, (tuple, list)):
        return [plain(item) for item in value]
    if isinstance(value, set):
        return sorted((plain(item) for item in value),
                      key=lambda item: json.dumps(item, sort_keys=True))
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError('unsupported passive snapshot value: %s' % type(value).__name__)


def snapshot(session):
    owner = session.current_person_owner
    current = owner.current_owner
    rows = session.diary.storyline_rows(session.catalog)
    return {
        'owner_binding_identity': id(owner),
        'owner': plain(owner),
        'money': current.money,
        'item_count_1019': current.count_reference(1019),
        'inventory_items': plain(current.items),
        'script_state': plain(session.script_state),
        'quests': plain(session.quests),
        'diary': plain(session.diary),
        'journal_rows': plain(rows),
        'clock': plain(session.clock),
        'phase': session.phase,
        'admission': session.admission,
        'dialogue_index': session.dialogue_index,
        'delivery': plain(session.delivery),
        'presentation_ids': {
            'cached': session.presentation_cached_id,
            'mirror': session.presentation_mirror_id,
        },
        'page': plain(session.page),
    }


events = []
fault = {
    'callable': '%s.%s.dismiss_port_only' % (
        terminal.DialogueDelivery.__module__, terminal.DialogueDelivery.__name__),
    'injected_calls': 0,
    'error': 'ConnectionError: injected C086 clear-edge failure',
    'restored_exact': False,
}

session_type = terminal.KotarTerminalSession
for method_name in ('_dismiss', '_reenter', '_choose', '_start_repeat'):
    original_method = getattr(session_type, method_name)

    def observer(self, *args, _name=method_name, _original=original_method, **kwargs):
        before = snapshot(self)
        try:
            result = _original(self, *args, **kwargs)
        except BaseException as error:
            events.append({'kind': 'method', 'method': _name,
                           'result': None, 'error': type(error).__name__,
                           'before': before, 'after': snapshot(self)})
            raise
        events.append({'kind': 'method', 'method': _name,
                       'result': plain(result), 'before': before,
                       'after': snapshot(self)})
        return result

    setattr(session_type, method_name, observer)

original_run = session_type.run

def observe_run(self, *args, **kwargs):
    events.append({'kind': 'run', 'boundary': 'before', 'state': snapshot(self)})
    result = original_run(self, *args, **kwargs)
    events.append({'kind': 'run', 'boundary': 'after', 'result': result,
                   'state': snapshot(self)})
    return result

session_type.run = observe_run

delivery_type = terminal.DialogueDelivery
original_fault_edge = delivery_type.dismiss_port_only

def fail_first_clear(self):
    fault['injected_calls'] += 1
    fault['delivery_before'] = plain(self)
    delivery_type.dismiss_port_only = original_fault_edge
    fault['restored_exact'] = (
        delivery_type.dismiss_port_only is original_fault_edge)
    raise ConnectionError('injected C086 clear-edge failure')

delivery_type.dismiss_port_only = fail_first_clear

metadata = {
    'pid': os.getpid(),
    'argv': sys.argv,
    'entrypoint': 'replay.kotar_terminal.main',
    'entrypoint_module': terminal.main.__module__,
    'entrypoint_name': terminal.main.__name__,
    'ordinary_run_loop': 'KotarTerminalSession.run (original called by main)',
    'tkinter_loaded': 'tkinter' in sys.modules,
}
exit_code = None
try:
    exit_code = terminal.main(sys.argv[1:])
finally:
    if delivery_type.dismiss_port_only is fail_first_clear:
        delivery_type.dismiss_port_only = original_fault_edge
    fault['restored_after_run'] = (
        delivery_type.dismiss_port_only is original_fault_edge)
    (RUN_DIR / 'observations.json').write_text(json.dumps({
        'metadata': metadata,
        'fault': fault,
        'events': events,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
if exit_code:
    raise SystemExit(exit_code)
