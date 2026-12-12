"""Compare recorded registry slots from two read_containers.py dumps of one session.

Legacy snapshots without occupancy evidence compare recorded rows only.
PID and manager equality are necessary, not proof against process or slot reuse.
"""
import argparse
import json
from pathlib import Path


_WORDS = ('item_id', 'row', 'kind', 'flags', 'base', 'uid', 'owner',
          'amount', 'condition', 'modifier_count')


def _word(value):
    return type(value) is int and 0 <= value <= 0xffffffff


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'duplicate JSON key: {key}')
        obj[key] = value
    return obj


def _load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_unique_object)


def _index(snapshot):
    slots = {}
    bound = snapshot.get('bound')
    if not _word(bound) or not bound:
        raise ValueError('invalid slot bound')
    bitmap = None
    if 'occupied_hex' in snapshot or 'read_errors' in snapshot:
        if snapshot.get('read_errors') != []:
            raise ValueError(f"unverified row reads: {snapshot.get('read_errors')}")
        encoded = snapshot.get('occupied_hex')
        if not isinstance(encoded, str) or len(encoded) != 2 * ((bound + 7) // 8):
            raise ValueError('invalid occupancy bitmap')
        bitmap = bytes.fromhex(encoded)
        if len(bitmap) != (bound + 7) // 8:
            raise ValueError('invalid occupancy bitmap')
    if not isinstance(snapshot.get('owners'), dict):
        raise ValueError('invalid owners')
    for owner, rows in snapshot['owners'].items():
        if not isinstance(rows, list) or not rows:
            raise ValueError(f'invalid rows for owner {owner}')
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f'invalid row for owner {owner}')
            for field in _WORDS:
                if not _word(row.get(field)):
                    raise ValueError(f'owner {owner}: missing or invalid {field}')
            key = row['item_id']
            if key >= bound or not row['row']:
                raise ValueError(f'invalid slot or row address: {key}')
            mods = row.get('mods')
            if (not isinstance(mods, list) or len(mods) != row['modifier_count']
                    or any(not isinstance(m, list) or len(m) != 3
                           or not all(map(_word, m)) for m in mods)):
                raise ValueError(f'incomplete modifiers for slot {key}')
            if str(row['owner']) != owner:
                raise ValueError(f'wrong owner group for slot {key}')
            if key in slots:
                raise ValueError(f'duplicate slot {key}')
            slots[key] = row
    if bitmap is not None:
        for key in range(bound):
            if bool(bitmap[key >> 3] & (1 << (key & 7))) != (key in slots):
                raise ValueError(f'occupancy mismatch in slot {key}')
    if not slots:
        raise ValueError('no recorded slots')
    return slots


def compare(before, after):
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise ValueError('expected two snapshot objects')
    for field in ('pid', 'manager'):
        if (not _word(before.get(field)) or not before[field]
                or not _word(after.get(field)) or before[field] != after[field]):
            raise ValueError(f'incompatible {field}')
    left, right = _index(before), _index(after)
    if ('occupied_hex' in before) != ('occupied_hex' in after):
        raise ValueError('incompatible occupancy evidence')
    changed = []
    for key in sorted(left.keys() & right.keys()):
        a, b = left[key], right[key]
        if a == b:
            continue
        if a.keys() != b.keys():
            raise ValueError(f'incompatible fields in slot {key}')
        delta = {name: [a[name], b[name]] for name in a if a[name] != b[name]}
        entry = {'item_id': key, 'owner_before': a['owner'], 'uid_before': a['uid'],
                 'changes': delta}
        if 'flags' in delta:
            old, new = delta['flags']
            entry.update(cleared=hex(old & ~new), gained=hex(new & ~old))
        changed.append(entry)
    return {'pid': before['pid'], 'manager': before['manager'],
            'coverage': 'bitmap' if 'occupied_hex' in before else 'recorded_only',
            'before_count': len(left), 'after_count': len(right),
            'only_before': sorted(left.keys() - right.keys()),
            'only_after': sorted(right.keys() - left.keys()), 'changed': changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    try:
        result = compare(_load(args.before), _load(args.after))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
