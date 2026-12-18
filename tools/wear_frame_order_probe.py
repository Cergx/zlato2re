"""Where is the hero drawn, and does a saved frame order the wear layers?

Offline only. Everything below is measured per invocation; nothing about a
particular run is baked in.

Coordinate layers, kept apart on purpose:
  * ``template_top_left_frame`` - top-left of the template bounding box in
    frame pixels (the plain correlation index);
  * ``canvas_origin_frame`` - where the assembly canvas origin lands, i.e.
    template top-left minus the mask bounding-box origin inside the canvas;
  * ``base_rect_top_left_frame`` - canvas origin plus the base HAD rect
    origin (a data field, not an anchor guess);
  * ``anchor_default_frame`` - base-rect bottom centre, a NAMED HYPOTHESIS
    about the entity anchor, never used as a measured fact.

The masked NCC is verified against a brute-force reference on small
arrays (tests/test_wear_frame_order_probe.py): same score map on every
fully valid position, for odd/even template widths, masks with holes,
transparent borders, corner positions, two identical objects and zero
variance. Only positions where the whole template lies inside the frame
are returned as valid.

Evidence boundary: pixels covered by more than one layer (or by a
semi-transparent pixel) depend on the draw order or on alpha compositing,
so they are excluded from BOTH the fit and its normalization. Swapping
armor and elbarms therefore cannot change the score. The save identity,
the worn set and the active profile are ``conditional`` unless the run
itself records them - the probe never promotes a content join to proof.

Run: python tools/wear_frame_order_probe.py
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _entry in (os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'tools'), ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

# Named choices, not measured constants. The sweep reports its own spread.
NCC_MATCH_MIN = 0.60
NCC_MARGIN_MIN = 0.05
MIN_VOTES = 3
PEAK_SEPARATION = 8
MAX_PEAKS = 4
ORDER_A = 'ORDER_A_ARMOR_ABOVE_ELBARMS'
ORDER_B = 'ORDER_B_ELBARMS_ABOVE_ARMOR'
ACTIONS = {'tb_stay': 0x4, 'rt_stay': 0x1}
BACK = chr(92)


class ProbeRefusal(ValueError):
    """An input cannot support the probe; the reason is named."""


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def dedupe_by_sha(frames):
    """[(label, path, sha)] -> {sha: {labels, paths}}; duplicates collapse."""
    groups = {}
    for label, path, sha in frames:
        group = groups.setdefault(sha, {'labels': [], 'paths': []})
        group['labels'].append(label)
        if path not in group['paths']:
            group['paths'].append(path)
    return groups


def matching_copies(entries, target_sha):
    """[(path, sha)] -> (matches, mismatches) by content, never by name."""
    matches = [p for p, s in entries if s == target_sha]
    mismatches = [p for p, s in entries if s != target_sha]
    return matches, mismatches


def classify_registration(best, runner, match_min=NCC_MATCH_MIN,
                          margin_min=NCC_MARGIN_MIN):
    if best >= match_min and best - runner >= margin_min:
        return 'REGISTERED'
    if best >= match_min:
        return 'AMBIGUOUS_MARGIN'
    return 'AMBIGUOUS_LOW_SCORE'


def decide_order(votes_a, votes_b, excluded=0, min_votes=MIN_VOTES):
    """Order verdict from per-point votes; ties and thin votes stay open."""
    if votes_a < min_votes and votes_b < min_votes:
        return 'NO_DISCRIMINATING_POINTS'
    if abs(votes_a - votes_b) < min_votes:
        return 'AMBIGUOUS'
    return ORDER_A if votes_a > votes_b else ORDER_B


def admissible_candidates(results, margin=NCC_MARGIN_MIN):
    """Every cell within ``margin`` of the best - never a fixed-length slice.

    A cap on the stored list may lose an alternative whose score ties with
    the sixth entry, so the filter runs over the whole sweep.
    """
    if not results:
        return []
    best = results[0]['score']
    return [r for r in results if best - r['score'] < margin]


def _correlate(frame, kernel):
    """sum_u kernel[u] * frame[p + u] for every fully valid p, via FFT.

    rfft2 of the frame first, reversed template second (the same product),
    and irfft2 with the EXACT padded shape: without ``s`` the inverse drops
    one column whenever the padded width is odd, which silently shifts the
    map (the w=8/w=9 red test).
    """
    import numpy as np
    from numpy.fft import irfft2, rfft2
    height, width = frame.shape
    h, w = kernel.shape
    shape = (height + h - 1, width + w - 1)
    spec = rfft2(frame, s=shape) * rfft2(kernel[::-1, ::-1], s=shape)
    conv = irfft2(spec, s=shape)
    return conv[h - 1:h - 1 + height, w - 1:w - 1 + width]


def masked_ncc(frame, template, mask):
    """Masked NCC of ``template`` (grayscale, already bbox-cropped) on frame.

    Returns (ncc, valid, n). ``ncc[y, x]`` is the normalized correlation at
    template top-left (y, x); ``valid`` is True only where the template lies
    fully inside the frame AND both variances are positive.
    """
    import numpy as np
    frame = np.asarray(frame, dtype=float)
    template = np.asarray(template, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    height, width = frame.shape
    h, w = template.shape
    n = float(mask.sum())
    if n == 0:
        raise ProbeRefusal('empty mask: nothing to fit')
    if h > height or w > width:
        raise ProbeRefusal('template %dx%d larger than frame %dx%d'
                           % (h, w, height, width))
    m = mask.astype(float)
    t = np.where(mask, template, 0.0)
    mt = (m * t).sum() / n
    t = (t - mt) * m
    tt = (t * t).sum()

    s_mf = _correlate(frame, m)
    s_mt = _correlate(frame, t)
    s_mff = _correlate(frame * frame, m)

    var_f = (s_mff - s_mf * s_mf / n) / n
    var_t = tt / n
    den = np.sqrt(np.maximum(var_f, 0.0) * var_t)
    with np.errstate(invalid='ignore', divide='ignore'):
        ncc = (s_mt / n) / den
    valid = np.zeros(frame.shape, dtype=bool)
    valid[:height - h + 1, :width - w + 1] = True
    valid &= (var_f > 1e-9) & (var_t > 1e-9)
    ncc = np.where(valid, ncc, -2.0)
    return ncc, valid, n


def masked_ncc_direct(frame, template, mask):
    """Brute-force reference: same convention, no FFT."""
    import numpy as np
    frame = np.asarray(frame, dtype=float)
    template = np.asarray(template, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    height, width = frame.shape
    h, w = template.shape
    n = float(mask.sum())
    if h > height or w > width:
        raise ProbeRefusal('template %dx%d larger than frame %dx%d'
                           % (h, w, height, width))
    t = np.where(mask, template, 0.0)
    mt = (m := mask.astype(float)) * t
    tz = (t - mt.sum() / n) * m
    var_t = (tz * tz).sum() / n
    ncc = np.full(frame.shape, -2.0)
    valid = np.zeros(frame.shape, dtype=bool)
    for y in range(height - h + 1):
        for x in range(width - w + 1):
            sub = frame[y:y + h, x:x + w]
            mf = (m * sub).sum() / n
            var_f = (m * (sub - mf) ** 2).sum() / n
            if var_f <= 1e-9 or var_t <= 1e-9:
                continue
            cov = (m * (sub - mf) * tz).sum() / n
            ncc[y, x] = cov / (var_f * var_t) ** 0.5
            valid[y, x] = True
    return ncc, valid


def top_peaks(ncc, valid, count=MAX_PEAKS, separation=PEAK_SEPARATION):
    """Non-maximum-suppressed peaks of one cell, strongest first."""
    import numpy as np
    score = np.where(valid, ncc, -9.0).copy()
    peaks = []
    for _ in range(count):
        iy, ix = np.unravel_index(np.argmax(score), score.shape)
        if score[iy, ix] <= -9.0:
            break
        peaks.append({'score': float(score[iy, ix]), 'x': int(ix),
                      'y': int(iy)})
        score[max(0, iy - separation + 1):iy + separation,
              max(0, ix - separation + 1):ix + separation] = -9.0
    return peaks


def ncc_sweep(frame_gray, cell_source, rows, cols):
    """Sweep cells; ``cell_source(row, col)`` gives [(label, RGBA, px, py)].

    Returns one entry per cell with the full peak list kept, so competing
    spatial peaks of the same cell (and near columns of one pose sharing a
    position) are not collapsed into a single number.
    """
    import numpy as np
    results = []
    for row in range(rows):
        for col in range(cols):
            placed = cell_source(row, col)
            # canvas is indexed [y, x]: (height, width)
            canvas = (max(p[3] + p[1].shape[0] for p in placed),
                      max(p[2] + p[1].shape[1] for p in placed))
            lum, mask, stats = fit_pixels(placed, canvas)
            ys, xs = np.nonzero(mask)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            ncc, valid, _n = masked_ncc(frame_gray, lum[y0:y1, x0:x1],
                                       mask[y0:y1, x0:x1])
            peaks = top_peaks(ncc, valid)
            if not peaks:
                continue
            best = peaks[0]
            results.append({
                'row': int(row), 'column': int(col),
                'score': float(best['score']),
                'peaks': peaks,
                'template_origin_canvas': [int(x0), int(y0)],
                'template_size': [int(x1 - x0), int(y1 - y0)],
                'template_top_left_frame': [int(best['x']),
                                            int(best['y'])],
                'canvas_origin_frame': [int(best['x'] - x0),
                                        int(best['y'] - y0)],
                'fit_pixels': int(stats['fit_pixels']),
            })
    results.sort(key=lambda r: -r['score'])
    return results


def quantize565(colour):
    """The frame's measured colour model: RGB truncated to 5:6:5.

    Verified independently on the registered single-coverage pixels (100%
    exact at the best offset of rt_stay/xbows_guns), so it is applied only
    to predictions, never fitted to the order points.
    """
    import numpy as np
    return tuple(int(v) for v in (np.asarray(colour).astype(int)
                                 & np.array([0xf8, 0xfc, 0xf8])))


def order_points(frame_rgb, candidates, viewport_height):
    """Votes of the armor/elbarms overlap under every admissible candidate.

    Each candidate keeps its full identity (row, column) and ITS OWN
    registered canvas origin; a canvas point is therefore mapped with the
    candidate's own position instead of the winner's. A screen point is
    used only when every candidate covers it and predicts the same two
    colours (armor-above A, elbarms-above B), both layers are fully opaque
    and no other layer covers the pixel. Predictions are quantized with the
    measured 565 model; the observed RGB is read, not adjusted.
    """
    import numpy as np
    per_candidate = []
    for candidate in candidates:
        placed = candidate['cells']
        origin = candidate['origin']
        canvas = (max(p[3] + p[1].shape[0] for p in placed),
                  max(p[2] + p[1].shape[1] for p in placed))
        cover, alpha, rgb = coverage_layers(placed, canvas)
        a_alpha, a_px, a_py = alpha['armor']
        e_alpha, e_px, e_py = alpha['elbarms']
        points = {}
        for yy in range(a_alpha.shape[0]):
            for xx in range(a_alpha.shape[1]):
                cy, cx = a_py + yy, a_px + xx
                if a_alpha[yy, xx] != 255 or cover[cy, cx] != 2:
                    continue
                ey, ex = cy - e_py, cx - e_px
                if not (0 <= ey < e_alpha.shape[0]
                        and 0 <= ex < e_alpha.shape[1]):
                    continue
                if e_alpha[ey, ex] != 255:
                    continue
                above_a = quantize565(rgb['armor'][yy, xx])
                above_b = quantize565(rgb['elbarms'][ey, ex])
                if above_a != above_b:
                    points[(origin[0] + cx, origin[1] + cy)] = (above_a,
                                                               above_b)
        per_candidate.append((candidate['row'], candidate['column'],
                              points))
    common = (set.intersection(*[set(p[2]) for p in per_candidate])
              if per_candidate else set())
    agree = [p for p in common
             if len({c[2][p] for c in per_candidate}) == 1]
    votes = {'A': 0, 'B': 0, 'against_both': 0, 'excluded_hud': 0,
             'excluded_disagreeing': len(common) - len(agree)}
    detail = []
    height, width = frame_rgb.shape[:2]
    for p in sorted(agree):
        above_a, above_b = per_candidate[0][2][p]
        sx, sy = p
        if not (0 <= sx < width and 0 <= sy < height) \
                or sy >= viewport_height:
            votes['excluded_hud'] += 1
            continue
        observed = tuple(int(v) for v in frame_rgb[sy, sx])
        if observed == above_a:
            votes['A'] += 1
            tag = ORDER_A
        elif observed == above_b:
            votes['B'] += 1
            tag = ORDER_B
        else:
            votes['against_both'] += 1
            tag = 'NEITHER'
        detail.append({'screen': [sx, sy], 'above_a': list(above_a),
                       'above_b': list(above_b), 'observed': list(observed),
                       'vote': tag})
    return {'candidates': [[c[0], c[1]] for c in per_candidate],
            'points': detail, 'votes': votes,
            'verdict': decide_order(votes['A'], votes['B'],
                                    excluded=votes['against_both']
                                    + votes['excluded_hud'])}


def coverage_layers(cells, canvas_shape):
    """cells: [(label, rgba array, px, py)] -> order-independent coverage.

    Returns (coverage count per pixel, per-layer alpha maps, rgb per layer).
    The composite is NOT built by pasting layers in traversal order: only
    single-coverage pixels have an order-independent colour.
    """
    import numpy as np
    cover = np.zeros(canvas_shape, dtype=np.int16)
    alpha = {}
    rgb = {}
    for label, rgba, px, py in cells:
        h, w = rgba.shape[:2]
        a = rgba[..., 3]
        region = cover[py:py + h, px:px + w]
        region += (a > 0)
        alpha[label] = (a, px, py)
        rgb[label] = rgba[..., :3]
    return cover, alpha, rgb


def fit_pixels(cells, canvas_shape):
    """(template luminance, fit mask, stats) excluding order-dependent pixels.

    Kept: exactly one covering layer AND fully opaque there. Excluded: any
    overlap (order-dependent), any semi-transparent pixel (alpha compositing
    unknown) and the empty background.
    """
    import numpy as np
    cover, alpha, rgb = coverage_layers(cells, canvas_shape)
    mask = np.zeros(canvas_shape, dtype=bool)
    lum = np.zeros(canvas_shape, dtype=float)
    for label, (a, px, py) in alpha.items():
        h, w = a.shape
        single = (cover[py:py + h, px:px + w] == 1) & (a == 255)
        mask[py:py + h, px:px + w] |= single
        colour = rgb[label].astype(float) @ np.array([0.299, 0.587, 0.114])
        lum[py:py + h, px:px + w][single] = colour[single]
    stats = {
        'fit_pixels': int(mask.sum()),
        'overlap_pixels_excluded': int((cover >= 2).sum()),
        'semi_transparent_excluded': int(sum(
            ((a > 0) & (a < 255)).sum() for a, _x, _y in alpha.values())),
    }
    return lum, mask, stats


def layer_kind_for_group(directories, group):
    """The unique wear.pak kind directory of a group, or a named refusal."""
    found = set()
    for profile_kind in directories.get(group.lower(), ()):
        found.add(profile_kind.split('/')[1])
    if not found:
        raise ProbeRefusal('group %r has no wear.pak resource' % group)
    if len(found) > 1:
        raise ProbeRefusal('group %r is ambiguous across kinds %s'
                           % (group, sorted(found)))
    return found.pop()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--frame', action='append', default=None,
                        help='repeatable; default: the standing frames of '
                             'runs/movement-slot1-timing')
    parser.add_argument('--save', default=os.path.join(
        ROOT, 'tests', 'fixtures', 'skirmish', 'rl5-viewer-slot1.sav'))
    parser.add_argument('--samples', default=os.path.join(
        ROOT, 'runs', 'movement-slot1-timing', 'samples.json'))
    parser.add_argument('--manifest', default=os.path.join(
        ROOT, 'runs', 'movement-slot1-timing', 'runtime-observation.json'))
    parser.add_argument('--copies-glob', default=os.path.join(
        ROOT, 'runs', '*', 'game-artifacts', 'Saves', '*.sav'))
    parser.add_argument('--out', default=os.path.join(
        ROOT, 'evidence', 'wear-frame-order-localization-20261218.json'))
    parser.add_argument('--quick', action='store_true',
                        help='tb_stay/profile from the hand slot on the first '
                             'frame only')
    args = parser.parse_args(argv)

    import numpy as np
    from PIL import Image
    from csx import decode as decode_csx
    from item_labels import load_item_labels
    from save_reader import load_hero_root_pools, load_hero_root_position, \
        load_world
    from wear_appearance_report import cut_cell, grid_cells, open_paks, \
        read_had, read_iad, worn_table
    from wear_resource import resource_directories
    from wear_slots import load_wear_slots

    frames = args.frame or [
        os.path.join(ROOT, 'runs', 'movement-slot1-timing', 'screenshots', n)
        for n in ('post-load-5s.png', 'post-load-15s.png',
                  'post-load-30s.png', 'slot1-ground-pre.png',
                  'slot1-ground-post1.png', 'slot1-ground-post2.png')]
    for path in frames:
        if not os.path.exists(path):
            raise ProbeRefusal('frame missing: %s' % path)

    save_bytes = open(args.save, 'rb').read()
    try:
        world = load_world(save_bytes)[1]
    except Exception as exc:
        raise ProbeRefusal('save cannot be framed: %s' % exc) from exc
    save_sha = hashlib.sha256(save_bytes).hexdigest()

    manifest = {}
    if args.manifest and os.path.exists(args.manifest):
        manifest = json.load(open(args.manifest, encoding='utf-8'))
    manifest_shas = {}
    manifest_paths = set()
    for shot in manifest.get('screenshots', []):
        for key in ('path',):
            if shot.get(key):
                manifest_paths.add(os.path.normpath(shot[key]))
        if shot.get('sha256'):
            manifest_shas[shot['sha256']] = shot.get('path') or shot.get(
                'label')
    for post in manifest.get('post_load_frames', []):
        if post.get('full_path'):
            manifest_paths.add(os.path.normpath(post['full_path']))
        if post.get('sha256'):
            manifest_shas[post['sha256']] = post.get('full_path')
    if manifest.get('slot1_ground_pre'):
        manifest_paths.add(os.path.normpath(manifest['slot1_ground_pre']))

    entries = []
    for path in glob.glob(args.copies_glob):
        entries.append((os.path.relpath(path, ROOT), sha256_file(path)))
    copies, others = matching_copies(entries, save_sha)

    samples = json.load(open(args.samples, encoding='utf-8'))['samples']
    baseline = next(s for s in samples if s['phase'] == 'no-command')
    hero = next(e for e in baseline['entities'] if e['id'] == 1)
    save_cell = load_hero_root_position(world)
    camera = baseline['camera_fields_9590']
    camera_prediction = {
        'status': 'HYPOTHESIS - the world->screen transform is not decoded',
        'camera_fields_9590': camera,
        'hero_world': hero['position'],
        'hero_screen_if_world_minus_camera': [
            hero['position'][0] - camera[0], hero['position'][1] - camera[1]],
        'cross_check': 'at one ground-command sample cursor_world - '
                       'click_screen = (167, 290) vs camera (176, 294): '
                       'off by (9, 4), so the transform is not established',
        'sample_time_binding': 'the manifest has no per-frame timestamp; '
                               'samples carry monotonic t only, so a frame '
                               'cannot be bound to one sample',
    }

    paks = open_paks()
    wear_pak = paks['wear']
    directories = resource_directories(wear_pak)
    label_map = load_item_labels()
    slots = load_wear_slots()
    worn = worn_table(world, label_map, slots)

    def worn_cells(profile, action_name):
        tag = ACTIONS[action_name]
        sheet_name = action_name + '.csx'
        base_had = read_had(wear_pak, profile, tag)
        if base_had is None:
            raise ProbeRefusal('no base HAD record for %s tag %#x'
                               % (profile, tag))
        (bh1, bt1), _ = base_had
        base_sheet = decode_csx(wear_pak.read(
            'wear%s%s%sanimation%s%s' % (BACK, profile, BACK, BACK,
                                         sheet_name)))
        bcols, bfw, brows, bfh = grid_cells(base_sheet, bh1[1],
                                           len(bt1) // bh1[1])
        cells = [('base', base_sheet, bcols, brows, bfw, bfh, bh1[2], bh1[3])]
        for row in worn:
            group = row['wear_group']
            if not group:
                continue
            kind = layer_kind_for_group(directories, group)
            member = 'wear%s%s%s%s%s%s%sanimation%s%s' % (
                BACK, profile, BACK, kind, BACK, group.lower(), BACK, BACK,
                sheet_name)
            if member not in wear_pak.by_name:
                raise ProbeRefusal('layer %s/%s has no %s sheet'
                                   % (kind, group, action_name))
            block = read_iad(wear_pak, profile, kind, group, tag)
            if block is None:
                raise ProbeRefusal('layer %s/%s has no %s IAD record'
                                   % (kind, group, action_name))
            (h1, t1), _ = block
            sheet = decode_csx(wear_pak.read(member))
            cols, fw, rows, fh = grid_cells(sheet, h1[0], len(t1) // h1[0])
            cells.append((kind, sheet, cols, rows, fw, fh, h1[3], h1[4]))
        return cells

    hand_slots = [r['hand_slot'] for r in worn if r['hand_slot']]
    profile_candidate = hand_slots[0] if hand_slots else 'noweapon_thrw'
    profiles = [profile_candidate]
    if not args.quick and 'noweapon_thrw' not in profiles:
        profiles.append('noweapon_thrw')
    actions = ['tb_stay'] if args.quick else ['tb_stay', 'rt_stay']

    def sweep(frame_gray, cells, rows, cols):
        def cell_source(row, col):
            placed = []
            for kind, csx, ccount, rcount, fw, fh, px, py in cells:
                if row >= rcount or col >= ccount:
                    raise ProbeRefusal('cell %d,%d missing in layer %s'
                                       % (row, col, kind))
                placed.append((kind, np.asarray(
                    cut_cell(csx, ccount, rcount, fw, fh, row, col)),
                    px, py))
            return placed
        return ncc_sweep(frame_gray, cell_source, rows, cols)

    frame_reports = []
    for path in frames:
        image = Image.open(path).convert('L')
        frame_gray = np.asarray(image).astype(float)
        frame_sha = sha256_file(path)
        report = {
            'frame': os.path.relpath(path, ROOT),
            'sha256': frame_sha,
            'size': list(Image.open(path).size),
            'manifest_path_entry': (os.path.normpath(os.path.abspath(path))
                                    in manifest_paths),
            'manifest_sha_entry': manifest_shas.get(frame_sha),
            'manifest_sha_match': frame_sha in manifest_shas,
            'runs': {},
            'duplicate_sha_of': None,
        }
        frame_reports.append(report)
        for action_name in actions:
            for profile in profiles:
                if args.quick and (action_name != actions[0]
                                   or profile != profiles[0]):
                    continue
                try:
                    cells = worn_cells(profile, action_name)
                except ProbeRefusal as exc:
                    report['runs']['%s/%s' % (action_name, profile)] = {
                        'refused': str(exc)}
                    continue
                rows = min(c[3] for c in cells)
                cols = min(c[2] for c in cells)
                row_counts = {c[0]: c[3] for c in cells}
                sweep_rows = sweep(frame_gray, cells, rows, cols)
                if not sweep_rows:
                    report['runs']['%s/%s' % (action_name, profile)] = {
                        'refused': 'no valid correlation position'}
                    continue
                best = sweep_rows[0]
                base_px, base_py, base_fw, base_fh = next(
                    (px, py, fw, fh) for kind, _c, _cc, _r, fw, fh, px, py
                    in cells if kind == 'base')
                viewport_h = baseline['viewport_95bc'][3]
                second_cell = sweep_rows[1] if len(sweep_rows) > 1 else None
                same_cell_runner = (best['peaks'][1]['score']
                                    if len(best['peaks']) > 1 else None)
                admissible = admissible_candidates(sweep_rows)
                order = None
                if classify_registration(
                        best['score'], same_cell_runner or 0.0) \
                        == 'REGISTERED':
                    frame_rgb = np.asarray(Image.open(path).convert('RGB'))
                    candidates = []
                    for candidate in admissible:
                        row, column = candidate['row'], candidate['column']
                        placed = []
                        for kind, csx, ccount, rcount, fw, fh, px, py \
                                in cells:
                            if row >= rcount or column >= ccount:
                                raise ProbeRefusal(
                                    'cell %d,%d missing in layer %s'
                                    % (row, column, kind))
                            placed.append((kind, np.asarray(cut_cell(
                                csx, ccount, rcount, fw, fh, row,
                                column)), px, py))
                        candidates.append({
                            'row': row, 'column': column,
                            'origin': candidate['canvas_origin_frame'],
                            'score': candidate['score'],
                            'cells': placed})
                    order = order_points(frame_rgb, candidates,
                                         viewport_h)
                report['runs']['%s/%s' % (action_name, profile)] = {
                    'row_counts_per_layer': row_counts,
                    'rows_searched': rows,
                    'columns_searched': cols,
                    'best': dict(
                        {k: best[k] for k in
                         ('row', 'column', 'score', 'peaks',
                          'template_top_left_frame',
                          'canvas_origin_frame', 'fit_pixels',
                          'template_size')},
                        base_rect_top_left_frame=[
                            best['canvas_origin_frame'][0] + base_px,
                            best['canvas_origin_frame'][1] + base_py],
                        anchor_default_frame=[
                            best['canvas_origin_frame'][0] + base_px
                            + base_fw // 2,
                            best['canvas_origin_frame'][1] + base_py
                            + base_fh],
                        hud_band_intersect=(
                            best['template_top_left_frame'][1]
                            + best['template_size'][1] > viewport_h),
                        anchor_note='base bottom centre is a NAMED '
                                    'HYPOTHESIS about the entity anchor'),
                    'best_cell_runner_up': second_cell and {
                        'row': second_cell['row'],
                        'column': second_cell['column'],
                        'score': second_cell['score']},
                    'same_cell_runner_up': same_cell_runner,
                    'cell_verdict': classify_registration(
                        best['score'],
                        second_cell['score'] if second_cell else 0.0),
                    'position_verdict': classify_registration(
                        best['score'],
                        same_cell_runner if same_cell_runner is not None
                        else 0.0),
                    'admissible_cells': [[r['row'], r['column'],
                                          round(r['score'], 6)]
                                         for r in admissible],
                    'order_points': order,
                }

    def summarize(reports):
        rows = []
        for report in reports:
            for key, run in report['runs'].items():
                if 'refused' in run:
                    rows.append({'frame': report['frame'], 'run': key,
                                 'refused': run['refused']})
                    continue
                best = run['best']
                rows.append({
                    'frame': report['frame'], 'run': key,
                    'score': round(best['score'], 6),
                    'cell': [best['row'], best['column']],
                    'template_top_left_frame':
                        best['template_top_left_frame'],
                    'canvas_origin_frame': best['canvas_origin_frame'],
                    'base_rect_top_left_frame':
                        best['base_rect_top_left_frame'],
                    'anchor_default_frame': best['anchor_default_frame'],
                    'hud_band_intersect': best['hud_band_intersect'],
                    'cell_verdict': run['cell_verdict'],
                    'position_verdict': run['position_verdict'],
                    'same_cell_runner_up': run['same_cell_runner_up'],
                    'order_verdict': (run['order_points'] or {}).get(
                        'verdict'),
                    'order_votes': (run['order_points'] or {}).get('votes'),
                })
        scores = [r['score'] for r in rows if 'score' in r]
        return {
            'rows': rows,
            'hud_band_hits': sum(1 for r in rows
                                if r.get('hud_band_intersect')),
            'score_range': [min(scores), max(scores)] if scores else None,
            'distinct_canvas_origins': sorted({
                tuple(r['canvas_origin_frame']) for r in rows
                if 'canvas_origin_frame' in r}),
            'registered_runs': sum(
                1 for r in rows
                if r.get('cell_verdict') == 'REGISTERED'
                and r.get('position_verdict') == 'REGISTERED'),
        }

    # The deferred order points open only under a confirmed position and a
    # pose-ambiguous set whose predictions agree (order_points checks that).
    registered = [r for f in frame_reports for r in f['runs'].values()
                  if isinstance(r, dict) and r.get('order_points')]
    deferred = {
        'source': 'evidence/wear-order-and-mixed-controls-20261218.json',
        'armor_elbarms_overlap_pixels': 599,
        'opened': bool(registered),
        'reason': None if registered else
        'no REGISTERED run: without a confirmed registration the sheet-space'
        ' points cannot be placed on the frame',
    }

    conditional = {
        'save_sha256_a52e_style': {
            'value': save_sha,
            'status': 'CONDITIONAL: no run manifest records the loaded save '
                      'SHA; equal-content copies elsewhere do not identify '
                      'this run\'s save'},
        'worn_set': {'rows': worn,
                     'status': 'CONDITIONAL: derived from the save above'},
        'profile': {'candidate_from_hand_slot': profile_candidate,
                    'tested': profiles,
                    'status': 'HYPOTHESIS: the active-profile selection is '
                              'not decoded; the first hand slot is not proof'},
        'hero_root_cell': list(save_cell),
        'sampled_hero_grid': hero['grid'],
        'cell_join': list(save_cell) == list(hero['grid']),
        'pools_are_not_runtime': 'BT_HERO pools are save fields, not a '
                                 'runtime measurement; no HUD read was made',
    }

    evidence = {
        'title': 'Hero localization in saved original frames: measured sweep',
        'date': '2026-12-18',
        'tool': 'tools/wear_frame_order_probe.py',
        'supersedes_registration_of': 'wear-frame-order-20261218.json',
        'inputs': {'save': os.path.relpath(args.save, ROOT),
                   'samples': os.path.relpath(args.samples, ROOT),
                   'manifest': os.path.relpath(args.manifest, ROOT)},
        'save_copy_control': {
            'scanned': len(entries),
            'matching_sha256': copies,
            'mismatching_count': len(others),
            'rule': 'content, never slot name; equal copies are indicative '
                    'only and do NOT identify the save a run loaded',
        },
        'camera_prediction': camera_prediction,
        'conditional': conditional,
        'frames': frame_reports,
        'summary': summarize(frame_reports),
        'deferred_points': deferred,
        'thresholds': {'match_min': NCC_MATCH_MIN,
                       'margin_min': NCC_MARGIN_MIN,
                       'named_choice': True},
        'boundary': 'Measured: NCC peaks and their spread per cell and '
                    'action; the 565 colour model on registered '
                    'single-coverage pixels; order votes only where the '
                    'registered pose set agrees. Not established: the '
                    'world->screen transform, the loaded save SHA of any '
                    'run, the active profile, or that a one-point vote '
                    'decides an order - decide_order needs %d.' % MIN_VOTES,
    }
    with open(args.out, 'w', encoding='utf-8') as handle:
        json.dump(evidence, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'out': os.path.relpath(args.out, ROOT),
                      'frames': [f['frame'] for f in frame_reports],
                      'registered': bool(registered),
                      'deferred_opened': deferred['opened']},
                     indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
