"""Exact-match check of the hero wear order on saved original frames.

Offline only. This is a SEPARATE verification path from the NCC search of
``tools/wear_frame_order_probe.py``: the NCC only proposes a canvas origin;
here the origin is fixed first, and then every cell is scored by exact RGB
equality on pixels where the prediction cannot depend on the draw order.

Rules kept apart on purpose:
  * a pixel is used only if, in EVERY tested variant, exactly one layer has
    non-zero alpha there and that alpha is 255 (order-independent);
  * predictions are quantized with the measured 565 model
    ``rgb & (248, 252, 248)`` - the observation is never adjusted;
  * a cell wins only if it is the UNIQUE variant with zero errors; a tie is
    refused, never resolved by taking the first entry;
  * the save identity, the worn set and the active profile stay conditional:
    the tool uses the fixture save's worn records, it does not prove that a
    run loaded them.

Run: python tools/wear_exact_match.py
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

from wear_frame_order_probe import (NCC_MARGIN_MIN, ProbeRefusal,  # noqa: E402
                                    admissible_candidates, classify_registration,
                                    coverage_layers, masked_ncc, ncc_sweep,
                                    top_peaks)

QUANT = np.array([248, 252, 248])
ACTION = 'rt_stay'
TAG = 0x1


def q565(colour):
    return tuple(int(v) for v in (np.asarray(colour).astype(int) & QUANT))


def placed_cells(descriptors, row, column):
    """[(label, RGBA, px, py)] for one cell, refusing a missing layer."""
    from wear_appearance_report import cut_cell
    placed = []
    for kind, csx, columns, rows, fw, fh, px, py in descriptors:
        if row >= rows or column >= columns:
            raise ProbeRefusal('cell %d,%d missing in layer %s'
                               % (row, column, kind))
        placed.append((kind, np.asarray(cut_cell(csx, columns, rows, fw, fh,
                                                row, column)), px, py))
    return placed


def single_coverage(placed):
    """(mask, cover, alpha, rgb): mask = exactly one layer, fully opaque."""
    canvas = (max(p[3] + p[1].shape[0] for p in placed),
              max(p[2] + p[1].shape[1] for p in placed))
    cover, alpha, rgb = coverage_layers(placed, canvas)
    maximum = np.zeros(canvas, dtype=np.int16)
    for a, px, py in alpha.values():
        region = maximum[py:py + a.shape[0], px:px + a.shape[1]]
        np.maximum(region, a, out=region)
    return (cover == 1) & (maximum == 255), cover, alpha, rgb


def common_mask(variants):
    """Pixels single-covered and opaque in EVERY variant."""
    common = None
    for placed in variants:
        mask, _cover, _alpha, _rgb = single_coverage(placed)
        common = mask if common is None else (common & mask)
    return common


def predicted(alpha, rgb, x, y):
    for kind, (a, px, py) in alpha.items():
        if px <= x < px + a.shape[1] and py <= y < py + a.shape[0] \
                and a[y - py, x - px] > 0:
            return q565(rgb[kind][y - py, x - px])
    return None


def exact_errors(alpha, rgb, points, origin, screen):
    errors = 0
    for (x, y) in points:
        colour = predicted(alpha, rgb, x, y)
        if colour != tuple(int(v) for v in
                           screen[origin[1] + y, origin[0] + x]):
            errors += 1
    return errors


def measure_origin(frame_gray, descriptors):
    """NCC over every cell; the canvas origin of the best position."""
    def source(row, column):
        return placed_cells(descriptors, row, column)
    rows = min(d[3] for d in descriptors)
    columns = min(d[2] for d in descriptors)
    results = ncc_sweep(frame_gray, source, rows, columns)
    if not results:
        raise ProbeRefusal('no valid correlation position')
    best = results[0]
    runner = (best['peaks'][1]['score'] if len(best['peaks']) > 1 else 0.0)
    if classify_registration(best['score'], runner) != 'REGISTERED':
        raise ProbeRefusal('position not registered: best %.6f runner %.6f'
                           % (best['score'], runner))
    return {
        'canvas_origin': best['canvas_origin_frame'],
        'template_top_left_frame': best['template_top_left_frame'],
        'score': best['score'],
        'same_cell_runner_up': runner,
        'cell': [best['row'], best['column']],
        'admissible_cells': [[r['row'], r['column'], round(r['score'], 6)]
                             for r in admissible_candidates(results)],
        'runner_up_cell': [results[1]['row'], results[1]['column'],
                           round(results[1]['score'], 6)]
                          if len(results) > 1 else None,
    }


def scan_verdict(zero_error_cells):
    """Never resolve a tie by taking the first entry."""
    if len(zero_error_cells) == 1:
        return 'UNIQUE_ZERO_CELL'
    if zero_error_cells:
        return 'REFUSED_TIE'
    return 'REFUSED_NO_ZERO'


def cell_scan(descriptors, variants, mask, origin, screen):
    """Per variant: error count over the shared mask and predicted colours."""
    ys, xs = np.nonzero(mask)
    points = list(zip(xs.tolist(), ys.tolist()))
    rows = []
    predictions = {}
    for row, column in variants:
        placed = placed_cells(descriptors, row, column)
        _mask, _cover, alpha, rgb = single_coverage(placed)
        errors = exact_errors(alpha, rgb, points, origin, screen)
        predictions[(row, column)] = [
            predicted(alpha, rgb, x, y) for (x, y) in points]
        rows.append({'row': row, 'column': column, 'errors': errors})
    rows.sort(key=lambda r: (r['errors'], r['row'], r['column']))
    winners = [r for r in rows if r['errors'] == 0]
    return {'points': len(points), 'rows': rows,
            'zero_error_cells': [[r['row'], r['column']] for r in winners],
            'min_competitor': rows[1]['errors'] if len(rows) > 1 else None,
            'verdict': scan_verdict(winners),
            '_predictions': predictions}


def pair_control(descriptors, pose, origin, screen):
    """The armor/elbarms pair: SEQ, cover==2 votes, stronger unique-layer test."""
    row, column = pose
    placed = placed_cells(descriptors, row, column)
    _mask, cover, alpha, rgb = single_coverage(placed)
    for needed in ('armor', 'elbarms'):
        if needed not in alpha:
            raise ProbeRefusal('pair layer %r absent from the worn set'
                               % needed)
    a_alpha, a_px, a_py = alpha['armor']
    e_alpha, e_px, e_py = alpha['elbarms']
    cover2 = []
    strong = []
    equal = []
    third = []
    contradiction = []
    semi = 0
    for a in alpha.values():
        semi += int(((a[0] > 0) & (a[0] < 255)).sum())
    for yy in range(a_alpha.shape[0]):
        for xx in range(a_alpha.shape[1]):
            cy, cx = a_py + yy, a_px + xx
            if a_alpha[yy, xx] != 255:
                continue
            ey, ex = cy - e_py, cx - e_px
            if not (0 <= ey < e_alpha.shape[0] and 0 <= ex < e_alpha.shape[1]):
                continue
            if e_alpha[ey, ex] != 255:
                continue
            above_a = q565(rgb['armor'][yy, xx])
            above_b = q565(rgb['elbarms'][ey, ex])
            observed = tuple(int(v) for v in screen[origin[1] + cy,
                                                    origin[0] + cx])
            if cover[cy, cx] == 2:
                cover2.append({'canvas': [cx, cy], 'above_a': list(above_a),
                               'above_b': list(above_b),
                               'observed': list(observed),
                               'vote': ('A' if observed == above_a else
                                        'B' if observed == above_b else
                                        'neither')})
            if above_a == above_b:
                equal.append([cx, cy])
                continue
            layers = []
            for kind, (a, px, py) in alpha.items():
                if px <= cx < px + a.shape[1] and py <= cy < py + a.shape[0] \
                        and a[cy - py, cx - px] > 0:
                    layers.append({'layer': kind,
                                   'colour': list(q565(
                                       rgb[kind][cy - py, cx - px])),
                                   'alpha': int(a[cy - py, cx - px])})
            winners = [layer['layer'] for layer in layers
                       if layer['colour'] == list(observed)]
            entry = {'canvas': [cx, cy], 'screen': [origin[0] + cx,
                                                    origin[1] + cy],
                     'above_a': list(above_a), 'above_b': list(above_b),
                     'observed': list(observed), 'layers': layers,
                     'winners': winners}
            strong.append(entry)
            if not winners:
                contradiction.append(entry)
            elif len(winners) > 1 or winners[0] != 'elbarms':
                third.append(entry)
    return {
        'pose': [row, column],
        'non_binary_alpha_pixels': semi,
        'cover2': {'points': len(cover2),
                   'a_votes': sum(1 for p in cover2 if p['vote'] == 'A'),
                   'b_votes': sum(1 for p in cover2 if p['vote'] == 'B'),
                   'detail': cover2},
        'strong': {'points': len(strong),
                   'unique_elbarms': sum(1 for p in strong
                                         if p['winners'] == ['elbarms']),
                   'equal_after_565': equal,
                   'other_winner': third,
                   'contradictions': contradiction,
                   'detail': strong},
    }


def permutation_control(descriptors, pose, origin, screen):
    """All 120 draw orders of the five layers against the common silhouette."""
    row, column = pose
    placed = placed_cells(descriptors, row, column)
    kinds = [p[0] for p in placed]
    alpha = {}
    rgb = {}
    positions = {}
    canvas = [0, 0]
    for kind, rgba, px, py in placed:
        alpha[kind] = rgba[..., 3]
        rgb[kind] = rgba[..., :3]
        positions[kind] = (px, py)
        canvas[0] = max(canvas[0], py + rgba.shape[0])
        canvas[1] = max(canvas[1], px + rgba.shape[1])
    silhouette = np.zeros(canvas, dtype=bool)
    for kind in kinds:
        a = alpha[kind]
        px, py = positions[kind]
        silhouette[py:py + a.shape[0], px:px + a.shape[1]] |= (a > 0)
    ys, xs = np.nonzero(silhouette)
    pixels = []
    for (x, y) in zip(xs.tolist(), ys.tolist()):
        covering = []
        for kind in kinds:
            a = alpha[kind]
            px, py = positions[kind]
            if px <= x < px + a.shape[1] and py <= y < py + a.shape[0] \
                    and a[y - py, x - px] > 0:
                covering.append((kind, q565(rgb[kind][y - py, x - px])))
        pixels.append((tuple(int(v) for v in screen[origin[1] + y,
                                                     origin[0] + x]),
                       covering))
    orders = list(itertools.permutations(kinds))
    errors = {}
    for order in orders:
        rank = {kind: index for index, kind in enumerate(order)}
        count = 0
        for observed, covering in pixels:
            top = max(covering, key=lambda kc: rank[kc[0]])
            if top[1] != observed:
                count += 1
        errors[order] = count
    exact = {order for order in orders if errors[order] == 0}
    mandatory = []
    for a, b in itertools.combinations(sorted(kinds), 2):
        if exact and all(order.index(a) > order.index(b) for order in exact):
            mandatory.append([a, 'above', b])
        if exact and all(order.index(b) > order.index(a) for order in exact):
            mandatory.append([b, 'above', a])
    forced = min((errors[o] for o in orders
                  if o.index('armor') > o.index('elbarms')), default=None)
    reverse = min((errors[o] for o in orders
                   if o.index('elbarms') > o.index('armor')), default=None)
    return {
        'pose': [row, column],
        'layers': kinds,
        'silhouette_pixels': len(pixels),
        'permutations': len(orders),
        'exact_orders': [list(o) for o in sorted(exact)],
        'exact_count': len(exact),
        'mandatory_relations_bottom_to_top': mandatory,
        'min_errors_armor_forced_above_elbarms': forced,
        'min_errors_elbarms_above_armor': reverse,
        'order_convention': 'each tuple is bottom-to-top; errors count pixels'
                            ' whose observed colour differs from the top'
                            ' opaque layer',
    }


def read_seq(paks, profile, kind):
    from wear_formats import parse_seq
    member = 'wear\\%s\\seq\\%s_%s.seq' % (profile, ACTION, kind)
    seq = parse_seq(paks['wear'].read(member))
    return {'member': member, 'columns': seq.columns,
            'row1': list(seq.matrix[1])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--frame', action='append', default=None)
    parser.add_argument('--save', default=os.path.join(
        ROOT, 'tests', 'fixtures', 'skirmish', 'rl5-viewer-slot1.sav'))
    parser.add_argument('--profile', default=None,
                        help='default: the first hand slot of the worn set '
                             '(a CANDIDATE, not a proven active profile)')
    parser.add_argument('--out', default=os.path.join(
        ROOT, 'evidence', 'wear-exact-match-20261218.json'))
    args = parser.parse_args(argv)

    from PIL import Image
    from csx import decode as decode_csx
    from item_labels import load_item_labels
    from save_reader import load_world
    from wear_appearance_report import (grid_cells, open_paks, read_had,
                                        read_iad, worn_table)
    from wear_resource import resource_directories
    from wear_slots import load_wear_slots

    frames = args.frame or [
        os.path.join(ROOT, 'runs', 'movement-slot1-timing', 'screenshots', n)
        for n in ('post-load-5s.png', 'post-load-15s.png', 'post-load-30s.png',
                  'slot1-ground-pre.png', 'slot1-ground-post1.png',
                  'slot1-ground-post2.png')]
    for path in frames:
        if not os.path.exists(path):
            raise ProbeRefusal('frame missing: %s' % path)

    save_bytes = open(args.save, 'rb').read()
    import hashlib
    save_sha = hashlib.sha256(save_bytes).hexdigest()
    world = load_world(save_bytes)[1]
    paks = open_paks()
    wear_pak = paks['wear']
    directories = resource_directories(wear_pak)
    worn = worn_table(world, load_item_labels(), load_wear_slots())
    hand = [r['hand_slot'] for r in worn if r['hand_slot']]
    profile = args.profile or (hand[0] if hand else 'noweapon_thrw')

    descriptors = []
    (bh1, bt1), _ = read_had(wear_pak, profile, TAG)
    base = decode_csx(wear_pak.read('wear\\%s\\animation\\%s.csx'
                                   % (profile, ACTION)))
    bcols, bfw, brows, bfh = grid_cells(base, bh1[1], len(bt1) // bh1[1])
    descriptors.append(('base', base, bcols, brows, bfw, bfh, bh1[2], bh1[3]))
    from wear_frame_order_probe import layer_kind_for_group
    for row in worn:
        if not row['wear_group']:
            continue
        kind = layer_kind_for_group(directories, row['wear_group'])
        member = 'wear\\%s\\%s\\%s\\animation\\%s.csx' % (
            profile, kind, row['wear_group'].lower(), ACTION)
        if member not in wear_pak.by_name:
            raise ProbeRefusal('layer %s/%s has no %s sheet'
                               % (kind, row['wear_group'], ACTION))
        block = read_iad(wear_pak, profile, kind, row['wear_group'], TAG)
        if block is None:
            raise ProbeRefusal('layer %s/%s has no %s IAD record'
                               % (kind, row['wear_group'], ACTION))
        (h1, t1), _ = block
        sheet = decode_csx(wear_pak.read(member))
        columns, fw, rows, fh = grid_cells(sheet, h1[0], len(t1) // h1[0])
        descriptors.append((kind, sheet, columns, rows, fw, fh, h1[3], h1[4]))

    rows = min(d[3] for d in descriptors)
    columns = min(d[2] for d in descriptors)
    variants = [(r, c) for r in range(rows) for c in range(columns)]
    everything = [placed_cells(descriptors, r, c) for r, c in variants]
    mask_all = common_mask(everything)

    reports = []
    for path in frames:
        image = Image.open(path)
        screen = np.asarray(image.convert('RGB')).astype(int)
        gray = np.asarray(image.convert('L')).astype(float)
        entry = {'frame': os.path.relpath(path, ROOT),
                 'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
                 'size': list(image.size)}
        try:
            registration = measure_origin(gray, descriptors)
        except ProbeRefusal as exc:
            entry['refused'] = str(exc)
            reports.append(entry)
            continue
        origin = registration['canvas_origin']
        scan = cell_scan(descriptors, variants, mask_all, origin, screen)
        predictions = scan.pop('_predictions')
        entry['registration'] = registration
        entry['exact_match_60_variants'] = scan
        if len(scan['zero_error_cells']) == 1:
            pose = tuple(scan['zero_error_cells'][0])
            _m, _c, alpha, rgb = single_coverage(
                placed_cells(descriptors, *pose))
            ys, xs = np.nonzero(mask_all)
            points = list(zip(xs.tolist(), ys.tolist()))
            entry['shifts'] = {
                '%+d,%+d' % (dx, dy): exact_errors(
                    alpha, rgb, points,
                    (origin[0] + dx, origin[1] + dy), screen)
                for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                if (dx, dy) != (0, 0)}
        else:
            entry['shifts'] = None
            entry['refused_order'] = 'no unique zero-error cell'
        if len(scan['zero_error_cells']) == 1:
            pose = tuple(scan['zero_error_cells'][0])
            entry['pair_control'] = pair_control(descriptors, pose, origin,
                                                screen)
            entry['pair_control']['seq'] = {
                kind: read_seq(paks, profile, kind)
                for kind in ('armor', 'elbarms')}
            entry['permutation_control'] = permutation_control(
                descriptors, pose, origin, screen)
            row_mask = common_mask([
                placed_cells(descriptors, pose[0], c) for c in range(columns)])
            row_scan = cell_scan(descriptors,
                                 [(pose[0], c) for c in range(columns)],
                                 row_mask, origin, screen)
            row_predictions = row_scan.pop('_predictions')
            ys, xs = np.nonzero(row_mask)
            varying = sum(1 for i in range(len(xs)) if len({
                row_predictions[(pose[0], c)][i] for c in range(columns)}) > 1)
            previous = set(zip(np.nonzero(mask_all)[1].tolist(),
                               np.nonzero(mask_all)[0].tolist()))
            remainder = [i for i, (x, y) in enumerate(zip(xs.tolist(),
                                                         ys.tolist()))
                         if (x, y) not in previous]
            winner = row_scan['zero_error_cells'][0][1] if \
                len(row_scan['zero_error_cells']) == 1 else None
            alternatives = [r for r in row_scan['rows']
                            if r['column'] != winner][:1]
            entry['row_common_single_coverage'] = {
                'row': pose[0], 'points': row_scan['points'],
                'varying_colour': varying,
                'zero_error_cells': row_scan['zero_error_cells'],
                'verdict': row_scan['verdict'],
                'min_competitor': row_scan['min_competitor'],
                'remainder_after_60_variant_mask': {
                    'points': len(remainder),
                    'winner_errors': None if winner is None else sum(
                        1 for i in remainder
                        if row_predictions[(pose[0], winner)][i]
                        != tuple(screen[origin[1] + ys[i], origin[0] + xs[i]])),
                    'nearest_alternative': None if not alternatives else {
                        'column': alternatives[0]['column'],
                        'errors': sum(
                            1 for i in remainder
                            if row_predictions[(pose[0],
                                                alternatives[0]['column'])][i]
                            != tuple(screen[origin[1] + ys[i],
                                            origin[0] + xs[i]]))},
                },
                'nested_sample_warning': 'the %d-point mask contains the '
                                         '%d-point mask; agreement is not '
                                         'independent evidence'
                                         % (row_scan['points'],
                                            int(mask_all.sum())),
            }
        reports.append(entry)

    evidence = {
        'title': 'Exact-match wear order on saved original frames',
        'date': '2026-12-18',
        'tool': 'tools/wear_exact_match.py',
        'inputs': {'save': os.path.relpath(args.save, ROOT),
                   'save_sha256': save_sha,
                   'profile': profile,
                   'profile_status': 'CANDIDATE from the first hand slot; the '
                                     'active profile is not decoded',
                   'worn_set_status': 'CONDITIONAL on the fixture save',
                   'action': ACTION},
        'colour_model': 'rgb & (248, 252, 248), verified on registered '
                        'single-coverage pixels by the probe; the observation '
                        'is never adjusted',
        'common_mask_60_variants': int(mask_all.sum()),
        'frames': reports,
        'boundary': 'This establishes the pixel-visible pair on the poses '
                    'with a unique zero-error cell only. It says nothing '
                    'about the original rendering mechanism, the general '
                    'equal-SEQ rule, the profile choice or the save identity.',
    }
    with open(args.out, 'w', encoding='utf-8') as handle:
        json.dump(evidence, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'out': os.path.relpath(args.out, ROOT),
                      'common_mask': int(mask_all.sum()),
                      'frames': [
                          {'frame': r['frame'].split('\\')[-1],
                           'verdict': (r.get('exact_match_60_variants')
                                       or {}).get('verdict', 'REFUSED'),
                           'zero': (r.get('exact_match_60_variants')
                                    or {}).get('zero_error_cells')}
                          for r in reports]},
                     indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
