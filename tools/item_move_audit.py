"""Bounded differential audit for item moves and retained native captures.

Questions an agent actually asks:

  list             enumerate placed replies that carry item commands
  placed           compare one placed reply's evaluator command with the raw
                   packaged CScript node and its item template
  capture          summarize the Hero owner rows a retained native capture
                   recorded at one route stage (parsed, raw_0xc0 and the
                   independent snapshot representation)
  capture-check    run the ordinary Kotar line consumer for that stage and
                   compare it with the native capture; inject an
                   omission/duplicate/amount/reference/role/snapshot/consumer error and
                   require a failure

Output is deliberately small: counts, references, rows and a verdict. Raw
700 KB capture JSON, screenshots and full graphs are never printed.

Usage:
  python tools/item_move_audit.py list
  python tools/item_move_audit.py placed --level l10_1 --x 210 --y 125 --reply 7629
  python tools/item_move_audit.py capture --capture PATH --stage REPLY_STAGE
  python tools/item_move_audit.py capture-check --capture PATH --stage REPLY_STAGE
  python tools/item_move_audit.py capture-check --capture PATH --stage REPLY_STAGE --inject omit

Exit codes: 0 pass, 1 mismatch, 2 refusal or missing input.
"""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _path in (_ROOT, os.path.join(_ROOT, 'replay')):
    if _path not in sys.path:
        sys.path.insert(0, _path)

ADD_ITEM = 0x05000004
REMOVE_ITEM = 0x05000005
CAPTURE_PHASES = ('before', 'after_settle')
CAPTURE_EDGES = ('before', 'no_input_control', 'immediate_pre_input',
                 'after_1s', 'after_settle')
#: The ordinary consumer's remembered replies, one route per captured stage.
#: Row indices are the display_keys positions the consumer's own page exposes;
#: a changed page is refused, never silently reselected.
PORT_ROUTES = {
    'early_reply_0x3AAD': (0x3551, 0x3AAD),
    'stage2_reply_0x31B4': (0x3551, 0x31AD, 0x31B4),
    'terminal_reply_0x3583': (0x3551, 0x3AAD, 0x3583),
}
PORT_ROWS = {
    'early_reply_0x3AAD': ('1', '1'),
    'stage2_reply_0x31B4': ('1', '2', '1'),
    'terminal_reply_0x3583': ('1', '1', '1'),
}
ITEM_LINE = re.compile(r'^\s+(\d+) / (\d+) / (-?\d+)', re.M)


def _paks():
    from automation.host_paths import resolve_host_path
    from pak_reader import Pak

    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    return {
        'levels': Pak(os.path.join(base, 'levels.pak')),
        'scripts': Pak(os.path.join(base, 'scripts.pak')),
        'sdb': Pak(os.path.join(base, 'sdb.pak')),
        'items': Pak(os.path.join(base, 'items.pak')),
        'saves': os.path.join(os.path.dirname(base), 'Saves'),
    }


def _common(paks, area_key='RL_5', save_name='slot1.sav'):
    from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                level_person_names)
    from save_reader import load_vars, load_world

    with open(os.path.join(paks['saves'], save_name), 'rb') as stream:
        _tag, world = load_world(stream.read())
    _count, rows = load_vars(world)
    stored = {name: float(value) for name, value, _flags in rows}
    session = configured_session_inputs(area_key)
    return dict(person_parameters={'REPUTATION': stored['slava']},
                item_counts=hero_item_counts(world, paks['sdb']),
                level_persons=level_person_names(paks['levels']),
                hero_sheet_parameters=session['hero_sheet_parameters'],
                item_grants=session['item_grants'],
                dialog_enabled={2: 100.0}, day_night=1.0,
                random_seed=12345, days_from_beginning=410732.0)


