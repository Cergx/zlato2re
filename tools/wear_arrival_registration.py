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
# canonical frame name -> PNG stem (the recorded phase is the stem)
CANONICAL_FRAMES = (('after-mid', 'after-mid-arrival'),
                    ('return', 'return-arrival'),
                    ('final', 'final-arrival'))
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


def bind_arrivals(entries):
    """{canonical frame: JSON key} by the recorded phase, with checks.

    The phase field is the PNG stem the record belongs to; the JSON key is
    not (movement757-route stores ``after_forward`` for return-arrival and
    ``after_return`` for final-arrival). A frame is bound only when exactly
    one entry names its phase; misses, duplicates, unknown phases and
    entries no canonical frame claims are reported, never skipped.
    """
    stems = {stem for _canonical, stem in CANONICAL_FRAMES}
    bound = {}
    problems = {'missing': [], 'duplicate': [], 'unknown_phase': [],
                'unused_entries': []}
    for canonical, stem in CANONICAL_FRAMES:
        keys = sorted(k for k, v in entries.items() if v.get('phase') == stem)
        if len(keys) > 1:
            # reported as a duplicate only: the frame stays unbound, which
            # the caller sees as a missing key in ``bound``
            problems['duplicate'].append({'frame': canonical, 'keys': keys})
        elif not keys:
            problems['missing'].append({'frame': canonical, 'phase': stem})
        else:
            bound[canonical] = keys[0]
    claimed = set(bound.values())
    for key, value in entries.items():
        if value.get('phase') not in stems:
            problems['unknown_phase'].append({'key': key,
                                              'phase': value.get('phase')})
        elif key not in claimed:
            problems['unused_entries'].append({'key': key,
                                               'phase': value.get('phase')})
    return bound, problems


def single_coverage_keys(mask, cover, axis=None):
    """Original-canvas (x, y) keys of a mask that sit on single coverage.

    ``mask`` may be in mirrored ARRAY coordinates (``axis`` given): every
    pixel is mapped back to the ORIGINAL canvas before ``cover`` (which is
    built in original coordinates) is consulted. Indexing cover with the
    mirrored array coordinates instead silently drops valid pixels.
    """
    import numpy as np
    keys = []
    for yy, xx in zip(*np.nonzero(mask)):
        if axis is not None:
            xx = int(round(2 * axis - xx))
        else:
            xx = int(xx)
        yy = int(yy)
        if 0 <= xx < cover.shape[1] and 0 <= yy < cover.shape[0] \
                and cover[yy, xx] == 1:
            keys.append((xx, yy))
    return keys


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


def pair_probe(placed, peak, rgb, support, contested, mirrored, kinds,
               neighbourhood=2):
    """Colour pairs at one registration, in ONE coordinate system.

    The template mask may be mirrored; every mask pixel is mapped back to
    the ORIGINAL canvas before the layer coverage (built in original
    coordinates) or the layer offsets are consulted. Returns the single
    coverage pairs, the per-channel tables (calibration excludes the
    contested neighbourhood), the per-layer classes at the contested point
    and the whole-silhouette records for the draw-order check.
    """
    import numpy as np
    cover, layers = coverage(placed)
    lum, mask, _stats = fitting_template(placed)
    axis = mirror_axis(support[0]) if mirrored else None
    if mirrored:
        lum, mask = mirror_canvas(lum, mask, axis)
    x0, y0, _x1, _y1 = bbox(mask)
    origin = (x0, y0)

    def canvas_of(xx):
        return int(round(2 * axis - xx)) if mirrored else int(xx)

    def screen_of(canvas):
        xx = int(round(2 * axis - canvas[0])) if mirrored else canvas[0]
        return (peak[0] + xx - origin[0], peak[1] + canvas[1] - origin[1])

    near = lambda key: (abs(key[0] - contested[0]) <= neighbourhood
                        and abs(key[1] - contested[1]) <= neighbourhood)
    pairs = {'red': [], 'green': [], 'blue': []}
    calibration = {'red': [], 'green': [], 'blue': []}
    source565 = {}
    observed_of = {}
    skipped = {'not_single_coverage': 0, 'off_screen': 0,
               'no_full_opaque_layer': 0}
    multi = []
    for yy, xx in zip(*np.nonzero(mask)):
        key = (canvas_of(xx), int(yy))
        screen = screen_of(key)
        if not (0 <= screen[0] < rgb.shape[1]
                and 0 <= screen[1] < rgb.shape[0]):
            skipped['off_screen'] += 1
            continue
        observed = tuple(int(v) for v in rgb[screen[1], screen[0]])
        stack = []
        for kind in kinds:
            alpha, colour, lx, ly = layers[kind]
            cy, cx = key[1] - ly, key[0] - lx
            if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1] \
                    and alpha[cy, cx] == 255:
                stack.append((kind, quantize565(colour[cy, cx])))
        if cover[key[1], key[0]] != 1:
            skipped['not_single_coverage'] += 1
            continue
        if not stack:
            skipped['no_full_opaque_layer'] += 1
            continue
        predicted = stack[0][1]
        source565[key] = predicted
        observed_of[key] = observed
        for index, channel in enumerate(('red', 'green', 'blue')):
            pairs[channel].append((predicted[index], observed[index]))
            if not near(key):
                calibration[channel].append((predicted[index],
                                             observed[index]))
    # whole silhouette: the union of the layers (original coordinates),
    # recorded where at least two layers are fully opaque there
    union = np.zeros_like(cover, dtype=bool)
    for kind in kinds:
        alpha, _colour, lx, ly = layers[kind]
        union[ly:ly + alpha.shape[0], lx:lx + alpha.shape[1]] |= alpha > 0
    for yy, xx in zip(*np.nonzero(union)):
        key = (int(xx), int(yy))
        screen = screen_of(key)
        if not (0 <= screen[0] < rgb.shape[1]
                and 0 <= screen[1] < rgb.shape[0]):
            continue
        stack = []
        for kind in kinds:
            alpha, colour, lx, ly = layers[kind]
            cy, cx = key[1] - ly, key[0] - lx
            if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1] \
                    and alpha[cy, cx] == 255:
                stack.append((kind, quantize565(colour[cy, cx])))
        if len(stack) > 1:
            multi.append({'stack': [k for k, _c in stack],
                          'colours': {k: list(c) for k, c in stack},
                          'observed': [int(v) for v in rgb[screen[1],
                                                          screen[0]]]})
    tables = channel_tables(pairs)
    rules = {}
    for channel, table in channel_tables(calibration).items():
        rule, conflicts = channel_rule(table)
        rules[channel] = {'rule': rule, 'conflicts': conflicts,
                          'levels': len(rule)}
    # pre-declared split: sorted canvas coordinates, even index train,
    # odd check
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
    covering = []
    for kind in kinds:
        alpha, colour, lx, ly = layers[kind]
        cy, cx = contested[1] - ly, contested[0] - lx
        if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1] \
                and alpha[cy, cx] > 0:
            covering.append({'layer': kind, 'alpha': int(alpha[cy, cx]),
                             'rgb565': list(quantize565(colour[cy, cx]))})
    contested_screen = screen_of(contested)
    observed_contested = tuple(int(v) for v in rgb[contested_screen[1],
                                                   contested_screen[0]])
    layer_classes = {}
    for entry in covering:
        layer_classes[entry['layer']] = {
            channel: classify(rules[channel]['rule'],
                              entry['rgb565'][index],
                              rules[channel]['conflicts'])
            for index, channel in enumerate(('red', 'green', 'blue'))}
    other_565 = {}
    for key, value in source565.items():
        other_565.setdefault('%d,%d,%d' % value, {})
        label = '%d,%d,%d' % observed_of[key]
        other_565['%d,%d,%d' % value][label] = \
            other_565['%d,%d,%d' % value].get(label, 0) + 1
    return {'single_coverage_pixels': len(source565),
            'skipped': skipped,
            'tables': tables,
            'rules': rules,
            'split_result': split_result,
            'source565': source565,
            'observed_of': observed_of,
            'contested': {'canvas': list(contested),
                          'screen': list(contested_screen),
                          'covering': covering,
                          'observed_rgb': list(observed_contested),
                          'layer_classes': layer_classes,
                          'exactly_two_opaque': len(covering) == 2,
                          'base_opaque': any(e['layer'] == 'base'
                                             for e in covering)},
            'source565_observations': other_565,
            'multi_coverage_records': multi}


