"""Focused background-safe reader for the schema22 paid return installer."""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_terminal  # noqa: E402


def read(path):
    session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
    committed = session.resume(path)
    state = {
        'level': session.level,
        'entry': dict(session.entry_point),
        'committed': dict(committed),
        'owner': sorted([row['reference'], row['amount']]
                        for row in session._inventory_rows()),
        'ledger': {person: dict(rows)
                   for person, rows in session.script_owners.items()},
    }
    session.walk_enable()
    plan_stream = io.StringIO()
    session.walk_go('L10.P540_Turbernian_Commander', plan_stream)
    page = session.walk_open()
    if page is None or page.get('phrase_key') != 7649:
        raise SystemExit('paid resume reader did not reach page7649: %r'
                         % (None if page is None else page.get('phrase_key')))
    state['page'] = page['phrase_key']
    state['selectable'] = list(page.get('selectable_keys') or ())
    session.choose(7651)
    state['after'] = {
        'committed': dict(session.committed),
        'owner': sorted([row['reference'], row['amount']]
                        for row in session._inventory_rows()),
        'ledger': {person: dict(rows)
                   for person, rows in session.script_owners.items()},
        'view': session.view,
        'item_commands': list((session.closed_view or {}).get(
            'item_commands') or ()),
        'quest_requests': list(session.quest_requests or ()),
    }
    return state


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        raise SystemExit('usage: schema22_paid_resume_reader.py PATH')
    print(json.dumps(read(args[0]), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