def iter_placed_item_moves(paks=None, area_key='RL_5'):
    from dialogue_entry import (DialogueEntryError, placed_dialogue_page,
                                placed_person_entry)
    from placed_dialogue import choose_placed_reply
    from sef_text import level_inhabitants
    from save_reader import load_vars, load_world

    paks = paks or _paks()
    with open(os.path.join(paks['saves'], 'slot1.sav'), 'rb') as stream:
        _tag, world = load_world(stream.read())
    _count, save_rows = load_vars(world)
    common = _common(paks, area_key)
    seen = set()
    for member in paks['levels'].by_name:
        if not member.lower().endswith('.sef'):
            continue
        parts = member.replace('/', '\\').split('\\')
        level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
        try:
            rows = level_inhabitants(paks['levels'], level, sef_name=member)
        except Exception:
            continue
        for row in rows:
            try:
                entry = placed_person_entry(paks['levels'], paks['scripts'],
                                            level, position=tuple(row[1]))
            except DialogueEntryError:
                continue
            key = (level, entry['dialogue_member'])
            if key in seen:
                continue
            seen.add(key)
            try:
                first = placed_dialogue_page(paks['scripts'], entry, save_rows,
                                             **common)
            except Exception:
                continue
            pages = [('page', None, first)]
            for reply in first['reply_keys']:
                try:
                    pages.append(('reply', reply, placed_dialogue_page(
                        paks['scripts'], entry, save_rows,
                        state_overrides=choose_placed_reply(first, reply),
                        **common)))
                except Exception:
                    pass
            for kind, reply, page in pages:
                for command in page.get('item_commands') or ():
                    yield {
                        'level': level,
                        'position': tuple(row[1]),
                        'dialogue_member': entry['dialogue_member'],
                        'kind': kind,
                        'reply': reply,
                        'command': command,
                    }


def raw_item_commands(scripts, member):
    """Tag-48 item commands decoded straight from the packaged resource."""
    from cs_reader import read_cs

    nodes = read_cs(scripts.read(member))['nodes']
    out = []
    for index, node in enumerate(nodes):
        if node.tag != 48:
            continue
        try:
            command = int(node.f64)
        except Exception:
            continue
        if command not in (ADD_ITEM, REMOVE_ITEM):
            continue
        args = []
        for step in range(3):
            link = node.dword.get(0x18 + step * 4)
            if not link or link[0] != 'node':
                break
            arg = nodes[link[1]]
            if arg.tag == 22 and isinstance(arg.s, bytes):
                args.append(arg.s.decode('cp1251', 'replace'))
            elif arg.tag == 24:
                args.append(float(arg.f64))
            else:
                args.append(None)
        if len(args) < 3:
            continue
        out.append({'node': index, 'command_id': command,
                    'person': args[0], 'reference': args[1],
                    'amount': args[2],
                    'direction': 'in' if command == ADD_ITEM else 'out'})
    return out


