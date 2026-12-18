"""Static wear appearance report: all cells of the conditional xbows set.

Offline, local resources only. It reproduces the exact-match observations on
the two saved frames, derives the admissible orders as the intersection of
the per-pose exact orders, and then transfers those orders to every cell of
the 5x12 grid through :mod:`wear_static`.

Status vocabulary of the cell table:
  * EXACT      - every silhouette pixel has one masked visible colour under
                 every admissible order (the top layer may still vary);
  * AMBIGUOUS  - at least one pixel has more than one possible masked colour;
                 the entries name coordinates, layers and colours, and no
                 frame is produced for it;
  * REFUSED    - the cell cannot be assembled (e.g. non-binary alpha).

The transfer of the observed orders to other cells is CONDITIONAL: it
assumes the draw order is unchanged across cells. Equal SEQ rows do not
imply an order, and SEQ is never used for sorting.

Run: python tools/wear_static_report.py
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _entry in (os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'tools'), ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

from wear_static import (WearStaticError, assemble, cut_layer,  # noqa: E402
                         quantize)

ACTION = 'rt_stay'
TAG = 0x1
ORIGIN = (524, 220)      # canvas origin registered by the NCC probe
FRAMES = (('post-load-5s.png', (1, 1)), ('post-load-15s.png', (1, 10)))
SAVE = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish',
                    'rl5-viewer-slot1.sav')
OUT_DIR = os.path.join(ROOT, 'runs', 'wear-static-20261218')
EVIDENCE = os.path.join(ROOT, 'evidence',
                       'wear-static-assembly-20261218.json')

# Control predictions, never algorithm inputs.
EXPECTED = {
    'exact_orders_intersection': 8,
    'unambiguous_cells': 52,
    'ambiguous_cells': [[3, 2], [3, 3], [3, 4], [3, 8], [3, 9], [3, 10],
                        [4, 0], [4, 3]],
    'seq_row1': {'armor': 2, 'elbarms': 2, 'helmet': 3, 'weapon': 4},
}


def resources_available():
    try:
        from automation.host_paths import resolve_host_path
        resolve_host_path('authoritative_zlato2')
    except Exception:
        return False
    return os.path.exists(SAVE)


def load_conditional_set():
    """The explicit input record: resources, geometry, worn set, layers."""
    from csx import decode as decode_csx
    from item_labels import load_item_labels
    from save_reader import load_world
    from wear_appearance_report import (grid_cells, open_paks, read_had,
                                        read_iad, worn_table)
    from wear_frame_order_probe import layer_kind_for_group
    from wear_resource import resource_directories
    from wear_slots import load_wear_slots

    save_bytes = open(SAVE, 'rb').read()
    import hashlib
    world = load_world(save_bytes)[1]
    paks = open_paks()
    wear_pak = paks['wear']
    directories = resource_directories(wear_pak)
    worn = worn_table(world, load_item_labels(), load_wear_slots())
    hand = [row['hand_slot'] for row in worn if row['hand_slot']]
    profile = hand[0] if hand else 'noweapon_thrw'

    descriptors = []
    (bh1, bt1), _ = read_had(wear_pak, profile, TAG)
    base = decode_csx(wear_pak.read('wear\\%s\\animation\\%s.csx'
                                   % (profile, ACTION)))
    bcols, bfw, brows, bfh = grid_cells(base, bh1[1], len(bt1) // bh1[1])
    descriptors.append(('base', base, bcols, brows, bfw, bfh, bh1[2], bh1[3]))
    worn_rows = []
    for row in worn:
        if not row['wear_group']:
            continue
        kind = layer_kind_for_group(directories, row['wear_group'])
        member = 'wear\\%s\\%s\\%s\\animation\\%s.csx' % (
            profile, kind, row['wear_group'].lower(), ACTION)
        if member not in wear_pak.by_name:
            raise WearStaticError('missing resource', kind=kind,
                                  member=member)
        block = read_iad(wear_pak, profile, kind, row['wear_group'], TAG)
        if block is None:
            raise WearStaticError('missing resource', kind=kind,
                                  member='IAD ' + member)
        (h1, t1), _ = block
        sheet = decode_csx(wear_pak.read(member))
        columns, fw, rows, fh = grid_cells(sheet, h1[0], len(t1) // h1[0])
        descriptors.append((kind, sheet, columns, rows, fw, fh, h1[3], h1[4]))
        worn_rows.append({'uid': row['uid'], 'tech': row['tech'],
                          'group': row['wear_group'], 'kind': kind})
    rows = min(d[3] for d in descriptors)
    columns = min(d[2] for d in descriptors)
    return {
        'save': SAVE,
        'save_sha256': hashlib.sha256(save_bytes).hexdigest(),
        'profile': profile,
        'action': ACTION,
        'tag': TAG,
        'paks': paks,
        'descriptors': descriptors,
        'worn': worn_rows,
        'grid': {'rows': rows, 'columns': columns},
        'origin': ORIGIN,
    }


def cell_layers(descriptors, row, column):
    return [cut_layer(sheet, (columns, rows, fw, fh), kind, row, column,
                      x, y)
            for kind, sheet, columns, rows, fw, fh, x, y in descriptors]


def all_orders(kinds):
    return sorted(itertools.permutations(sorted(kinds)))


def brute_exact_orders(placed, origin, screen):
    """Independent enumeration: plain per-pixel loops, no wear_static."""
    height = max(l.y + l.pixels.shape[0] for l in placed)
    width = max(l.x + l.pixels.shape[1] for l in placed)
    pixels = []
    for y in range(height):
        for x in range(width):
            covering = []
            for layer in placed:
                h, w = layer.pixels.shape[:2]
                if layer.x <= x < layer.x + w and layer.y <= y < layer.y + h \
                        and layer.pixels[y - layer.y, x - layer.x, 3] > 0:
                    covering.append((layer.kind, quantize(
                        layer.pixels[y - layer.y, x - layer.x, :3])))
            if covering:
                observed = quantize(tuple(
                    int(v) for v in screen[origin[1] + y, origin[0] + x]))
                pixels.append((observed, covering))
    kinds = sorted(p.kind for p in placed)
    exact = []
    errors = {}
    for order in itertools.permutations(kinds):
        rank = {kind: index for index, kind in enumerate(order)}
        count = 0
        for observed, covering in pixels:
            top = max(covering, key=lambda kc: rank[kc[0]])
            if top[1] != observed:
                count += 1
        errors[order] = count
        if count == 0:
            exact.append(order)
    return sorted(exact), errors, len(pixels)


def read_seq(paks, profile, kind):
    from wear_formats import parse_seq
    member = 'wear\\%s\\seq\\%s_%s.seq' % (profile, ACTION, kind)
    if member not in paks['wear'].by_name:
        return {'member': member, 'present': False}
    seq = parse_seq(paks['wear'].read(member))
    return {'member': member, 'present': True, 'columns': seq.columns,
            'row1': list(seq.matrix[1])}


def cell_geometry(layers):
    return {layer.kind: [layer.x, layer.y,
                         int(layer.pixels.shape[1]),
                         int(layer.pixels.shape[0])] for layer in layers}


def covering_kinds(layers, x, y):
    found = []
    for layer in layers:
        h, w = layer.pixels.shape[:2]
        if layer.x <= x < layer.x + w and layer.y <= y < layer.y + h \
                and layer.pixels[y - layer.y, x - layer.x, 3] > 0:
            found.append(layer.kind)
    return sorted(found)


def pose_pattern_matches(assemblies, pose, exclude):
    """Cells whose masked colours agree with ``pose`` on its pixels.

    ``exclude`` drops the disputed pixel: the pose must be identifiable
    without it.
    """
    reference = assemblies[pose]
    points = [point for point in reference.colours if point not in exclude]
    matches = []
    for cell, assembly in assemblies.items():
        same = 0
        for point in points:
            if assembly.colours.get(point) == reference.colours[point]:
                same += 1
        if same == len(points):
            matches.append(list(cell))
    return sorted(matches)


def build(out_dir=OUT_DIR, evidence_path=EVIDENCE):
    from PIL import Image
    data = load_conditional_set()
    descriptors = data['descriptors']
    rows, columns = data['grid']['rows'], data['grid']['columns']
    variants = [(r, c) for r in range(rows) for c in range(columns)]
    kinds = sorted(d[0] for d in descriptors)
    orders120 = all_orders(kinds)

    # 1. Observations: exact orders per saved frame, independent enumeration.
    observations = []
    exact_sets = {}
    for name, pose in FRAMES:
        path = os.path.join(ROOT, 'runs', 'movement-slot1-timing',
                            'screenshots', name)
        screen = np.asarray(Image.open(path).convert('RGB')).astype(int)
        placed = cell_layers(descriptors, *pose)
        exact, errors, pixels = brute_exact_orders(placed, data['origin'],
                                                  screen)
        exact_sets[pose] = set(exact)
        observations.append({
            'frame': os.path.relpath(path, ROOT),
            'pose': list(pose),
            'origin': list(data['origin']),
            'silhouette_pixels': pixels,
            'permutations': len(errors),
            'exact_count': len(exact),
            'min_nonzero_errors': min(e for e in errors.values() if e > 0),
            'exact_orders': [list(o) for o in exact],
        })
    common = sorted(set.intersection(*exact_sets.values()))
    orders = [tuple(o) for o in common]

    # 2. Every cell under all 120 orders and under the transferred orders.
    cells = []
    assemblies = {}
    for pose in variants:
        layers = cell_layers(descriptors, *pose)
        entry = {'cell': list(pose), 'geometry': cell_geometry(layers)}
        try:
            full = assemble(layers, orders120)
            transferred = assemble(layers, orders)
        except WearStaticError as exc:
            entry['status_all_120'] = 'REFUSED'
            entry['status_transferred'] = 'REFUSED'
            entry['refusal'] = str(exc)
            cells.append(entry)
            continue
        assemblies[pose] = transferred
        entry['status_all_120'] = full.status
        entry['status_transferred'] = transferred.status
        entry['ambiguous_transferred'] = [
            {'canvas': a['canvas'],
             'options': [[o['layer'], o['masked']] for o in a['options']]}
            for a in transferred.ambiguous]
        entry['collapsed_transferred'] = [
            {'canvas': c['canvas'], 'masked': c['masked'],
             'layers': [l[0] for l in c['layers']]}
            for c in transferred.collapsed]
        entry['coverings_at_ambiguous'] = [
            covering_kinds(layers, *a['canvas'])
            for a in transferred.ambiguous]
        cells.append(entry)

    unambiguous = [c['cell'] for c in cells
                   if c['status_transferred'] == 'EXACT']
    ambiguous = [c['cell'] for c in cells
                 if c['status_transferred'] == 'AMBIGUOUS']
    row1 = [c['cell'] for c in cells if c['cell'][0] == 1]

    # 3. One additional helmet/weapon relation.
    relation = {}
    for cell in ambiguous:
        pose = tuple(cell)
        layers = cell_layers(descriptors, *pose)
        disputed_canvas = tuple(assemblies[pose].ambiguous[0]['canvas'])
        outcome = {}
        for above, below in (('helmet', 'weapon'), ('weapon', 'helmet')):
            key = '%s_above_%s' % (above, below)
            filtered = [o for o in orders
                        if o.index(above) > o.index(below)]
            if not filtered:
                outcome[key] = {'orders_left': 0, 'status': 'NO_ORDER'}
                continue
            try:
                result = assemble(layers, filtered)
            except WearStaticError as exc:
                outcome[key] = {'orders_left': len(filtered),
                                'status': 'REFUSED', 'reason': str(exc)}
                continue
            outcome[key] = {'orders_left': len(filtered),
                            'status': result.status}
            if result.status == 'EXACT':
                outcome[key]['colour_at_disputed'] = list(
                    result.colours[disputed_canvas])
        relation['%d,%d' % pose] = outcome
    resolved_by = {
        key: sorted(cell for cell, outcome in relation.items()
                    if outcome[key]['status'] == 'EXACT')
        for key in ('helmet_above_weapon', 'weapon_above_helmet')}
    each_relation_resolves_all = {
        key: bool(ambiguous) and len(resolved_by[key]) == len(ambiguous)
        for key in resolved_by}
    relations_disagree = all(
        outcome['helmet_above_weapon'].get('colour_at_disputed')
        != outcome['weapon_above_helmet'].get('colour_at_disputed')
        for outcome in relation.values())

    # 4. SEQ of every worn layer for this profile/action (no sorting).
    seq = {kind: read_seq(data['paks'], data['profile'], kind)
           for kind in kinds}

    # 5. Future control: largest disputed pixel and pose identification.
    disputed = []
    for cell in ambiguous:
        pose = tuple(cell)
        assembly = assemblies[pose]
        for entry in assembly.ambiguous:
            options = {o['layer']: o['masked'] for o in entry['options']}
            if len(options) < 2:
                continue
            a, b = list(options)
            distance = sum((pa - pb) ** 2
                           for pa, pb in zip(options[a], options[b]))
            disputed.append({
                'cell': list(pose), 'canvas': entry['canvas'],
                'screen': [data['origin'][0] + entry['canvas'][0],
                           data['origin'][1] + entry['canvas'][1]],
                'predictions': {a + '_above_' + b: options[a],
                                b + '_above_' + a: options[b]},
                'rgb565_distance': distance})
    disputed.sort(key=lambda d: (-d['rgb565_distance'], d['cell'],
                                 d['canvas']))
    control = None
    if disputed:
        best = disputed[0]
        pose = tuple(best['cell'])
        exclude = {tuple(best['canvas'])}
        control = dict(best)
        control['pose_matches_without_pixel'] = pose_pattern_matches(
            assemblies, pose, exclude)
        control['pose_matches_with_pixel'] = pose_pattern_matches(
            assemblies, pose, set())
    row1_pose_matches = {
        '%d,%d' % pose: pose_pattern_matches(assemblies, pose, set())
        for pose in ((1, 1), (1, 10))}

    # 6. Diagnostic frames of the two observed poses (transparent background).
    os.makedirs(out_dir, exist_ok=True)
    frames = []
    for name, pose in FRAMES:
        assembly = assemblies[pose]
        frame = assembly.frame()
        target = os.path.join(out_dir, 'cell-r%d-c%d.png' % pose)
        Image.fromarray(frame, 'RGBA').save(target)
        frames.append({'cell': list(pose),
                       'file': os.path.relpath(target, ROOT),
                       'silhouette': int((frame[..., 3] > 0).sum()),
                       'status': assembly.status,
                       'note': 'masked 565 colour; low bits not established'})
    with open(os.path.join(out_dir, 'cells.json'), 'w',
              encoding='utf-8') as handle:
        json.dump({'profile': data['profile'], 'action': ACTION,
                   'orders': [list(o) for o in orders], 'cells': cells},
                  handle, ensure_ascii=False, indent=1)

    report = {
        'title': 'Static wear appearance assembly for the conditional '
                 'xbows_guns / rt_stay set',
        'date': '2026-12-18',
        'tool': 'tools/wear_static_report.py',
        'module': 'replay/wear_static.py',
        'inputs': {
            'save': os.path.relpath(data['save'], ROOT),
            'save_sha256': data['save_sha256'],
            'save_identity': 'CONDITIONAL: the fixture save is not proven to '
                             'be the save a recorded run loaded',
            'profile': data['profile'],
            'profile_status': 'CANDIDATE from the first hand slot; the '
                              'active profile is not decoded',
            'action': ACTION,
            'tag': TAG,
            'origin': list(data['origin']),
            'origin_source': 'NCC registration of tools/wear_frame_order_'
                             'probe.py; fixed input here, not re-searched',
            'worn': data['worn'],
            'grid': data['grid'],
            'geometry': {d[0]: [d[6], d[7], d[4], d[5]]
                         for d in descriptors},
            'geometry_note': 'descriptor origin and frame size per layer; '
                             'the common HAD/IAD origin is applied as given '
                             'and no bounding-box bottom is a support point',
            'admissible_orders': [list(o) for o in orders],
        },
        'colour_model': 'masked RGB565 rgb & (248,252,248); the low bits are '
                        'not established',
        'observed': {
            'frames': observations,
            'exact_orders_identical_across_poses':
                all(exact_sets[p] == set(common) for p in exact_sets),
            'exact_orders_intersection': [list(o) for o in common],
            'expected_intersection': EXPECTED['exact_orders_intersection'],
        },
        'conditional_transfer': {
            'assumption': 'the draw order is unchanged across cells; this is '
                          'an experiment, not an observation, even where the '
                          'SEQ rows are equal',
            'cells': len(cells),
            'unambiguous_cells': len(unambiguous),
            'expected_unambiguous': EXPECTED['unambiguous_cells'],
            'ambiguous_cells': ambiguous,
            'expected_ambiguous_cells': EXPECTED['ambiguous_cells'],
            'row1_all_unambiguous': len(row1) == 12 and all(
                c['status_transferred'] == 'EXACT' for c in cells
                if c['cell'][0] == 1),
            'one_pixel_each': all(
                len(c['ambiguous_transferred']) == 1 for c in cells
                if c['status_transferred'] == 'AMBIGUOUS'),
            'ambiguous_coverings': {
                '%d,%d' % tuple(c['cell']): c['coverings_at_ambiguous']
                for c in cells if c['status_transferred'] == 'AMBIGUOUS'},
            'seq': seq,
            'seq_row1_constant': {kind: (len(set(entry['row1'])) == 1
                                         if entry['present'] else None)
                                  for kind, entry in seq.items()},
            'seq_row1_value': {kind: (entry['row1'][0]
                                      if entry['present'] else None)
                               for kind, entry in seq.items()},
            'expected_seq_row1': EXPECTED['seq_row1'],
            'seq_used_for_sorting': False,
            'relation_experiment': {
                'per_cell': relation,
                'cells_resolved_by': resolved_by,
                'each_relation_alone_resolves_all':
                    each_relation_resolves_all,
                'relations_disagree_on_colour': relations_disagree,
                'choice_determined_by_the_data': False,
            },
            'future_control': control,
            'row1_pose_pattern_matches': row1_pose_matches,
        },
        'ambiguous': {
            'meaning': 'under the transferred orders these cells have one '
                       'pixel whose masked colour depends on the helmet/'
                       'weapon order; the order is not guessed',
            'cells': ambiguous,
        },
        'not_established': [
            'the original rendering mechanism (which layer draws last)',
            'a general rule for layers with equal SEQ rows',
            'the active profile and the identity of the save a run loaded',
            'anything about empty background, shadows, the native support '
            'point or the whole character sheet from these two poses',
        ],
        'viewer_training_requirements': [
            'an explicit opt-in flag in the Viewer configuration: training '
            'display stays off by default and no Viewer rendering changes '
            'in this goal',
            'wiring replay/wear_static.py into the Viewer compose path for '
            'one static cell, while CONTROLLED_ACTOR_BINDING stays as it is',
            'a chosen pose whose transferred status is EXACT (e.g. a row-1 '
            'cell); AMBIGUOUS cells must show the structured ambiguity, '
            'never an arbitrary composition',
            'an explicit statement in the training surface that only the '
            'masked 565 colour is established and the profile/save identity '
            'is conditional',
            'alpha-aware drawing of the RGBA assembly (transparent '
            'background) rather than an opaque rectangle',
        ],
    }
    with open(evidence_path, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    summary = {
        'evidence': os.path.relpath(evidence_path, ROOT),
        'orders': len(orders),
        'unambiguous_cells': len(unambiguous),
        'ambiguous_cells': ambiguous,
        'row1_all_unambiguous': report['conditional_transfer'][
            'row1_all_unambiguous'],
        'each_relation_resolves_all': each_relation_resolves_all,
        'relations_disagree': relations_disagree,
        'seq_row1': report['conditional_transfer']['seq_row1_value'],
        'frames': frames,
    }
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out-dir', default=OUT_DIR)
    parser.add_argument('--evidence', default=EVIDENCE)
    args = parser.parse_args(argv)
    print(json.dumps(build(args.out_dir, args.evidence), indent=2,
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