def silhouette_orders(records, kinds, rules):
    """Per draw order: multi-coverage pixels explained on the whole silhouette.

    The top layer of each pixel follows the order; its RGB565 level is looked
    up in the measured per-channel table. A level absent from the table is
    unknown (never interpolated), a conflicted level is undecidable.
    """
    out = []
    for order in itertools.permutations(kinds):
        rank = {kind: index for index, kind in enumerate(order)}
        hits = misses = unknown = 0
        for record in records:
            top = max(record['stack'], key=lambda kind: rank[kind])
            predicted = record['colours'][top]
            for index, channel in enumerate(('red', 'green', 'blue')):
                rule = rules[channel]
                if predicted[index] in rule['conflicts']:
                    continue
                level = rule['rule'].get(predicted[index])
                if level is None:
                    unknown += 1
                elif level == record['observed'][index]:
                    hits += 1
                else:
                    misses += 1
        out.append({'order': list(order), 'hits': hits, 'misses': misses,
                    'unknown': unknown})
    return out


def case_verdict(prediction, best_key):
    """Row, reflection and column verdicts are independent.

    A different column never fails the row verdict: each dimension is
    compared on its own, and the cell verdict is reported separately.
    """
    row, column, mirrored = best_key
    return {'row_hit': row == prediction['row'],
            'mirror_hit': mirrored == prediction['mirrored'],
            'column_hit': column == prediction['column'],
            'cell_hit': ([row, column] == prediction['cell']
                         and mirrored == prediction['mirrored']),
            'observed': [row, column, mirrored]}


def case_counts_as_independent(binding_source):
    """Only a code- or arrivals-proven binding counts as an independent run."""
    return not binding_source.startswith('inferred')