def placed_audit(level, x, y, reply):
    from dialogue_entry import (placed_dialogue_page, placed_person_entry)
    from placed_dialogue import choose_placed_reply
    from save_reader import load_vars, load_world
    from inventory import (CurrentInventory, ScriptPersonOwnerBinding,
                           apply_person_item_moves, parse_tag4_item_record,
                           technical_item_references)

    paks = _paks()
    with open(os.path.join(paks['saves'], 'slot1.sav'), 'rb') as stream:
        _tag, world = load_world(stream.read())
    _count, save_rows = load_vars(world)
    common = _common(paks)
    entry = placed_person_entry(paks['levels'], paks['scripts'], level,
                                position=(x, y))
    first = placed_dialogue_page(paks['scripts'], entry, save_rows, **common)
    if reply not in first['reply_keys']:
        raise ValueError('reply %r is not on the first page' % (reply,))
    page = placed_dialogue_page(
        paks['scripts'], entry, save_rows,
        state_overrides=choose_placed_reply(first, reply), **common)
    evaluator = [command for command in page.get('item_commands') or ()
                 if command.get('person') == 'Hero']
    raw = raw_item_commands(paks['scripts'], entry['dialogue_member'])
    references = technical_item_references(
        paks['sdb'].read(r'sdb\items\tech_names.sdb'))
    owner = ScriptPersonOwnerBinding('Hero', CurrentInventory((), 0, 0))
    details = []
    ok = bool(evaluator)
    for command in evaluator:
        matches = [node for node in raw
                   if node['command_id'] == command.get('command_id')
                   and node['person'] == command.get('person')
                   and node['reference'] == command.get('reference')
                   and node['amount'] == command.get('amount')]
        name = command.get('reference')
        reference = references.get(name)
        if reference is None:
            ok = False
            detail = {'reference': name, 'error': 'unknown technical name'}
        else:
            template = parse_tag4_item_record(
                paks['items'].read(r'items\data\%d.itm' % reference))
            if template['template_id'] != reference:
                ok = False
                detail = {'reference': name, 'error': 'template identity mismatch'}
            else:
                try:
                    after = apply_person_item_moves(
                        owner, [command], paks['sdb'], paks['items'])
                except Exception as error:       # noqa: BLE001
                    ok = False
                    detail = {'reference': name, 'error': str(error)}
                else:
                    detail = {
                        'reference': name,
                        'technical_reference': reference,
                        'template_header': list(template['unresolved_header']),
                        'applied': [(item.kind, item.item_reference, item.amount)
                                    for item in after.current_owner.items],
                    }
        detail.update({
            'command_id': command.get('command_id'),
            'amount': command.get('amount'),
            'raw_matching_nodes': [node['node'] for node in matches],
            'effect_ambiguous': len(matches) > 1,
        })
        if not matches:
            ok = False
            detail['error'] = detail.get('error') or 'no matching packaged command'
        details.append(detail)
    return {
        'level': level, 'position': [x, y],
        'dialogue_member': entry['dialogue_member'],
        'reply': reply,
        'evaluator_item_commands': list(page.get('item_commands') or ()),
        'raw_item_command_count': len(raw),
        'checks': details,
        'verdict': 'PASS' if ok else 'FAIL',
        'native_runtime': 'UNRESOLVED: no retained native capture for this level',
    }


def _native_payload(sample):
    if sample.get('identity_gate') is not True:
        raise ValueError('capture identity gate is not true')
    if sample.get('foreground_gate') is not True:
        raise ValueError('capture foreground gate is not true')
    native = (sample.get('native') or {}).get('hero_owners_and_items')
    if not isinstance(native, dict):
        raise ValueError('capture has no Hero owner payload')
    roles = native.get('roles') or {}
    containers = native.get('containers') or {}
    current = containers.get('current_owner') or {}
    equipment = containers.get('equipment_owner') or {}
    if not native.get('hero_actor'):
        raise ValueError('capture has no Hero actor')
    for name, owner in (('current', current), ('equipment', equipment)):
        if owner.get('status') != 'resolved' or not owner.get('map_matches'):
            raise ValueError('capture %s owner is not resolved/unambiguous' % name)
        if roles.get(('current_owner' if name == 'current' else 'equipment_owner')) \
                != owner.get('owner_key'):
            raise ValueError('capture %s role binding disagrees' % name)
    items = current.get('items')
    if not isinstance(items, list) or not items:
        raise ValueError('capture current owner has no rows')
    for item in items:
        if item.get('stable') is not True:
            raise ValueError('capture item row is not stable')
    snapshot = sample.get('snapshot') or {}
    records = (snapshot.get('current_item_records') or {})
    identity = records.get('server_identity_rows') or []
    key = records.get('hero_server_actor_key')
    if not identity or key is None:
        raise ValueError('capture snapshot has no Hero identity row')
    if any(row.get('actor_key') != key for row in identity):
        raise ValueError('capture snapshot identity rows disagree')
    if records.get('script_selected_actor_key') != key:
        raise ValueError('capture snapshot selected actor is not the Hero')
    if records.get('hero_server_actor_name_region_cp1251') != 'Hero':
        raise ValueError('capture snapshot actor name is not Hero')
    return native, snapshot


def _rows_from_sample(sample):
    native, _snapshot = _native_payload(sample)
    return native['containers']['current_owner'].get('items') or []


