"""Offline SEQ structure check over wear.pak (Iteration2685, queue card N01).

Reproduces the data-level part of
evidence/wear-had-trailer-seq-20261218.json:

  * column-pair and row-pair contingencies of SEQ values against the IAD
    cell rects (mixed-row files and one row-constant control),
  * the cross-kind value test (strict rank-permutation rule),
  * layer existence for the varying example,
  * a text scan of every sdb member for the unreproducible numbers.

No game is launched; only packaged archives are read. Writes
runs/wear-seq-structure-20261218/result.json.
"""
import collections
import json
import os
import struct
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _entry in (os.path.join(_ROOT, 'tools'), _ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

import wear_appearance_report as W                       # noqa: E402
from wear_formats import iad_blocks, parse_iad, parse_seq, signed_rect  # noqa: E402

BACK = W.BACK
CONTROL = 'rt_stay_helmet.seq'
CONTROL_PROFILE = 'noweapon_thrw'
UNREPRODUCED = ('615', '641', '80x121')


def seq_files(wear):
    """(name, parsed) for every SEQ member."""
    out = []
    for name in wear.by_name:
        parts = name.split(BACK)
        if name.endswith('.seq') and len(parts) == 4:
            out.append((name, parse_seq(wear.read(name))))
    return out


def matching_iad_rows(wear, name, seq):
    """Yield (record tag, columns, rects) for every IAD record of the SEQ's
    (profile, kind, anim) whose row count equals the SEQ's."""
    parts = name.split(BACK)
    profile = parts[1]
    anim, kind = parts[3][:-4].rsplit('_', 1)
    prefix = 'wear%s%s%s%s%s' % (BACK, profile, BACK, kind, BACK)
    for iad_name in wear.by_name:
        if not (iad_name.startswith(prefix) and iad_name.endswith('.iad')):
            continue
        for record in parse_iad(wear.read(iad_name)):
            if W.TAG_ANIM.get(record.tag) != anim:
                continue
            (h1, t1), _ = iad_blocks(record)
            cols = h1[0]
            if cols == 0 or len(t1) % cols:
                continue
            rows = len(t1) // cols
            if rows != seq.rows:
                continue
            yield record.tag, cols, [signed_rect(e) for e in t1]


def pair_tests(wear, name, seq):
    """Column-pair and row-pair contingencies against the IAD rects."""
    col = collections.Counter()
    row = collections.Counter()
    for _tag, cols, rects in matching_iad_rows(wear, name, seq):
        for r in range(seq.rows):
            for c1 in range(seq.columns):
                for c2 in range(c1 + 1, seq.columns):
                    col[(seq.matrix[r][c1] == seq.matrix[r][c2],
                         rects[r * cols + c1] == rects[r * cols + c2])] += 1
            for r2 in range(r + 1, seq.rows):
                row[(seq.matrix[r] == seq.matrix[r2],
                     rects[r * cols:(r + 1) * cols]
                     == rects[r2 * cols:(r2 + 1) * cols])] += 1
    return {'column_pairs(seq_equal,rect_equal)': {'%s,%s' % k: v for k, v in col.items()},
            'row_pairs(seq_row_equal,rect_row_identical)': {'%s,%s' % k: v for k, v in row.items()}}


def cross_kind(wear):
    """Per-cell value collisions across the layer kinds."""
    table = collections.defaultdict(dict)
    for name, seq in seq_files(wear):
        parts = name.split(BACK)
        anim, kind = parts[3][:-4].rsplit('_', 1)
        table[(parts[1], anim)][kind] = seq.matrix
    stats = collections.Counter()
    for _key, kinds in table.items():
        keys = sorted(kinds)
        if len(keys) < 2:
            continue
        rows = min(len(kinds[k]) for k in keys)
        cols = min(len(kinds[k][0]) for k in keys)
        for r in range(rows):
            for c in range(cols):
                vals = [kinds[k][r][c] for k in keys]
                stats[(len(keys), len(vals) - len(set(vals)))] += 1
    return {'kinds%d_duplicates%d' % k: v for k, v in stats.items()}


def layer_existence(wear):
    prefix = 'wear%snoweapon_thrw%shelmet%s' % (BACK, BACK, BACK)
    sheets = [n for n in wear.by_name
              if n.startswith(prefix) and n.endswith('rt_stay.csx')]
    return {'noweapon_thrw_helmet_rt_stay_csx': len(sheets)}


def sdb_scan(paks):
    hits = {}
    for name in paks['sdb'].by_name:
        raw = paks['sdb'].read(name)
        found = [n for n in UNREPRODUCED if n.encode() in raw]
        if found:
            hits[name] = found
    return hits


def main():
    paks = W.open_paks()
    wear = paks['wear']
    result = {'mixed_row_files': [], 'control': None, 'cross_kind': None,
              'layer_existence': None, 'sdb_text_hits': None}
    for name, seq in seq_files(wear):
        if not any(len(set(row)) > 1 for row in seq.matrix):
            continue
        result['mixed_row_files'].append({
            'file': name.split(BACK)[-1],
            'profile': name.split(BACK)[1],
            'columns': seq.columns, 'rows': seq.rows,
            'tests': pair_tests(wear, name, seq)})
    for name, seq in seq_files(wear):
        if name.split(BACK)[-1] == CONTROL \
                and name.split(BACK)[1] == CONTROL_PROFILE:
            result['control'] = {'file': CONTROL, 'profile': CONTROL_PROFILE,
                                 'columns': seq.columns, 'rows': seq.rows,
                                 'matrix': [list(r) for r in seq.matrix],
                                 'tests': pair_tests(wear, name, seq)}
    result['cross_kind'] = cross_kind(wear)
    result['layer_existence'] = layer_existence(wear)
    result['sdb_text_hits'] = sdb_scan(paks)
    out_dir = os.path.join(_ROOT, 'runs', 'wear-seq-structure-20261218')
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'result.json'), 'w', encoding='utf-8') as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in result.items() if k != 'mixed_row_files'},
                     indent=1, sort_keys=True))
    print('mixed-row files:', len(result['mixed_row_files']))


if __name__ == '__main__':
    main()