def run_cases(args):
    import subprocess
    import numpy as np
    from PIL import Image
    from save_reader import load_world
    from item_labels import load_item_labels
    from wear_appearance_report import open_paks, worn_table
    from wear_slots import load_wear_slots
    from wear_frame_order_probe import masked_ncc, top_peaks

    predictions_bytes = open(args.cases, 'rb').read()
    predictions_sha = hashlib.sha256(predictions_bytes).hexdigest()
    predictions_commit = subprocess.run(
        ['git', 'log', '--follow', '--format=%H', '--', args.cases],
        capture_output=True, text=True, cwd=ROOT).stdout.split()[-1:]
    doc = json.loads(predictions_bytes.decode('utf-8'))
    save_bytes = open(args.save, 'rb').read()
    world = load_world(save_bytes)[1]
    worn = worn_table(world, load_item_labels(), load_wear_slots())
    hand = [r['hand_slot'] for r in worn if r['hand_slot']]
    profile = hand[0] if hand else 'noweapon_thrw'
    action = 'rt_stay'
    cells, base = load_cells(open_paks()['wear'], worn, profile, action,
                            ACTIONS[action])
    base_x, base_y, support_dx, support_dy = base
    support = (base_x + support_dx, base_y + support_dy)
    kinds = [kind for kind, _s, _g, _x, _y in cells]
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
        lum, mask, origin, _stats = templates[key]
        x0 = max(0, P[0] - window)
        y0 = max(0, P[1] - window)
        win = frame_gray[y0:P[1] + window, x0:P[0] + window]
        ncc, valid, _n = masked_ncc(win, lum, mask)
        peaks = top_peaks(ncc, valid, count=2)
        if not peaks:
            return None
        peak = peaks[0]
        exact_x = P[0] + origin[0] - support[0] - x0
        exact_y = P[1] + origin[1] - support[1] - y0
        exact = (float(ncc[exact_y, exact_x])
                 if 0 <= exact_y < ncc.shape[0]
                 and 0 <= exact_x < ncc.shape[1]
                 and valid[exact_y, exact_x] else None)
        return {'key': list(key), 'score': peak['score'],
                'peak': [x0 + peak['x'], y0 + peak['y']],
                'no_shift_score': exact,
                'expected': expected_top_left(P, origin, support, key[2])}

    rows = []
    for case in doc['cases']:
        record = case['record']
        P = case['P_world_minus_camera']
        entry = {'id': case['id'], 'run': case['run'], 'png': case['png'],
                 'phase': case['phase'],
                 'binding_source': case['binding_source'],
                 'counts_as_independent_run': case_counts_as_independent(
                     case['binding_source']),
                 'heading': record['heading'], 'frame': record['frame'],
                 'action': record['action'],
                 'position': record['position'], 'camera': record['camera'],
                 'P_world_minus_camera': P,
                 'prediction': case['prediction']}
        if not os.path.exists(os.path.join(ROOT, case['png'])):
            entry['verdict'] = {'refused': 'png missing'}
            rows.append(entry)
            continue
        image = Image.open(os.path.join(ROOT, case['png']))
        gray = np.asarray(image.convert('L'), dtype=float)
        rgb = np.asarray(image.convert('RGB'))
        entry['png_sha256'] = hashlib.sha256(
            open(os.path.join(ROOT, case['png']), 'rb').read()).hexdigest()
        ranked = sorted((r for r in (score(gray, P, (row, column, mirrored),
                                          args.window)
                                    for row in range(5)
                                    for column in range(12)
                                    for mirrored in (False, True))
                         if r is not None),
                        key=lambda e: -e['score'])
        best = ranked[0]
        key = tuple(best['key'])
        shift = [best['peak'][0] - best['expected'][0],
                 best['peak'][1] - best['expected'][1]]
        rivals = {}
        for tag, pick in (
                ('other_row', lambda e: e['key'][2] == key[2]
                 and e['key'][1] == key[1] and e['key'][0] != key[0]),
                ('other_reflection', lambda e: e['key'][2] != key[2]
                 and e['key'][0] == key[0] and e['key'][1] == key[1]),
                ('other_column', lambda e: e['key'][2] == key[2]
                 and e['key'][0] == key[0] and e['key'][1] != key[1]),
                ('other_position', lambda e: abs(e['peak'][0] - best['peak'][0]) > 1
                 or abs(e['peak'][1] - best['peak'][1]) > 1)):
            candidates = [e for e in ranked if pick(e)]
            rivals[tag] = candidates[0] if candidates else None
        no_shift_ranked = sorted((e for e in ranked if e['no_shift_score']
                                  is not None),
                                 key=lambda e: -e['no_shift_score'])
        # independent pixel control on the best registration
        lum, mask, origin, _stats = templates[key]
        ox, oy = best['peak']
        halves = {}
        for label, keep in (('checker_a', lambda yy, xx: (yy + xx) % 2 == 0),
                            ('checker_b', lambda yy, xx: (yy + xx) % 2 == 1)):
            ys, xs = np.nonzero(mask)
            selected = [(yy, xx) for yy, xx in zip(ys.tolist(), xs.tolist())
                        if keep(yy + origin[1], xx + origin[0])]
            if len(selected) < 20:
                halves[label] = None
                continue
            values = np.array([gray[oy + yy, ox + xx] for yy, xx in selected])
            model = np.array([lum[yy, xx] for yy, xx in selected])
            halves[label] = (float(np.corrcoef(values, model)[0, 1])
                             if values.std() and model.std() else None)
        # colour probe at the BEST cell (not at the predicted one)
        probe = pair_probe(placed_cells(cells, key[0], key[1]), best['peak'],
                          rgb, support, CONTESTED, key[2], kinds,
                          NEIGHBOURHOOD)
        split_ok = all(entry_['check_misses'] == 0
                       for entry_ in probe['split_result'].values())
        entry.update({
            'png_sha256': entry['png_sha256'],
            'best': {'key': best['key'], 'score': best['score'],
                     'peak': best['peak'], 'shift': shift,
                     'no_shift_score_at_best_cell': best['no_shift_score']},
            'no_shift_ranking_top': no_shift_ranked[0]['key']
            if no_shift_ranked else None,
            'verdict': case_verdict(case['prediction'], best['key']),
            'refusals': {
                'score_below_0_99': best['score'] < 0.99,
                'shift_not_zero': shift != [0, 0]},
            'rivals': {tag: (e and {'key': e['key'], 'score': e['score']})
                       for tag, e in rivals.items()},
            'independent_pixel_control': halves,
            'colour': {
                'observed_at_contested':
                    probe['contested']['observed_rgb'],
                'covering': probe['contested']['covering'],
                'layer_classes': probe['contested']['layer_classes'],
                'single_coverage_pixels': probe['single_coverage_pixels'],
                'rule_levels': {ch: probe['rules'][ch]['levels']
                                for ch in probe['rules']},
                'rule_conflicts': {ch: probe['rules'][ch]['conflicts']
                                   for ch in probe['rules']},
                'split_misses': {ch: probe['split_result'][ch]['check_misses']
                                 for ch in probe['split_result']},
                'split_unknown': {ch: probe['split_result'][ch]['check_unknown']
                                  for ch in probe['split_result']},
                'per_channel_model_validated': split_ok,
                'note': 'channel model used only where the held-out split has '
                        'no misses; unknown levels are not interpolated'},
        })
        rows.append(entry)

    # heading spaces (movement756 samples) - stance formula applies to 0..7 only
    sample_doc = json.load(open(os.path.join(ROOT, 'runs',
                                            'movement756-repeated',
                                            'samples.json'), encoding='utf-8'))
    spaces = {}
    for row in sample_doc['samples']:
        movement = row['server']['movement']
        key = '%d,%d,%d' % (movement['action'], movement['animation'],
                           movement['tick_ms'])
        spaces.setdefault(key, {})
        spaces[key][str(movement['heading'])] = \
            spaces[key].get(str(movement['heading']), 0) + 1
    previous = json.load(open(os.path.join(
        ROOT, 'evidence', 'wear-arrival-registration-20261218.json'),
        encoding='utf-8'))
    previous_six = [
        {'run': 'movement756-repeated', 'frame': name,
         'cell': entry['best']['key'][:2],
         'mirrored': entry['best']['key'][2],
         'heading': entry['server']['heading'],
         'frame_number': entry['server']['frame'],
         'score': entry['best']['score']}
        for name, entry in previous['frames'].items()]
    previous_six += [
        {'run': 'movement757-route', 'frame': name,
         'cell': entry['best'][:2], 'mirrored': entry['best'][2],
         'heading': entry['heading'], 'frame_number': entry['server_frame'],
         'score': entry['score']}
        for name, entry in previous['control_run']['frames'].items()]
    # per-heading table: row and mirror confirmation, columns kept apart
    heading_table = {}
    for h in range(8):
        entries = [e for e in rows if 'best' in e and e['heading'] == h]
        heading_table[str(h)] = {
            'cases': [e['id'] for e in entries],
            'independent_runs': sum(1 for e in entries
                                    if e['counts_as_independent_run']),
            'rows': sorted({e['best']['key'][0] for e in entries}),
            'mirrors': sorted({e['best']['key'][2] for e in entries}),
            'row_and_mirror_agree': all(
                e['verdict']['row_hit'] and e['verdict']['mirror_hit']
                for e in entries),
            'columns': {e['id']: e['best']['key'][1] for e in entries},
            'column_rule_hits': sum(1 for e in entries
                                    if e['verdict']['column_hit']),
            'scores': {e['id']: round(e['best']['score'], 5) for e in entries},
            'predicted_row': min(h, 8 - h), 'predicted_mirrored': h > 4,
            'previous_six': [{'run': s['run'], 'frame': s['frame'],
                              'cell': s['cell'], 'mirrored': s['mirrored'],
                              'score': round(s['score'], 5)}
                             for s in previous_six if s['heading'] == h],
            'all_observations_row_and_mirror_agree': all(
                e['verdict']['row_hit'] and e['verdict']['mirror_hit']
                for e in entries) and all(
                s['cell'][0] == min(h, 8 - h) and s['mirrored'] == (h > 4)
                for s in previous_six if s['heading'] == h)}
    pair_2_6 = {
        'h2': [e['id'] for e in rows if 'best' in e and e['heading'] == 2],
        'h6': [e['id'] for e in rows if 'best' in e and e['heading'] == 6],
        'same_row_opposite_reflection': (
            all(e['best']['key'][0] == 2 for e in rows
                if 'best' in e and e['heading'] in (2, 6))
            and {e['best']['key'][2] for e in rows
                 if 'best' in e and e['heading'] == 2}
            == {False}
            and {e['best']['key'][2] for e in rows
                 if 'best' in e and e['heading'] == 6} == {True}),
        'note': 'the reflection is not a function of the row'}
    # HAD support vs the template bbox bottom centre
    support_vs_bbox = {}
    for name, key in (('return_r3c3_mirrored', (3, 3, True)),
                      ('final_r1c2_straight', (1, 2, False))):
        lum, mask, origin, _stats = templates[key]
        y0, x0 = origin[1], origin[0]
        h_, w_ = mask.shape
        support_vs_bbox[name] = {
            'bbox': [int(x0), int(y0), int(w_), int(h_)],
            'bbox_bottom_centre': [x0 + w_ / 2.0, y0 + h_],
            'had_support': list(support),
            'support_minus_bottom_centre': [support[0] - (x0 + w_ / 2.0),
                                            support[1] - (y0 + h_)]}
    report = {
        'title': 'Wear heading table from saved arrival frames',
        'heading_table': heading_table,
        'h2_vs_h6': pair_2_6,
        'support_vs_bbox_bottom_centre': support_vs_bbox,
        'column_summary': {
            'column_equals_frame_minus_1': sum(
                1 for e in rows if 'best' in e and e['verdict']['column_hit']),
            'column_equals_frame_instead': {
                e['id']: e['best']['key'][1] for e in rows
                if 'best' in e and not e['verdict']['column_hit']
                and e['best']['key'][1] == e['frame'] % 12},
            'first_discriminating_observation': 'inside iteration1131: '
                'frame 4 gives column 4 (west-south) and column 3 '
                '(nonsouthwest): the column is not a function of the frame '
                'alone across frames of one run',
            'no_timer_mechanism_claimed': 'the frame is read at settle time '
                'and the PNG at exposure; a display lag and a numbering '
                'offset are both compatible with both columns'},
        'no_shift_vs_window': {
            e['id']: {'windowed': round(e['best']['score'], 6),
                      'no_shift_at_best_cell':
                          round(e['best']['no_shift_score_at_best_cell'], 6)
                          if e['best']['no_shift_score_at_best_cell'] is not None
                          else None,
                      'no_shift_top_equals_windowed_top':
                          e['no_shift_ranking_top'] == e['best']['key']}
            for e in rows if 'best' in e},
        'date': '2026-12-18',
        'tool': 'tools/wear_arrival_registration.py --cases ...',
        'predictions': {'file': os.path.relpath(args.cases, ROOT),
                        'sha256': predictions_sha,
                        'commit': predictions_commit[0]
                        if predictions_commit else None,
                        'note': 'the predictions were committed before any '
                                'PNG was opened; this hash identifies the '
                                'fixed set'},
        'support': {'canvas': list(support),
                    'source': 'base HAD data field origin + (h1[6], h1[7])'},
        'heading_spaces': {
            'stance_formula_applies_to': 'action=0 rows, headings 0..7',
            'movement_space': 'action=4 rows carry 10..25; the port maps '
                              'walk->idle with ground_movement.py:697',
            'groups_in_movement756': spaces},
        'previous_six_control': previous_six,
        'cases': rows,
    }
    with open(args.cases_out, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=1)
        handle.write('\n')
    for entry in rows:
        print(entry['id'], entry['heading'], entry['frame'],
              entry.get('verdict'))
    print('out', os.path.relpath(args.cases_out, ROOT))