def _decode_raw(item):
    raw = bytes.fromhex(item['raw_0xc0'])
    if len(raw) != 0xc0:
        raise ValueError('raw_0xc0 is not 192 bytes')
    return (struct.unpack_from('<I', raw, 0x08)[0],
            struct.unpack_from('<I', raw, 0xA8)[0],
            struct.unpack_from('<i', raw, 0xB0)[0])


def _alternative_rows(sample):
    _native, snapshot = _native_payload(sample)
    records = ((snapshot.get('current_item_records') or {})
               .get('item_records') or [])
    rows, raw_rows = [], []
    for record in records:
        if record.get('registry_bit_occupied') is False:
            continue
        if record.get('record_read_stable') is not True:
            raise ValueError('snapshot item record is not stable')
        raw = bytes.fromhex(record['raw_0xC0'])
        if len(raw) != 0xc0:
            raise ValueError('snapshot raw_0xC0 is not 192 bytes')
        decoded = (struct.unpack_from('<I', raw, 0x08)[0],
                   struct.unpack_from('<I', raw, 0xA8)[0],
                   struct.unpack_from('<i', raw, 0xB0)[0])
        parsed = (int(record['kind_u32_at_0x08']),
                  int(record['item_reference_u32_at_0xA8']),
                  int(record['amount_signed_i32_at_0xB0']))
        if decoded != parsed:
            raise ValueError('snapshot raw/parsed item row disagrees')
        rows.append(parsed)
        raw_rows.append(decoded)
    if not rows:
        raise ValueError('snapshot has no occupied item rows')
    return rows, raw_rows


def capture_samples(capture, stage):
    node = (capture.get('C021_route') or {}).get(stage)
    if not isinstance(node, dict):
        raise ValueError('capture has no route stage %r' % (stage,))
    if stage not in PORT_ROUTES:
        raise ValueError('no ordinary consumer route for stage %r' % (stage,))
    samples = {}
    for phase in CAPTURE_EDGES:
        sample = node.get(phase)
        if not isinstance(sample, dict):
            raise ValueError('capture stage %r has no %r phase' % (stage, phase))
        items = _rows_from_sample(sample)
        parsed = sorted((int(item.get('kind')), int(item.get('reference')),
                         item.get('amount_signed')) for item in items)
        raw = sorted(_decode_raw(item) for item in items)
        alternative, alternative_raw = _alternative_rows(sample)
        alternative = sorted(alternative)
        alternative_raw = sorted(alternative_raw)
        if not parsed or not raw:
            raise ValueError('capture %s/%s has no item rows' % (stage, phase))
        if not (parsed == raw == alternative == alternative_raw):
            raise ValueError(
                'capture representations disagree at %s/%s: parsed=%r raw=%r '
                'alternative=%r alternative_raw=%r'
                % (stage, phase, parsed, raw, alternative, alternative_raw))
        samples[phase] = {'rows': parsed, 'raw': raw,
                          'alternative': alternative}
    return samples


def consumer_rows(stage):
    """Rows printed by the ordinary foreground-free Kotar consumer."""
    route = PORT_ROUTES[stage]
    rows_in = PORT_ROWS[stage]
    directory = tempfile.mkdtemp(prefix='item-move-audit-', dir=os.path.join(_ROOT, 'runs'))
    checkpoint = os.path.join(directory, 'unused.json')
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    env['PYTHONUTF8'] = '1'
    try:
        process = subprocess.run(
            [sys.executable, '-B', '-m', 'replay.kotar_terminal',
             '--checkpoint-path', checkpoint],
            input='inspect\n' + '\n'.join(rows_in) + '\ninspect\nquit\n',
            encoding='utf-8', errors='strict', capture_output=True,
            timeout=120, cwd=_ROOT, env=env)
        if process.returncode != 0:
            raise ValueError('ordinary consumer exited %d: %s'
                             % (process.returncode, process.stderr.strip()[:200]))
        if os.path.exists(checkpoint):
            raise ValueError('ordinary consumer wrote an unused checkpoint')
    finally:
        shutil.rmtree(directory, ignore_errors=True)
    selected = tuple(int(value, 16) for value in
                     re.findall(r'Selected generated reply 0x([0-9A-Fa-f]+)',
                                process.stdout))
    if selected != route:
        raise ValueError('ordinary consumer selected %r, expected %r'
                         % (selected, route))
    blocks = process.stdout.split('Current owner:')
    if len(blocks) < 3:
        raise ValueError('ordinary consumer printed fewer than two owner blocks')
    before = sorted((int(kind), int(reference), int(amount))
                    for kind, reference, amount in ITEM_LINE.findall(blocks[1]))
    after = sorted((int(kind), int(reference), int(amount))
                   for kind, reference, amount in ITEM_LINE.findall(blocks[2]))
    if not before or not after:
        raise ValueError('ordinary consumer printed no item rows')
    return {'before': before, 'after': after, 'selected': selected,
            'settled': 'Session settled' in process.stdout,
            'stdout_bytes': len(process.stdout.encode('utf-8'))}


