"""Compare recorded registry slots from two read_containers.py dumps of one session.

Only recorded rows are compared. A missing slot may be a failed capture read.
PID and manager equality are necessary, not proof against process or slot reuse.
"""
import argparse
import json
from pathlib import Path


def _index(snapshot):
    slots = {}
    for owner, rows in snapshot['owners'].items():
        for row in rows:
            key = row['item_id']
            if str(row['owner']) != owner:
                raise ValueError(f'wrong owner group for slot {key}')
            if key in slots:
                raise ValueError(f'duplicate slot {key}')
            slots[key] = row
    if not slots:
        raise ValueError('no recorded slots')
    return slots


def compare(before, after):
    for field in ('pid', 'manager'):
        if not before[field] or before[field] != after[field]:
            raise ValueError(f'incompatible {field}')
    left, right = _index(before), _index(after)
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
            'before_count': len(left), 'after_count': len(right),
            'only_before': sorted(left.keys() - right.keys()),
            'only_after': sorted(right.keys() - left.keys()), 'changed': changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.before.read_bytes()),
                         json.loads(args.after.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