def field_census(rows):
    """The client entity field named direction vs the server frame/heading.

    The name does not make it a direction: the census reports what the
    values do (range, equality with the frame counter, lag when they differ)
    and leaves the mapping open.
    """
    total = len(rows)
    equal_frame = equal_heading = 0
    lag = {}
    ahead = 0
    mismatches = []
    values = set()
    headings = set()
    for index, row in enumerate(rows):
        entity = [e for e in row['entities'] if e['id'] == 1]
        if not entity:
            continue
        entity = entity[0]
        movement = row['server']['movement']
        field = entity['direction']
        frame = movement['frame']
        heading = movement['heading']
        values.add(field)
        headings.add(heading)
        equal_frame += field == frame
        equal_heading += field == heading
        if field != frame:
            delta = (frame - field) % 12
            lag[str(delta)] = lag.get(str(delta), 0) + 1
            ahead += (field - frame) % 12 < (frame - field) % 12
            mismatches.append({'sample': index, 'phase': row.get('phase'),
                               'field': field, 'frame': frame,
                               'heading': heading, 'lag_mod12': delta,
                               'action': movement['action'],
                               'animation': movement['animation']})
    by_heading = {}
    for entry in mismatches:
        by_heading.setdefault(str(entry['heading']), 0)
        by_heading[str(entry['heading'])] += 1
    return {'samples': total,
            'field_values': sorted(values),
            'heading_values': sorted(headings),
            'field_equals_frame': equal_frame,
            'field_equals_heading': equal_heading,
            'mismatches': len(mismatches),
            'lag_frame_minus_field_mod12': lag,
            'field_ahead_of_frame': ahead,
            'mismatch_by_heading': by_heading,
            'mismatch_samples': mismatches}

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
    parser.add_argument('--cases', default=None,
                        help='pre-registered predictions JSON: run the case mode')
    parser.add_argument('--cases-out', default=os.path.join(
        ROOT, 'evidence', 'wear-heading-table-20261218.json'))
    args = parser.parse_args(argv)
    if args.cases:
        run_cases(args)
        return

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

    bound, binding_problems = bind_arrivals(arrivals)
    positions = {'start': samples['samples'][0]['server']['position']}
    for name, _stem in CANONICAL_FRAMES:
        if name in bound:
            positions[name] = arrivals[bound[name]]['server']['position']
    sequence = ['start'] + [name for name in ('after-mid', 'return', 'final')
                            if name in positions]

    def leg_vector(name):
        if name not in sequence or sequence.index(name) == 0:
            return None
        index = sequence.index(name)
        before = positions.get(sequence[index - 1])
        now = positions.get(name)
        if before is None or now is None:
            return None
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
    probe_inputs = []
    for name, stem in CANONICAL_FRAMES:
        key = bound.get(name)
        if key is None:
            report['frames'][name] = {'unbound': True}
            continue
        record = arrivals[key]
        entity = [e for e in record['entities'] if e['id'] == 1][0]
        camera = record['camera_fields_9590'][:2]
        P = [entity['position'][0] - camera[0],
             entity['position'][1] - camera[1]]
        path = os.path.join(args.run, 'screenshots', stem + '.png')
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
            'json_key': key,
            'phase': record.get('phase'),
            'actor': record['server'].get('actor'),
            'actor_vtable': record['server'].get('vtable'),
            'client_object': entity.get('object'),
            'camera': camera,
            'cursor_world': record.get('cursor_world'),
            'clocks': {'t': record.get('t'),
                       'tick_ms': movement['tick_ms'],
                       'tick_clock': movement['tick_clock'],
                       'global_clock': movement['global_clock']},
            'criteria': {
                'entity_position_equals_server_position':
                    entity['position'] == record['server']['position'],
                'server_position_minus_cursor_world':
                    [record['server']['position'][i]
                     - record['cursor_world'][i] for i in (0, 1)]
                    if record.get('cursor_world') else None,
                'action_settled': movement['action'] == 0,
                'peak_equals_placement': shift == [0, 0],
                'column_equals_frame_minus_1':
                    column == column_from_frame(movement['frame']),
                'score_at_least_0_99': best['score'] >= 0.99,
                'runner_up_is_adjacent_column':
                    bool(others['other_column']
                         and abs(others['other_column']['key'][1]
                                 - column) == 1
                         and others['other_column']['score']
                         < best['score']),
                'runner_up_column': others['other_column']['key']
                if others['other_column'] else None,
                'runner_up_score': others['other_column']['score']
                if others['other_column'] else None,
                'overall_runner_up': {'key': ranked[1]['key'],
                                      'score': ranked[1]['score']}
                if len(ranked) > 1 else None,
            },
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
        probe_inputs.append({'run': os.path.basename(args.run), 'frame': name,
                             'json_key': key, 'key': best['key'],
                             'peak': best['peak'], 'P': P, 'png': path,
                             'score': best['score'],
                             'movement': {'heading': movement['heading'],
                                          'frame': movement['frame'],
                                          'direction': entity['direction']},
                             'column_from_frame':
                                 column_from_frame(movement['frame'])})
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

    # colour analysis at the RETURN registration (one coordinate system:
    # probe pixels are mapped back to the original canvas before any layer
    # lookup; see pair_probe)
    row, column, mirrored, best, placed, P, rgb, gray = order_canvas
    kinds = [kind for kind, _s, _g, _x, _y in cells]
    probe = pair_probe(placed, best['peak'], rgb, support, CONTESTED,
                       mirrored, kinds, NEIGHBOURHOOD)
    tables = probe['tables']
    rules = {channel: {'levels': entry['levels'],
                       'conflicts': entry['conflicts'],
                       'entries': {'%d' % k: v for k, v
                                   in sorted(entry['rule'].items())}}
             for channel, entry in probe['rules'].items()}
    observed_565 = probe['source565_observations']
    colours = {entry['layer']: entry['rgb565']
               for entry in probe['contested']['covering']}
    outcomes = permutation_outcomes(kinds, list(colours), colours)
    from training_wear import admissible_orders
    admissible = admissible_orders(kinds)
    admissible_outcomes = {}
    for order in admissible:
        top = top_layer_at(order, list(colours))
        admissible_outcomes.setdefault(top, []).append(order)
    orders = silhouette_orders(probe['multi_coverage_records'], kinds,
                               probe['rules'])
    clean_orders = [entry for entry in orders if entry['misses'] == 0]
    # which cells are order-ambiguous at all (the other contested cells)
    ambiguous_cells = []
    for r in range(5):
        for c in range(12):
            _asm, _rect, _bb = assemble_layers(placed_cells(cells, r, c))
            if _asm.status != 'EXACT':
                ambiguous_cells.append({'cell': [r, c],
                                        'ambiguous': len(_asm.ambiguous),
                                        'conditional': not (r == row
                                                            and c == column)})
    report['colour_model'] = {
        'registration': {'key': best['key'], 'peak': best['peak'],
                         'bbox_origin': best['bbox_origin'], 'P': P},
        'single_coverage_pixels': probe['single_coverage_pixels'],
        'skipped_pixels': probe['skipped'],
        'per_channel_calibration': rules,
        'diagnostics_all_single_coverage': {
            'red_64_to_48': tables['red'].get((64, 48)),
            'red_80_to_64': tables['red'].get((80, 64)),
            'green_76_to_88': tables['green'].get((76, 88)),
            'green_80_to_88': tables['green'].get((80, 88)),
            'green_76_present': any(source == 76
                                    for source, _out in tables['green']),
            'blue_80_to_80': tables['blue'].get((80, 80)),
            'source_565_80_80_80_pixels': sum(
                observed_565.get('80,80,80', {}).values()),
            'source_565_80_80_80_observed': observed_565.get('80,80,80', {}),
            'distinct_inputs': {channel: len({k[0] for k in tables[channel]})
                                for channel in tables},
            'conflicts': {channel: channel_rule(tables[channel])[1]
                          for channel in tables}},
        'pre_declared_split': {
            'rule': 'contested +-2 excluded; sorted canvas coordinates, '
                    'even index train, odd check',
            'result': probe['split_result']},
        'contested_point': {
            'canvas': probe['contested']['canvas'],
            'screen': probe['contested']['screen'],
            'covering': probe['contested']['covering'],
            'observed_rgb': probe['contested']['observed_rgb'],
            'neighbourhood_excluded': sorted(
                list(k) for k in probe['source565']
                if abs(k[0] - CONTESTED[0]) <= NEIGHBOURHOOD
                and abs(k[1] - CONTESTED[1]) <= NEIGHBOURHOOD),
            'exactly_two_opaque': probe['contested']['exactly_two_opaque'],
            'base_opaque': probe['contested']['base_opaque'],
            'layer_classes': probe['contested']['layer_classes'],
            'seen_by_preliminary_analysis': True},
        'whole_silhouette_orders': {
            'multi_coverage_pixels': len(probe['multi_coverage_records']),
            'orders': len(orders),
            'orders_without_miss': len(clean_orders),
            'best': sorted(orders, key=lambda e: (e['misses'], -e['hits']))[:6],
            'top_at_contested_by_order': {
                str(top): len([o for o in clean_orders
                               if top_layer_at(o['order'], list(colours)) == top])
                for top in colours},
            'boundary': 'one pixel is not a control of the composition; the '
                        'silhouette check only covers the multi-coverage '
                        'pixels whose levels are in the measured table'},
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
    report['frame_column_boundary'] = {
        'supported': 'column = server frame - 1 in every bound arrival of '
                     'both runs (6 frames, 5 distinct cells)',
        'not_distinguished': [
            'a display lag: the drawn sprite may be older than the frame read '
            'at settle time',
            'a numbering offset between the server frame counter and the '
            'sheet column'],
        'neighbour_columns': 'adjacent columns score lower, but that does '
                            'not exclude a lag or an offset: both predict the '
                            'same neighbour ordering',
        'pre_registration': 'NONE for these runs: they were opened before '
                            'this analysis. A fixed_before_checking_the_'
                            'control field inside the generated JSON is not '
                            'a pre-registration; a discriminating prediction '
                            'needs an unopened run and a separate artifact '
                            'committed before reading it',
        'what_would_distinguish': 'a run with frame 0 or a new heading '
                                  'whose PNG is opened only after the '
                                  'prediction is fixed',
    }
    control = {}
    control_binding = None
    if args.control_run and os.path.exists(os.path.join(args.control_run,
                                                       'arrivals.json')):
        control_arrivals = json.load(open(os.path.join(
            args.control_run, 'arrivals.json'), encoding='utf-8'))
        control_bound, control_binding = bind_arrivals(control_arrivals)
        for name, stem in CANONICAL_FRAMES:
            key = control_bound.get(name)
            if key is None:
                control[name] = {'unbound': True}
                continue
            record = control_arrivals[key]
            entity = [e for e in record['entities'] if e['id'] == 1][0]
            camera = record['camera_fields_9590'][:2]
            P = [entity['position'][0] - camera[0],
                 entity['position'][1] - camera[1]]
            path = os.path.join(args.control_run, 'screenshots', stem + '.png')
            if not os.path.exists(path):
                control[name] = {'unbound': 'png missing: ' + stem}
                continue
            gray = np.asarray(Image.open(path).convert('L'), dtype=float)
            ranked = sorted(
                (score(gray, P, (row, column, mirrored), args.window)
                 for row in range(5) for column in range(12)
                 for mirrored in (False, True)),
                key=lambda entry: -entry['score'])
            best = ranked[0]
            movement = record['server']['movement']
            shift = [best['peak'][0] - best['expected'][0],
                     best['peak'][1] - best['expected'][1]]
            control[name] = {
                'json_key': key, 'phase': record.get('phase'),
                'png': os.path.relpath(path, ROOT),
                'png_sha256': hashlib.sha256(
                    open(path, 'rb').read()).hexdigest(),
                'P_world_minus_camera': P,
                'actor': record['server'].get('actor'),
                'client_object': entity.get('object'),
                'entity_position': entity['position'],
                'server_position': record['server']['position'],
                'camera': camera,
                'clocks': {'t': record.get('t'),
                           'tick_ms': movement['tick_ms'],
                           'tick_clock': movement['tick_clock'],
                           'global_clock': movement['global_clock']},
                'best': best['key'], 'score': best['score'],
                'peak_minus_expected': shift,
                'column_from_frame': column_from_frame(movement['frame']),
                'server_frame': movement['frame'],
                'heading': movement['heading'],
                'client_direction': entity['direction'],
                'runner_up_column': ranked[1]['key'] if len(ranked) > 1 else None,
                'runner_up_score': ranked[1]['score'] if len(ranked) > 1 else None,
                'criteria': {
                    'peak_equals_placement': shift == [0, 0],
                    'column_equals_frame_minus_1':
                        best['key'][1] == column_from_frame(movement['frame']),
                    'score_at_least_0_99': best['score'] >= 0.99,
                    'runner_up_is_adjacent_column':
                        bool(len(ranked) > 1
                             and abs(ranked[1]['key'][1] - best['key'][1]) == 1
                             and ranked[1]['score'] < best['score']),
                },
            }
            probe_inputs.append({
                'run': os.path.basename(args.control_run), 'frame': name,
                'json_key': key, 'key': best['key'], 'peak': best['peak'],
                'P': P, 'png': path, 'score': best['score'],
                'movement': {'heading': movement['heading'],
                             'frame': movement['frame'],
                             'direction': entity['direction']},
                'column_from_frame': column_from_frame(movement['frame'])})
    report['control_run'] = {
        'path': os.path.relpath(args.control_run, ROOT)
        if args.control_run else None,
        'binding': control_binding,
        'label': 're-analysis after the binding fix (bound by the phase '
                 'field, never by the JSON key); not a blind control - the '
                 'corrected outcome was known in advance',
        'frames_bound': len(control_binding or {}),
        'frames': control}
    observations = [{'run': entry['run'], 'frame': entry['frame'],
                     'json_key': entry['json_key'],
                     'cell': list(entry['key'][:2]),
                     'mirrored': entry['key'][2],
                     'column': entry['key'][1],
                     'heading': entry['movement']['heading'],
                     'server_frame': entry['movement']['frame'],
                     'client_field_named_direction':
                         entry['movement']['direction'],
                     'column_from_frame': entry['column_from_frame'],
                     'score': entry['score']} for entry in probe_inputs]
    by_heading = {}
    by_field = {}
    for obs in observations:
        outcome = (obs['cell'][0], obs['mirrored'])
        by_heading.setdefault(obs['heading'], []).append(outcome)
        by_field.setdefault(obs['client_field_named_direction'],
                            []).append(outcome)
    heading_hypotheses = []
    for heading, claimed in ((1, (1, False)), (3, (3, False)), (5, (3, True))):
        seen = by_heading.get(heading, [])
        heading_hypotheses.append({
            'heading': heading, 'claimed_row_and_mirror': list(claimed),
            'observed': [list(s) for s in seen],
            'observations': len(seen),
            'holds': bool(seen) and all(s == claimed for s in seen)})
    field_hypotheses = [{'field_value': value,
                         'observed': [list(s) for s in seen],
                         'distinct_outcomes': len(set(seen)),
                         'contradicted': len(set(seen)) > 1}
                        for value, seen in sorted(by_field.items())]
    census_757 = json.load(open(os.path.join(args.control_run, 'samples.json'),
                                encoding='utf-8')) if args.control_run and \
        os.path.exists(os.path.join(args.control_run, 'samples.json')) else {}
    report['direction_boundary'] = {
        'observations': observations,
        'heading_hypotheses': heading_hypotheses,
        'field_hypotheses': field_hypotheses,
        'counterexamples_to_field': [entry for entry in field_hypotheses
                                     if entry['contradicted']],
        'untested_headings': sorted(set(range(12))
                                    - {obs['heading']
                                       for obs in observations}),
        'no_mapping_claimed': 'six frames with three heading values cannot '
                              'establish a heading -> row table; nothing is '
                              'filled for unobserved values',
    }
    report['client_field'] = {
        'source': "runs/movement-slot1-fields/observe.py: direction = "
                  "words[8] of the client entity record",
        'identity': {'server_actor': '0x104553f8',
                     'server_vtable': '0x1408e4a8',
                     'client_object': '0x10981fa0',
                     'note': 'the client entity object is a different pointer '
                             'from the server actor'},
        'census_756': field_census(samples['samples']),
        'census_757': field_census(census_757.get('samples') or []) if census_757 else None,
        'read_order': 'capture() reads the client entities first '
                      '(original_capture) and the server actor blob after, '
                      'so the frame can be one tick ahead of the field',
        'no_name_inference': 'the field is not called a direction here; '
                             'heading values exceed 11 (13, 15, 21), so '
                             'heading is not a 12-way direction either',
    }
    pair_frames = []
    for entry in probe_inputs:
        row_, column_, mirrored_ = entry['key']
        placed_ = placed_cells(cells, row_, column_)
        rgb_ = np.asarray(Image.open(entry['png']).convert('RGB'))
        pr = pair_probe(placed_, entry['peak'], rgb_, support, CONTESTED,
                        mirrored_, kinds, NEIGHBOURHOOD)
        order_entries = silhouette_orders(pr['multi_coverage_records'], kinds,
                                          pr['rules'])
        pair_frames.append({
            'run': entry['run'], 'frame': entry['frame'],
            'json_key': entry['json_key'],
            'cell': [row_, column_], 'mirrored': mirrored_,
            'observed_at_contested': pr['contested']['observed_rgb'],
            'covering': pr['contested']['covering'],
            'layer_classes': pr['contested']['layer_classes'],
            'single_coverage_pixels': pr['single_coverage_pixels'],
            'rule_levels': {ch: pr['rules'][ch]['levels']
                            for ch in pr['rules']},
            'rule_conflicts': {ch: pr['rules'][ch]['conflicts']
                               for ch in pr['rules']},
            'split_misses': {ch: pr['split_result'][ch]['check_misses']
                             for ch in pr['split_result']},
            'orders_without_miss': sum(1 for o in order_entries
                                       if o['misses'] == 0)})
    per_frame_outcome = {}
    for label, source in (('run', report['frames']), ('control', control)):
        for name, entry in source.items():
            if not entry or entry.get('unbound'):
                continue
            criteria = entry['criteria']
            per_frame_outcome['%s/%s' % (label, name)] = {
                key: criteria.get(key) for key in
                ('peak_equals_placement', 'column_equals_frame_minus_1',
                 'score_at_least_0_99', 'runner_up_is_adjacent_column')}
    report['original_prediction_outcomes'] = {
        'predictions': ['best column == server frame - 1',
                        'peak == P + bbox origin - support',
                        'best masked NCC >= 0.99',
                        'the nearest other column of the same row and '
                        'reflection is one column away at a lower score'],
        'per_frame': per_frame_outcome,
        'counts': {key: {'holds': sum(1 for v in per_frame_outcome.values()
                                      if v.get(key) is True),
                         'fails': sum(1 for v in per_frame_outcome.values()
                                      if v.get(key) is False),
                         'frames': len(per_frame_outcome)}
                   for key in ('peak_equals_placement',
                               'column_equals_frame_minus_1',
                               'score_at_least_0_99',
                               'runner_up_is_adjacent_column')},
        'note': 'these are the outcomes of the original predictions on the '
                'corrected binding; the fourth one is the only one that can '
                'fail (it does for one frame), and none of them is a blind '
                'control: the binding fix came from an independent review',
    }
    report['pair_frames'] = {
        'frames': len(pair_frames),
        'distinct_cells': len({(e['cell'][0], e['cell'][1], e['mirrored'])
                               for e in pair_frames}),
        'rows': pair_frames,
        'transfer_boundary': 'each frame has its own lighting table from its '
                             'own single coverage; a result at one pose does '
                             'not certify the sheet, the eight order-'
                             'ambiguous cells stay conditional, and one '
                             'pixel is not a control of the composition',
    }
    report['next_experiment'] = (
        'one run with a heading not yet observed or with frame 0; before its '
        'PNG is opened, commit a separate prediction artifact keyed by that '
        'run id (a field inside this generated JSON is not a pre-registration)')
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