def capture_check(path, stage, inject=None):
    with open(path, 'r', encoding='utf-8') as stream:
        capture = json.load(stream)
    node = (capture.get('C021_route') or {}).get(stage)
    if not isinstance(node, dict):
        raise ValueError('capture has no route stage %r' % (stage,))
    injected = None
    if inject == 'role':
        owner = (node['before']['native']['hero_owners_and_items']
                 ['containers']['current_owner'])
        owner['owner_key'] = 999999
        injected = {'kind': 'role', 'owner_key': 999999}
    elif inject == 'snapshot':
        record = (node['before']['snapshot']['current_item_records']
                  ['item_records'][0])
        record['raw_0xC0'] = '00' * 0xc0
        injected = {'kind': 'snapshot', 'row': 'zeroed'}
    if inject in ('role', 'snapshot'):
        try:
            capture_samples(capture, stage)
        except ValueError as error:
            return {'verdict': 'FAIL', 'reason': 'identity/representation guard rejected injection',
                    'injected': injected, 'error': str(error)}, 1
        return {'verdict': 'FAIL', 'reason': 'injection was not detected',
                'injected': injected}, 1
    samples = capture_samples(capture, stage)
    consumer = consumer_rows(stage)
    controls = {
        'no_input_stable': (samples['before']['rows']
                            == samples['no_input_control']['rows']),
        'pre_input_stable': (samples['before']['rows']
                             == samples['immediate_pre_input']['rows']),
        'post_stable': (samples['after_1s']['rows']
                        == samples['after_settle']['rows']),
        'stage_delta': (samples['immediate_pre_input']['rows']
                        != samples['after_1s']['rows'])
                       == (stage == 'terminal_reply_0x3583'),
    }
    if not all(controls.values()):
        return {'verdict': 'FAIL', 'reason': 'capture edge control failed',
                'edge_controls': controls}, 1
    if inject == 'consumer':
        if not consumer['after']:
            return {'verdict': 'REFUSED', 'error': 'no consumer row to mutate'}, 2
        kind, reference, amount = consumer['after'][-1]
        consumer['after'][-1] = (kind, reference + 1, amount)
        injected = {'kind': 'consumer', 'row': list(consumer['after'][-1])}
    expected = {'before': list(consumer['before']),
                'after_settle': list(consumer['after'])}
    observed = {phase: list(samples[phase]['rows']) for phase in CAPTURE_PHASES}
    compared = {phase: list(observed[phase]) for phase in CAPTURE_PHASES}
    if inject in ('omit', 'duplicate', 'amount', 'reference'):
        if not compared['after_settle']:
            return {'verdict': 'REFUSED', 'error': 'no observed row to mutate'}, 2
        if inject == 'omit':
            removed = compared['after_settle'].pop()
            injected = {'kind': 'omit', 'row': list(removed)}
        elif inject == 'duplicate':
            duplicated = compared['after_settle'][-1]
            compared['after_settle'].append(duplicated)
            injected = {'kind': 'duplicate', 'row': list(duplicated)}
        elif inject == 'amount':
            kind, reference, amount = compared['after_settle'][-1]
            compared['after_settle'][-1] = (kind, reference,
                                            0 if amount in (None, 0) else amount + 1)
            injected = {'kind': 'amount', 'row': list(compared['after_settle'][-1])}
        else:
            kind, reference, amount = compared['after_settle'][-1]
            compared['after_settle'][-1] = (kind, reference + 1, amount)
            injected = {'kind': 'reference', 'row': list(compared['after_settle'][-1])}
    elif inject not in (None, 'consumer'):
        return {'verdict': 'REFUSED',
                'error': 'unknown injection %r' % (inject,)}, 2
    matches = {phase: compared[phase] == expected[phase]
               for phase in CAPTURE_PHASES}
    verdict = 'PASS' if all(matches.values()) else 'FAIL'
    if inject and verdict != 'FAIL':
        return {'verdict': 'FAIL', 'reason': 'injection was not detected',
                'injected': injected, 'matches': matches}, 1
    if stage == 'terminal_reply_0x3583' and not consumer['settled']:
        return {'verdict': 'FAIL', 'reason': 'consumer did not settle',
                'consumer': consumer}, 1
    if stage != 'terminal_reply_0x3583' and consumer['settled']:
        return {'verdict': 'FAIL', 'reason': 'non-terminal stage settled',
                'consumer': consumer}, 1
    return {
        'verdict': verdict,
        'stage': stage,
        'observed': {phase: [list(row) for row in compared[phase]]
                     for phase in CAPTURE_PHASES},
        'consumer': {'before': [list(row) for row in consumer['before']],
                     'after': [list(row) for row in consumer['after']],
                     'selected': ['0x%X' % key for key in consumer['selected']],
                     'settled': consumer['settled'],
                     'stdout_bytes': consumer['stdout_bytes']},
        'matches': matches,
        'edge_controls': controls,
        'injected': injected,
    }, 0 if verdict == 'PASS' else 1


