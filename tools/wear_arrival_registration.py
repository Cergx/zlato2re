"""Bind saved arrival frames to sheet cells: direction, reflection, frame.

Offline only. Each arrival record of a run is bound to the PNG the run wrote
right after its settled() gate returned, and every number below is measured
on that frame; nothing about a particular run is baked in.

What is established and what is not:
  * the screen position of the hero is the OBSERVED registration
    ``P + (canvas - support)`` (straight) with ``support`` read from the base
    HAD record (``origin + (h1[6], h1[7])``) - a data field, never a native
    anchor claim;
  * the mirrored variant is the whole assembled canvas flipped horizontally.
    A flip about axis ``a`` and one about ``a + k`` differ by a translation,
    so the NCC cannot determine the axis; only the flip itself and the
    RELATIVE arrangement of the layers are observable (the tool checks this
    by scoring two axes);
  * one pixel stays one pixel: the helmet/weapon question at one contested
    point is a single-point statement, and the previous vote threshold is
    untouched;
  * the rows of the sheet are separate drawings per direction (evidence
    ``wear-row-mirror-20261218``); a row is NOT declared a native direction
    index here - only the observed (row, column, mirror) of each arrival is
    recorded;
  * the save identity of a run is not established: the worn set is read from
    an explicit save file and the registration only shows that the frame's
    appearance is consistent with it (a content join, not a save claim).

The per-channel colour tables are a hypothesis test, not a native decode:
they are built only on single-coverage pixels (one fully opaque layer), the
contested pixel and its neighbourhood are excluded, and a level absent
from the table is reported as unknown - never interpolated.

Run: python tools/wear_arrival_registration.py
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _entry in (os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'tools'), ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

BACK = chr(92)
ACTIONS = {'tb_stay': 0x4, 'rt_stay': 0x1}
DEFAULT_SAVE = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish',
                           'rl5-viewer-slot1.sav')
DEFAULT_RUN = os.path.join(ROOT, 'runs', 'movement756-repeated')
ARRIVALS = (('after-mid', 'after_mid'), ('return', 'after_return'),
            ('final', 'final'))
CONTESTED = (187, 149)
NEIGHBOURHOOD = 2
QUANT = (0xF8, 0xFC, 0xF8)


class AnalysisRefusal(ValueError):
    """An input cannot support the analysis; the reason is named."""


# --------------------------------------------------------------------------
# pure helpers (tested synthetically, see tests/test_wear_arrival_registration)


def quantize565(colour):
    """The measured RGB565 truncation of the wear sheets."""
    return tuple(int(v) & m for v, m in zip(colour, QUANT))


def mirror_axis(support_x):
    """The observed mirror convention: the axis between support_x-1 and x.

    The straight placement puts canvas ``support_x`` on the entity point;
    the mirrored placement puts ``support_x - 1`` there (measured peaks),
    i.e. the flip is about ``support_x - 0.5``. The axis is degenerate with
    a translation for the NCC, so this is a convention, not a measurement.
    """
    return support_x - 0.5


def mirror_canvas(lum, mask, axis):
    """Flip a canvas horizontally about ``axis``: x -> 2*axis - x."""
    import numpy as np
    width = lum.shape[1]
    out_l = np.zeros_like(lum)
    out_m = np.zeros_like(mask)
    for x in range(width):
        xm = int(round(2 * axis - x))
        if 0 <= xm < width:
            out_l[:, xm] = lum[:, x]
            out_m[:, xm] = mask[:, x]
    return out_l, out_m


def expected_top_left(P, bbox_origin, support, mirrored=False):
    """Screen top-left of the template bbox under the observed placement.

    The mirrored template is the whole canvas flipped about ``axis``; once
    flipped, its ARRAY coordinates are placed exactly like the straight one
    (the flip and the support only appear as ``2 * axis - support``, so the
    axis alone is degenerate with a translation and is never claimed).
    """
    sx, sy = support
    bx, by = bbox_origin
    return [P[0] + bx - sx, P[1] + by - sy]


def column_from_frame(frame):
    """The one indexing candidate the data supports: column = frame - 1.

    Frame 0 would give column -1: there is no column for it, so the
    correspondence is reported as unbound instead of wrapping.
    """
    return frame - 1 if frame >= 1 else None


def channel_tables(pairs_per_channel):
    """{channel: {(input, output): count}} - every pair kept, no averaging."""
    tables = {}
    for channel, pairs in pairs_per_channel.items():
        table = {}
        for source, observed in pairs:
            key = (int(source), int(observed))
            table[key] = table.get(key, 0) + 1
        tables[channel] = table
    return tables


def channel_rule(table):
    """({input: output}, conflicts) - an input with two outputs conflicts."""
    rule = {}
    conflicts = {}
    for (source, observed), count in sorted(table.items()):
        if source in rule and rule[source] != observed:
            conflicts[source] = sorted({rule[source], observed})
        else:
            rule.setdefault(source, observed)
    return rule, conflicts


def classify(rule, value, conflicts=None):
    """'match:<out>' | 'conflict:<outs>' | 'unknown' for one input level.

    A level listed in ``conflicts`` is never reported as a match: the rule
    keeps one arbitrary value there, so the conflict must be consulted.
    """
    entry = rule.get(int(value))
    if entry is None:
        return 'unknown'
    if conflicts and int(value) in conflicts:
        return 'conflict:' + ','.join(str(v) for v in sorted(conflicts[int(value)]))
    return 'match:%d' % entry


def split_train_check(keys):
    """Pre-declared split: even positions train, odd positions check.

    ``keys`` is the deterministic ordering (sorted canvas coordinates) fixed
    before any value is looked at.
    """
    ordered = sorted(keys)
    return ordered[0::2], ordered[1::2]


def top_layer_at(order, layers):
    """The last layer of ``order`` that is opaque at the point."""
    present = set(layers)
    for kind in reversed(order):
        if kind in present:
            return kind
    return None


def permutation_outcomes(kinds, layers_at_point, colours):
    """{colour: [orders]} over every permutation of ``kinds``."""
    outcomes = {}
    for order in itertools.permutations(sorted(kinds)):
        top = top_layer_at(order, layers_at_point)
        colour = colours.get(top) if top else None
        outcomes.setdefault(tuple(colour) if colour else None,
                            []).append(order)
    return outcomes


# --------------------------------------------------------------------------
# resource and frame loading


def load_cells(wear, worn, profile, action, tag):
    """[(kind, sheet, (cols, rows, fw, fh), x, y)] of one pose of one action."""
    from csx import decode as decode_csx
    from wear_appearance_report import (grid_cells, read_had, read_iad)
    from wear_resource import resource_directories
    directories = resource_directories(wear)
    base_had = read_had(wear, profile, tag)
    if base_had is None:
        raise AnalysisRefusal('no base HAD record for %s tag %#x'
                              % (profile, tag))
    (bh1, bt1), _ = base_had
    base_sheet = decode_csx(wear.read(BACK.join(
        ['wear', profile, 'animation', action + '.csx'])))
    bcols, bfw, brows, bfh = grid_cells(base_sheet, bh1[1], len(bt1) // bh1[1])
    cells = [('base', base_sheet, (bcols, brows, bfw, bfh), bh1[2], bh1[3])]
    for row in worn:
        group = row['wear_group']
        if not group:
            continue
        kinds = directories.get(group.lower(), ())
        if not kinds:
            raise AnalysisRefusal('group %r has no wear resource' % group)
        kind = kinds[0].split('/')[1]
        block = read_iad(wear, profile, kind, group, tag)
        member = BACK.join(['wear', profile, kind, group.lower(),
                            'animation', action + '.csx'])
        if block is None or member not in wear.by_name:
            raise AnalysisRefusal('%s/%s has no %s sheet' % (kind, group, action))
        (h1, t1), _ = block
        sheet = decode_csx(wear.read(member))
        cols, fw, rows, fh = grid_cells(sheet, h1[0], len(t1) // h1[0])
        cells.append((kind, sheet, (cols, rows, fw, fh), h1[3], h1[4]))
    return cells, (bh1[2], bh1[3], bh1[6], bh1[7])


def placed_cells(cells, row, column, mirror=False):
    """[(kind, RGBA, x, y)] of one cell; layers flipped in place if asked."""
    import numpy as np
    from wear_appearance_report import cut_cell
    placed = []
    for kind, sheet, (cols, rows, fw, fh), x, y in cells:
        if row >= rows or column >= cols:
            raise AnalysisRefusal('cell %d,%d missing in layer %s'
                                  % (row, column, kind))
        rgba = np.asarray(cut_cell(sheet, cols, rows, fw, fh, row, column))
        if mirror:
            rgba = np.ascontiguousarray(rgba[:, ::-1])
        placed.append((kind, rgba, x, y))
    return placed


def coverage(cells):
    """(count per canvas pixel, {kind: (alpha, rgb, x, y)})."""
    import numpy as np
    canvas = (max(y + rgba.shape[0] for _k, rgba, x, y in cells),
              max(x + rgba.shape[1] for _k, rgba, x, y in cells))
    cover = np.zeros(canvas, dtype=np.int16)
    layers = {}
    for kind, rgba, x, y in cells:
        h, w = rgba.shape[:2]
        cover[y:y + h, x:x + w] += (rgba[..., 3] > 0)
        layers[kind] = (rgba[..., 3], rgba[..., :3], x, y)
    return cover, layers


def fitting_template(cells):
    """(lum, mask, stats) on exactly one fully opaque layer per pixel."""
    import numpy as np
    cover, layers = coverage(cells)
    lum = np.zeros(cover.shape, dtype=float)
    mask = np.zeros(cover.shape, dtype=bool)
    for kind, (alpha, rgb, x, y) in layers.items():
        h, w = alpha.shape
        single = (cover[y:y + h, x:x + w] == 1) & (alpha == 255)
        mask[y:y + h, x:x + w] |= single
        grey = rgb.astype(float) @ np.array([0.299, 0.587, 0.114])
        lum[y:y + h, x:x + w][single] = grey[single]
    return lum, mask, {'fit_pixels': int(mask.sum()),
                       'overlap_excluded': int((cover >= 2).sum())}


def bbox(mask):
    import numpy as np
    ys, xs = np.nonzero(mask)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def assemble_layers(placed):
    """(assembly, base rect, bbox) of [(kind, RGBA, x, y)] under the orders."""
    from training_wear import admissible_orders
    from wear_static import Layer, assemble
    layers = [Layer(kind, rgba, x, y) for kind, rgba, x, y in placed]
    orders = admissible_orders([layer.kind for layer in layers])
    assembly = assemble(layers, orders)
    base = [layer for layer in layers if layer.kind == 'base'][0]
    base_rect = (base.x, base.y, int(base.pixels.shape[1]),
                 int(base.pixels.shape[0]))
    points = list(assembly.colours) + [tuple(a['canvas'])
                                      for a in assembly.ambiguous]
    box = (min(p[0] for p in points), min(p[1] for p in points),
           max(p[0] for p in points), max(p[1] for p in points))
    return assembly, base_rect, box


# --------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--run', default=DEFAULT_RUN)
    parser.add_argument('--save', default=DEFAULT_SAVE)
    parser.add_argument('--control-run', default=os.path.join(
        ROOT, 'runs', 'movement757-route'))
    parser.add_argument('--out', default=os.path.join(
        ROOT, 'evidence', 'wear-arrival-registration-20261218.json'))
    parser.add_argument('--window', type=int, default=110)
    args = parser.parse_args(argv)

    import numpy as np
    from PIL import Image
    from save_reader import load_world
    from item_labels import load_item_labels
    from wear_appearance_report import open_paks, worn_table
    from wear_slots import load_wear_slots
    from wear_frame_order_probe import masked_ncc, top_peaks

    arrivals = json.load(open(os.path.join(args.run, 'arrivals.json'),
                              encoding='utf-8'))
    samples = json.load(open(os.path.join(args.run, 'samples.json'),
                            encoding='utf-8'))
    save_bytes = open(args.save, 'rb').read()
    save_sha = hashlib.sha256(save_bytes).hexdigest()
    world = load_world(save_bytes)[1]
    worn = worn_table(world, load_item_labels(), load_wear_slots())
    hand = [r['hand_slot'] for r in worn if r['hand_slot']]
    profile = hand[0] if hand else 'noweapon_thrw'
    action = 'rt_stay'
    wear = open_paks()['wear']
    cells, base = load_cells(wear, worn, profile, action, ACTIONS[action])
    base_x, base_y, support_dx, support_dy = base
    support = (base_x + support_dx, base_y + support_dy)

    # provenance: the PNG is written after settled() returned; the arrival
    # record is that settled row, the phase samples end with it.
    phases = {}
    for index, sample in enumerate(samples['samples']):
        phases.setdefault(sample['phase'], []).append(index)

    templates = {}
    for row in range(5):
        for column in range(12):
            for mirrored in (False, True):
                placed = placed_cells(cells, row, column)
                lum, mask, stats = fitting_template(placed)
                if mirrored:
                    lum, mask = mirror_canvas(lum, mask, mirror_axis(support[0]))
                x0, y0, x1, y1 = bbox(mask)
                templates[(row, column, mirrored)] = (
                    lum[y0:y1, x0:x1], mask[y0:y1, x0:x1], (x0, y0), stats)

    def score(frame_gray, P, key, window):
        lum, mask, origin, stats = templates[key]
        x0 = max(0, P[0] - window)
        y0 = max(0, P[1] - window)
        win = frame_gray[y0:P[1] + window, x0:P[0] + window]
        ncc, valid, _n = masked_ncc(win, lum, mask)
        peaks = top_peaks(ncc, valid, count=2)
        if not peaks:
            raise AnalysisRefusal('no valid position for %r' % (key,))
        peak = peaks[0]
        return {'key': list(key), 'score': peak['score'],
                'peak': [x0 + peak['x'], y0 + peak['y']],
                'runner_up': peaks[1]['score'] if len(peaks) > 1 else None,
                'bbox_origin': list(origin), 'fit_pixels': stats['fit_pixels'],
                'expected': expected_top_left(P, origin, support, key[2])}

    positions = {'start': samples['samples'][0]['server']['position']}
    for name, key in ARRIVALS:
        positions[name] = arrivals[key]['server']['position']
    sequence = ['start', 'after-mid', 'return', 'final']

    def leg_vector(name):
        index = sequence.index(name)
        before = positions[sequence[index - 1]]
        now = positions[name]
        return [now[0] - before[0], now[1] - before[1]]

    report = {'title': 'Arrival frames bound to wear sheet cells',
              'date': '2026-12-18',
              'tool': 'tools/wear_arrival_registration.py',
              'inputs': {'run': os.path.relpath(args.run, ROOT),
                         'save': os.path.relpath(args.save, ROOT),
                         'save_sha256': save_sha},
              'appearance': {'profile_from_hand_slot': profile,
                             'profile_status': 'CONDITIONAL: the '
                             'active-profile selection is not decoded',
                             'action': action,
                             'worn_groups': [r['wear_group'] for r in worn
                                             if r['wear_group']],
                             'save_identity': 'NOT ESTABLISHED for the run; '
                             'the worn set is read from the named save and '
                             'the registration only shows a consistent '
                             'appearance (content join)'},
              'support': {'canvas': list(support),
                          'source': 'base HAD origin h1[2],h1[3] + '
                                    'h1[6],h1[7] (a data field)',
                          'mirror_axis_convention': mirror_axis(support[0]),
                          'axis_degenerate': 'a flip about a and a+2 '
                          'gives the same NCC, shifted by 4 px - checked '
                          'below'},
              'provenance': {
                  'png_order': 'capture_frame runs after settled() '
                  'returns, so the PNG shows the state at or after the '
                  'gate; the arrival record is the settled row',
                  'read_vs_exposure': 'a ReadProcessMemory sample is not '
                  'the screen exposure instant; the record fields and the '
                  'drawn sprite may be one tick apart',
                  'phase_samples': {name: [phases[key][0], phases[key][-1]]
                                    for name, key in
                                    (('after-mid-arrival', 'after-mid-arrival'),
                                     ('return-arrival', 'return-arrival'),
                                     ('final-arrival', 'final-arrival'))
                                    if key in phases}},
              'frames': {}}

    order_canvas = None
    for name, key in ARRIVALS:
        record = arrivals[key]
        entity = [e for e in record['entities'] if e['id'] == 1][0]
        camera = record['camera_fields_9590'][:2]
        P = [entity['position'][0] - camera[0],
             entity['position'][1] - camera[1]]
        path = os.path.join(args.run, 'screenshots', name + '-arrival.png')
        gray = np.asarray(Image.open(path).convert('L'), dtype=float)
        rgb = np.asarray(Image.open(path).convert('RGB'))
        ranked = sorted(
            (score(gray, P, (row, column, mirrored), args.window)
             for row in range(5) for column in range(12)
             for mirrored in (False, True)),
            key=lambda entry: -entry['score'])
        best = ranked[0]
        row, column, mirrored = best['key']
        movement = record['server']['movement']
        others = {}
        for tag, pick in (
                ('other_row', lambda e: e['key'][2] == mirrored
                 and e['key'][1] == column and e['key'][0] != row),
                ('other_column', lambda e: e['key'][2] == mirrored
                 and e['key'][0] == row and e['key'][1] != column),
                ('other_reflection', lambda e: e['key'][2] != mirrored
                 and e['key'][0] == row and e['key'][1] == column),
                ('other_row_and_column', lambda e: e['key'][2] == mirrored
                 and e['key'][0] != row and e['key'][1] != column)):
            candidates = [e for e in ranked if pick(e)]
            others[tag] = (candidates[0] if candidates else None)
        shift = [best['peak'][0] - best['expected'][0],
                 best['peak'][1] - best['expected'][1]]
        placed = placed_cells(cells, row, column)
        # independent pixel control: the same fixed offset on disjoint halves
        lum, mask, origin, _ = templates[(row, column, mirrored)]
        ox = best['peak'][0]
        oy = best['peak'][1]
        half_scores = {}
        for label, keep in (('checker_a', lambda yy, xx: (yy + xx) % 2 == 0),
                            ('checker_b', lambda yy, xx: (yy + xx) % 2 == 1)):
            sub = np.zeros_like(mask)
            ys, xs = np.nonzero(mask)
            for yy, xx in zip(ys.tolist(), xs.tolist()):
                if keep(yy + origin[1], xx + origin[0]):
                    sub[yy, xx] = True
            if sub.sum() < 20:
                half_scores[label] = None
                continue
            patch = gray[oy:oy + lum.shape[0], ox:ox + lum.shape[1]]
            values = patch[sub]
            model = lum[sub]
            if values.std() == 0 or model.std() == 0:
                half_scores[label] = None
                continue
            half_scores[label] = float(np.corrcoef(values, model)[0, 1])
        report['frames'][name] = {
            'png': os.path.relpath(path, ROOT),
            'png_sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
            'P_world_minus_camera': P,
            'entity_1': {'position': entity['position'],
                         'direction': entity['direction'],
                         'action': entity['action']},
            'server': {'action': movement['action'],
                       'animation': movement['animation'],
                       'heading': movement['heading'],
                       'frame': movement['frame'],
                       'tick_ms': movement['tick_ms'],
                       'tick_clock': movement['tick_clock'],
                       'global_clock': movement['global_clock']},
            'best': best,
            'peak_minus_expected': shift,
            'column_from_frame': column_from_frame(movement['frame']),
            'best_column': column,
            'heading_direction': {
                'heading': movement['heading'],
                'client_direction': entity['direction'],
                'leg_vector': leg_vector(name),
                'note': 'heading and direction are recorded values; no '
                        'mapping between them is claimed'},
            'candidates': {tag: (entry and {'key': entry['key'],
                                            'score': entry['score']})
                           for tag, entry in others.items()},
            'margin_to_other_row': round(best['score'] - others['other_row']['score'], 6),
            'margin_to_other_column': round(best['score'] - others['other_column']['score'], 6),
            'margin_to_other_reflection': round(best['score'] - others['other_reflection']['score'], 6),
            'independent_pixel_control': half_scores,
        }
        if name == 'return':
            order_canvas = (row, column, mirrored, best, placed, P, rgb, gray)
        # axis degeneracy: a flip about axis and axis+2 differ by a pure
        # translation, so both must reach the same best score
        axis = mirror_axis(support[0])
        same_cell = []
        for offset in (0, 2):
            lum_m, mask_m = mirror_canvas(*fitting_template(placed)[:2],
                                          axis + offset)
            mx0, my0, mx1, my1 = bbox(mask_m)
            win_y0 = max(0, P[1] - args.window)
            win_x0 = max(0, P[0] - args.window)
            win = gray[win_y0:P[1] + args.window, win_x0:P[0] + args.window]
            ncc_m, valid_m, _n = masked_ncc(win, lum_m[my0:my1, mx0:mx1],
                                           mask_m[my0:my1, mx0:mx1])
            peaks_m = top_peaks(ncc_m, valid_m, count=1)
            same_cell.append({'axis': axis + offset,
                              'score': peaks_m[0]['score'] if peaks_m else None,
                              'peak': [win_x0 + peaks_m[0]['x'],
                                       win_y0 + peaks_m[0]['y']]
                              if peaks_m else None})
        report['frames'][name]['axis_degenerate_check'] = {
            'flips': same_cell,
            'delta': (same_cell[1]['score'] - same_cell[0]['score'])
            if same_cell[0]['score'] is not None
            and same_cell[1]['score'] is not None else None,
            'peak_shift': [same_cell[1]['peak'][i] - same_cell[0]['peak'][i]
                           for i in (0, 1)] if same_cell[1]['peak'] else None}

    # colour analysis at the RETURN registration (the mirrored 0.9995 frame)
    row, column, mirrored, best, placed, P, rgb, gray = order_canvas
    cover, layers = coverage(placed)
    lum, mask, _ = fitting_template(placed)
    axis = mirror_axis(support[0]) if mirrored else None
    if mirrored:
        lum, mask = mirror_canvas(lum, mask, axis)
    x0, y0, _x1, _y1 = bbox(mask)
    peak = best['peak']
    origin = (x0, y0)

    def canvas_of(xx):
        """The original canvas column of an array column."""
        return int(round(2 * axis - xx)) if mirrored else int(xx)

    def screen_of(canvas):
        xx = int(round(2 * axis - canvas[0])) if mirrored else canvas[0]
        return (peak[0] + xx - origin[0], peak[1] + canvas[1] - origin[1])

    contested = CONTESTED
    near = lambda key: (abs(key[0] - contested[0]) <= NEIGHBOURHOOD
                       and abs(key[1] - contested[1]) <= NEIGHBOURHOOD)
    pairs = {'red': [], 'green': [], 'blue': []}
    calibration = {'red': [], 'green': [], 'blue': []}
    source565 = {}
    observed_of = {}
    for yy, xx in zip(*np.nonzero(mask)):
        if cover[yy, xx] != 1:
            continue
        key = (canvas_of(xx), int(yy))
        screen = screen_of(key)
        if not (0 <= screen[0] < rgb.shape[1] and 0 <= screen[1] < rgb.shape[0]):
            continue
        observed = tuple(int(v) for v in rgb[screen[1], screen[0]])
        predicted = None
        for kind, (alpha, colour, lx, ly) in layers.items():
            cy, cx = key[1] - ly, key[0] - lx
            if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1] \
                    and alpha[cy, cx] == 255:
                predicted = quantize565(colour[cy, cx])
                break
        if predicted is None:
            continue
        source565[key] = predicted
        observed_of[key] = observed
        for index, channel in enumerate(('red', 'green', 'blue')):
            pairs[channel].append((predicted[index], observed[index]))
            if not near(key):
                calibration[channel].append((predicted[index],
                                             observed[index]))
    tables = channel_tables(pairs)
    calibration_tables = channel_tables(calibration)
    rules = {}
    for channel, table in calibration_tables.items():
        rule, conflicts = channel_rule(table)
        rules[channel] = {'levels': len(rule), 'conflicts': conflicts,
                          'entries': {'%d' % k: v for k, v in
                                      sorted(rule.items())}}
    # pre-declared split of the calibration set: sorted canvas coordinates,
    # even index train, odd check
    keys = sorted(k for k in source565 if not near(k))
    train, check = split_train_check(keys)
    split_result = {}
    for channel_index, channel in enumerate(('red', 'green', 'blue')):
        train_pairs = {}
        for key in train:
            source = source565[key][channel_index]
            out = observed_of[key][channel_index]
            train_pairs.setdefault(source, {}).setdefault(out, 0)
            train_pairs[source][out] += 1
        rule = {}
        conflicts = []
        for source, outcomes in sorted(train_pairs.items()):
            if len(outcomes) > 1:
                conflicts.append(source)
            rule[source] = max(sorted(outcomes), key=lambda k: outcomes[k])
        hits = misses = unknown = 0
        for key in check:
            source = source565[key][channel_index]
            if source not in rule:
                unknown += 1
            elif rule[source] == observed_of[key][channel_index]:
                hits += 1
            else:
                misses += 1
        split_result[channel] = {'train_pixels': len(train),
                                 'check_pixels': len(check),
                                 'train_conflicts': conflicts,
                                 'check_hits': hits, 'check_misses': misses,
                                 'check_unknown': unknown}
    contested_screen = screen_of(contested)
    covering = []
    for kind, (alpha, colour, lx, ly) in layers.items():
        cy, cx = contested[1] - ly, contested[0] - lx
        if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1] \
                and alpha[cy, cx] > 0:
            covering.append({'layer': kind,
                             'alpha': int(alpha[cy, cx]),
                             'rgb565': list(quantize565(colour[cy, cx]))})
    observed_contested = tuple(int(v) for v in rgb[contested_screen[1],
                                                   contested_screen[0]])
    other_80 = sorted(k for k, v in source565.items() if v == (80, 80, 80))
    other_80_observed = {}
    for key in other_80:
        other_80_observed.setdefault('%d,%d,%d' % observed_of[key], 0)
        other_80_observed['%d,%d,%d' % observed_of[key]] += 1
    excluded = sorted(list(k) for k in source565 if near(k))
    colours = {entry['layer']: entry['rgb565'] for entry in covering}
    kinds = [kind for kind, _s, _g, _x, _y in cells]
    outcomes = permutation_outcomes(kinds, list(colours), colours)
    from training_wear import admissible_orders
    admissible = admissible_orders(kinds)
    admissible_outcomes = {}
    for order in admissible:
        top = top_layer_at(order, list(colours))
        admissible_outcomes.setdefault(top, []).append(order)
    # which cells are order-ambiguous at all (the other contested cells)
    ambiguous_cells = []
    for r in range(5):
        for c in range(12):
            _asm, _rect, _bb = assemble_layers(placed_cells(cells, r, c))
            if _asm.status != 'EXACT':
                ambiguous_cells.append({'cell': [r, c],
                                        'ambiguous': len(_asm.ambiguous),
                                        'conditional': not (r == row and c == column)})
    report['colour_model'] = {
        'registration': {'key': best['key'], 'peak': peak,
                         'bbox_origin': list(origin), 'P': P},
        'single_coverage_pixels': len(source565),
        'per_channel_calibration': rules,
        'diagnostics_all_single_coverage': {
            'red_64_to_48': tables['red'].get((64, 48)),
            'red_80_to_64': tables['red'].get((80, 64)),
            'green_76_to_88': tables['green'].get((76, 88)),
            'green_80_to_88': tables['green'].get((80, 88)),
            'green_76_present': any(source == 76
                                    for source, _out in tables['green']),
            'blue_80_to_80': tables['blue'].get((80, 80)),
            'source_565_80_80_80_pixels': len(other_80),
            'source_565_80_80_80_observed': other_80_observed,
            'distinct_inputs': {channel: len({k[0] for k in tables[channel]})
                                for channel in tables},
            'conflicts': {channel: channel_rule(tables[channel])[1]
                          for channel in tables}},
        'pre_declared_split': {
            'rule': 'contested +-2 excluded; sorted canvas coordinates, '
                    'even index train, odd check',
            'result': split_result},
        'contested_point': {
            'canvas': list(contested),
            'screen': list(contested_screen),
            'covering': covering,
            'observed_rgb': list(observed_contested),
            'neighbourhood_excluded': excluded,
            'exactly_two_opaque': len(covering) == 2,
            'base_opaque': any(e['layer'] == 'base' for e in covering),
            'seen_by_preliminary_analysis': True},
        'permutations': {
            'count': len(list(itertools.permutations(kinds))),
            'colours_by_top': {None if c is None else '%d,%d,%d' % c: len(v)
                               for c, v in outcomes.items()},
            'admissible_orders': len(admissible),
            'admissible_top': {k: len(v) for k, v in admissible_outcomes.items()},
            'intersection_is_conditional': 'the eight admissible orders '
            'carry over from the stance row only under the explicit '
            'hypothesis that the draw order is the same for every pose; '
            'SEQ is not an order source'},
        'ambiguous_cells': ambiguous_cells,
    }
    report['pre_registration'] = {
        'fixed_before_checking_the_control': True,
        'control_run': os.path.relpath(args.control_run, ROOT),
        'predictions': [
            'the best cell of each arrival frame has column == server frame - 1',
            'the observed peak equals P + (template bbox origin) - support',
            'the best masked NCC is at least 0.99 and the mirrored variant is '
            'only used when the straight one is not the best',
            'the runner-up column is at most one column away at a lower score'],
        'falsified_by': 'any arrival whose best score is below 0.99, whose '
                        'column differs from frame - 1, or whose peak does '
                        'not equal the placement formula',
    }
    control = {}
    if args.control_run and os.path.exists(os.path.join(args.control_run,
                                                       'arrivals.json')):
        control_arrivals = json.load(open(os.path.join(
            args.control_run, 'arrivals.json'), encoding='utf-8'))
        for name, key in ARRIVALS:
            if key not in control_arrivals:
                continue
            record = control_arrivals[key]
            entity = [e for e in record['entities'] if e['id'] == 1][0]
            camera = record['camera_fields_9590'][:2]
            P = [entity['position'][0] - camera[0],
                 entity['position'][1] - camera[1]]
            path = os.path.join(args.control_run, 'screenshots',
                                name + '-arrival.png')
            if not os.path.exists(path):
                continue
            gray = np.asarray(Image.open(path).convert('L'), dtype=float)
            ranked = sorted(
                (score(gray, P, (row, column, mirrored), args.window)
                 for row in range(5) for column in range(12)
                 for mirrored in (False, True)),
                key=lambda entry: -entry['score'])
            best = ranked[0]
            movement = record['server']['movement']
            control[name] = {
                'P_world_minus_camera': P,
                'best': best['key'], 'score': best['score'],
                'peak_minus_expected': [
                    best['peak'][0] - best['expected'][0],
                    best['peak'][1] - best['expected'][1]],
                'column_from_frame': column_from_frame(movement['frame']),
                'server_frame': movement['frame'],
                'heading': movement['heading'],
                'client_direction': entity['direction'],
                'runner_up_column': ranked[1]['key'],
                'runner_up_score': ranked[1]['score'],
            }
    report['control_run'] = control
    confirmed = []
    for name, frame in report['frames'].items():
        confirmed.append({'run': os.path.basename(args.run), 'frame': name,
                          'client_direction': frame['entity_1']['direction'],
                          'heading': frame['server']['heading'],
                          'server_frame': frame['server']['frame'],
                          'cell': frame['best']['key'][:2],
                          'mirrored': frame['best']['key'][2],
                          'column_from_frame': frame['column_from_frame'],
                          'score': frame['best']['score']})
    for name, entry in control.items():
        confirmed.append({'run': os.path.basename(args.control_run),
                          'frame': name,
                          'client_direction': entry['client_direction'],
                          'heading': entry['heading'],
                          'server_frame': entry['server_frame'],
                          'cell': entry['best'][:2],
                          'mirrored': entry['best'][2],
                          'column_from_frame': entry['column_from_frame'],
                          'score': entry['score']})
    report['directions'] = {
        'confirmed_observations': confirmed,
        'consistent_row_and_mirror': [
            {'direction': direction,
             'row_and_mirror': [row, mirrored],
             'observations': sum(1 for c in confirmed
                                 if c['client_direction'] == direction),
             'headings': sorted({c['heading'] for c in confirmed
                                 if c['client_direction'] == direction})}
            for direction, row, mirrored in ((3, 1, False), (4, 3, True))
            if all(c['cell'][0] == row and c['mirrored'] == mirrored
                   for c in confirmed
                   if c['client_direction'] == direction)],
        'row_follows_direction_not_heading': {
            'direction_3': 'row 1 with heading 1 (movement756) and heading 5 '
                           '(movement757)',
            'note': 'the column follows the frame, the row the direction in '
                    'these observations'},
        'untested_directions': sorted(set(range(12))
                                      - {c['client_direction']
                                         for c in confirmed}),
        'no_mapping_claimed': 'the row is a separate drawing per direction; '
                              'a direction table would need more arrivals',
    }
    report['next_experiment'] = (
        'one more arrival with a direction not yet observed (e.g. 6 in a '
        'second run), recorded before the frame is read, to test whether the '
        'row and the mirror are a function of the direction')
    report['time_interpretation'] = {
        'source': 'evidence/training-wear-stance-20261218.json (~10 s note)',
        'exact_10000_ms': {'ticks_71': 10000 / 71, 'ticks_88': 10000 / 88,
                           'remainder_mod_12_71': (10000 / 71) % 12,
                           'remainder_mod_12_88': (10000 / 88) % 12},
        'png_names': 'post-load-5s/15s/30s are labels, not measurements of '
                     'the interval - they cannot pin a tick count',
        'episodes': 'the overall remainder is not a per-episode remainder: '
                    'each continuous episode keeps the phase it started with',
        'floor_vs_fraction': {
            'ticks_71_floor_remainder': int(10000 / 71) % 12,
            'ticks_88_floor_remainder': int(10000 / 88) % 12,
            'note': 'the interval itself comes from the PNG names, so both '
                    'the floor and the fraction are compatible with 71 and '
                    'only 88 is outside the 9-column observation'},
        'per_episode': [],
    }
    episode_source = os.path.join(ROOT, 'runs', 'movement-slot1-timing',
                                  'samples.json')
    if os.path.exists(episode_source):
        trace = json.load(open(episode_source, encoding='utf-8'))['samples']
        good = []
        for previous, item in zip(trace, trace[1:]):
            pm, cm = previous['server']['movement'], item['server']['movement']
            step = cm['tick_clock'] - pm['tick_clock']
            good.append((pm['action'], pm['animation'], pm['tick_ms'])
                        == (cm['action'], cm['animation'], cm['tick_ms'])
                        and step == cm['tick_ms'])
        episodes = []
        index = 0
        while index < len(good):
            if not good[index]:
                index += 1
                continue
            end = index
            while end < len(good) and good[end]:
                end += 1
            first = trace[index]['server']['movement']
            last = trace[end]['server']['movement']
            ticks = end - index
            episodes.append({
                'action': first['action'], 'tick_ms': first['tick_ms'],
                'ticks': ticks, 'ticks_mod_12': ticks % 12,
                'frame_start': first['frame'], 'frame_end': last['frame'],
                'predicted_end': (first['frame'] + ticks) % 12,
                'consistent': (first['frame'] + ticks) % 12
                == last['frame'] % 12})
            index = end
        report['time_interpretation']['per_episode'] = {
            'episodes': len(episodes),
            'ticks_total': sum(e['ticks'] for e in episodes),
            'ticks_mod_12_histogram': {str(r): sum(1 for e in episodes
                                                  if e['ticks_mod_12'] == r)
                                       for r in sorted({e['ticks_mod_12']
                                                        for e in episodes})},
            'consistent': sum(1 for e in episodes if e['consistent']),
            'inconsistent': [e for e in episodes if not e['consistent']][:5],
            'first': episodes[:2],
            'note': 'each episode keeps the phase it started with; the '
                    'overall remainder from t=0 does not apply to them',
        }
    with open(args.out, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=1)
        handle.write('\n')
    print(json.dumps({name: {'best': frame['best']['key'],
                             'score': round(frame['best']['score'], 6),
                             'column_from_frame': frame['column_from_frame'],
                             'peak_minus_expected': frame['peak_minus_expected']}
                      for name, frame in report['frames'].items()},
                     indent=1))
    print('out', os.path.relpath(args.out, ROOT))


if __name__ == '__main__':
    main()