def _emit(result):
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    placed = sub.add_parser('placed')
    placed.add_argument('--level', required=True)
    placed.add_argument('--x', type=int, required=True)
    placed.add_argument('--y', type=int, required=True)
    placed.add_argument('--reply', type=int, required=True)
    capture = sub.add_parser('capture')
    capture.add_argument('--capture', required=True)
    capture.add_argument('--stage', required=True)
    check = sub.add_parser('capture-check')
    check.add_argument('--capture', required=True)
    check.add_argument('--stage', required=True)
    check.add_argument('--inject', choices=('omit', 'duplicate', 'amount',
                                             'reference', 'role', 'snapshot',
                                             'consumer'))
    args = parser.parse_args(argv)

    try:
        if args.command == 'list':
            rows = []
            for item in iter_placed_item_moves():
                command = item['command']
                rows.append({
                    'level': item['level'],
                    'position': list(item['position']),
                    'dialogue_member': item['dialogue_member'],
                    'kind': item['kind'],
                    'reply': item['reply'],
                    'command_id': command.get('command_id'),
                    'person': command.get('person'),
                    'reference': command.get('reference'),
                    'amount': command.get('amount'),
                    'direction': command.get('direction', 'in'),
                })
            _emit({'count': len(rows), 'rows': rows})
            return 0
        if args.command == 'placed':
            result = placed_audit(args.level, args.x, args.y, args.reply)
            _emit(result)
            return 0 if result['verdict'] == 'PASS' else 1
        if args.command == 'capture':
            with open(args.capture, 'r', encoding='utf-8') as stream:
                capture = json.load(stream)
            samples = capture_samples(capture, args.stage)
            _emit({'stage': args.stage,
                   'phases': {phase: {'rows': [list(row) for row in samples[phase]['rows']],
                                      'representations_agree': True}
                              for phase in CAPTURE_PHASES}})
            return 0
        result, code = capture_check(args.capture, args.stage, args.inject)
        _emit(result)
        return code
    except (OSError, ValueError, KeyError) as error:
        _emit({'verdict': 'REFUSED', 'error': str(error)})
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
