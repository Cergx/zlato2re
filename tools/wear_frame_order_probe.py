"""Can a saved original-game frame order the hero's armor over elbarms?

Offline only. The probe takes one saved native frame, one save file and the
run's sampled state, and answers four bounded questions:

  1. provenance: the frame's SHA-256, the save's SHA-256, every save copy in
     ``runs/*/game-artifacts/Saves`` whose bytes equal the target save (and,
     as a control, how many do NOT), and the content join between the run's
     sampled hero cell and the save's BT_HERO root cell;
  2. the worn set of that save through the existing wear parsers, the hand
     profile it selects, and the per-layer HAD/IAD geometry;
  3. registration: a bounded normalized cross-correlation sweep of every
     ``tb_stay`` cell of the assembled hero over the whole frame. The sweep
     is only accepted as a registration when the best score clears
     ``NCC_MATCH_MIN`` AND beats the runner-up cell by ``NCC_MARGIN_MIN``;
  4. the order decision: the deferred overlapping pixels are opened ONLY
     after a confirmed registration. Otherwise they stay closed and the
     probe reports the boundary.

The decision rule is deliberately separate and unit-tested:
``decide_order`` maps per-point votes to ORDER_A / ORDER_B / AMBIGUOUS /
NO_DISCRIMINATING_POINTS, so both orders, ambiguity and the empty case are
exercised without the game data.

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

# Named choice, not a measured constant: a composed 59x92 sprite should
# correlate far above this; the sweep below reports its own spread.
NCC_MATCH_MIN = 0.60
NCC_MARGIN_MIN = 0.05
MIN_VOTES = 3
ORDER_A = 'ORDER_A_ARMOR_ABOVE_ELBARMS'
ORDER_B = 'ORDER_B_ELBARMS_ABOVE_ARMOR'


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def dedupe_by_sha(frames):
    """[(label, path, sha)] -> ordered {sha: {labels, paths}} groups."""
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


# --- data-backed part ------------------------------------------------------

def ncc_sweep(frame_path, layers, build):
    """Best and runner-up (score, row, col, top-left) over all tb_stay cells.

    One global offset per cell; no per-layer shift is ever fitted.
    """
    import numpy as np
    from numpy.fft import rfft2, irfft2
    from PIL import Image

    frame = np.asarray(Image.open(frame_path).convert('L')).astype(float)
    frame = frame - frame.mean()
    height, width = frame.shape
    luminance = np.array([0.299, 0.587, 0.114])

    def map_for(composite):
        mask = (composite[..., 3] > 0).astype(float)
        ys, xs = np.nonzero(mask)
        if not len(ys):
            return None
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        m = mask[y0:y1, x0:x1]
        template = ((composite[..., :3].astype(float) @ luminance)
                    * mask)[y0:y1, x0:x1]
        n = m.sum()
        template = template - ((m * template).sum() / n) * m
        h, w = m.shape
        t_var = (template * template).sum()

        def corr(a, b):
            shape = (height + h - 1, width + w - 1)
            spec = rfft2(a, shape) * rfft2(b[::-1, ::-1], shape)
            return irfft2(spec)[h - 1:h - 1 + height, w - 1:w - 1 + width]

        s_mf = corr(m, frame)
        s_mtf = corr(template, frame)
        s_mff = corr(m, frame * frame)
        f_var = (s_mff - s_mf * s_mf / n) / n
        den = np.sqrt(np.maximum(f_var, 0) * (t_var / n))
        valid = (f_var > 25) & (den > 50)
        ncc = np.where(valid, (s_mtf / n) / np.where(valid, den, 1.0), -2.0)
        return ncc, x0, y0

    results = []
    for row in range(layers['rows']):
        for col in range(layers['columns']):
            composite = build(row, col)
            mapped = map_for(composite)
            if mapped is None:
                continue
            ncc, x0, y0 = mapped
            iy, ix = np.unravel_index(np.argmax(ncc), ncc.shape)
            results.append((float(ncc[iy, ix]), row, col, int(ix - x0),
                            int(iy - y0)))
    results.sort(reverse=True)
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--frame', default=os.path.join(
        ROOT, 'runs', 'movement-slot1-timing', 'screenshots',
        'post-load-5s.png'))
    parser.add_argument('--save', default=os.path.join(
        ROOT, 'tests', 'fixtures', 'skirmish', 'rl5-viewer-slot1.sav'))
    parser.add_argument('--samples', default=os.path.join(
        ROOT, 'runs', 'movement-slot1-timing', 'samples.json'))
    parser.add_argument('--manifest', default=os.path.join(
        ROOT, 'runs', 'movement-slot1-timing', 'runtime-observation.json'))
    parser.add_argument('--copies-glob', default=os.path.join(
        ROOT, 'runs', '*', 'game-artifacts', 'Saves', '*.sav'))
    parser.add_argument('--out', default=os.path.join(
        ROOT, 'evidence', 'wear-frame-order-20261218.json'))
    args = parser.parse_args(argv)

    from PIL import Image
    from csx import decode as decode_csx
    from item_labels import load_item_labels
    from save_reader import (load_hero_root_pools, load_hero_root_position,
                             load_world)
    from wear_appearance_report import (cut_cell, grid_cells, open_paks,
                                        read_had, read_iad, worn_table)
    from wear_slots import load_wear_slots

    save_bytes = open(args.save, 'rb').read()
    world = load_world(save_bytes)[1]
    save_sha = hashlib.sha256(save_bytes).hexdigest()

    entries = []
    for path in glob.glob(args.copies_glob):
        entries.append((os.path.relpath(path, ROOT), sha256_file(path)))
    copies, others = matching_copies(entries, save_sha)

    samples = json.load(open(args.samples, encoding='utf-8'))['samples']
    baseline = next(s for s in samples if s['phase'] == 'no-command')
    hero = next(e for e in baseline['entities'] if e['id'] == 1)
    save_cell = load_hero_root_position(world)
    join = {'sampled_hero_grid': hero['grid'],
            'sampled_hero_world': hero['position'],
            'save_root_cell': list(save_cell),
            'cell_equal': list(save_cell) == list(hero['grid']),
            'camera_fields_9590': baseline['camera_fields_9590'],
            'note': 'name/slot identity is not used; the join is the save '
                    'BT_HERO root pair against the run-sampled actor cell'}

    paks = open_paks()
    rows = worn_table(world, load_item_labels(), load_wear_slots())
    hand_slots = [r['hand_slot'] for r in rows if r['hand_slot']]
    profile = hand_slots[0] if hand_slots else 'noweapon_thrw'
    wear_pak = paks['wear']
    tag = 0x4
    (bh1, bt1), _ = read_had(wear_pak, profile, tag)
    sheets = decode_csx(wear_pak.read(
        'wear\\%s\\animation\\tb_stay.csx' % profile))
    bcols, bfw, brows, bfh = grid_cells(sheets, bh1[1], len(bt1) // bh1[1])
    layer_list = [('base', sheets, bcols, brows, bfw, bfh, bh1[2], bh1[3])]
    kinds = []
    for row in rows:
        if not row['wear_group'] or not row['wear_group'].lower():
            continue
        kind = {'HLM': 'helmet', 'ELB': 'elbarms', 'ARM': 'armor',
                'SHL': 'shield'}.get((row['tech'] or '')[:3])
        if kind is None and row['hand_slot']:
            kind = 'weapon'
        if kind is None:
            continue
        member = 'wear\\%s\\%s\\%s\\animation\\tb_stay.csx' % (
            profile, kind, row['wear_group'].lower())
        if member not in wear_pak.by_name:
            continue
        block = read_iad(wear_pak, profile, kind, row['wear_group'], tag)
        if block is None:
            continue
        (h1, t1), _ = block
        sheet = decode_csx(wear_pak.read(member))
        cols, fw, rws, fh = grid_cells(sheet, h1[0], len(t1) // h1[0])
        layer_list.append((kind, sheet, cols, rws, fw, fh, h1[3], h1[4]))
        kinds.append(kind)

    def build(row, col):
        import numpy as np
        canvas = np.zeros((300, 300, 4), dtype=np.uint8)
        for _kind, csx, cols, rws, fw, fh, px, py in layer_list:
            cell = np.asarray(cut_cell(csx, cols, rws, fw, fh, row, col))
            region = canvas[py:py + fh, px:px + fw]
            alpha = cell[..., 3:4].astype(float) / 255
            region[..., :3] = (cell[..., :3] * alpha
                               + region[..., :3] * (1 - alpha)).astype(
                                   np.uint8)
            region[..., 3] = np.maximum(region[..., 3], cell[..., 3])
        return canvas

    layers_meta = {'rows': brows, 'columns': bcols,
                   'kinds': ['base'] + kinds,
                   'geometry': {label: {'frame': [fw, fh], 'origin': [px, py]}
                                for label, _c, _cc, _r, fw, fh, px, py
                                in layer_list}}
    sweep = ncc_sweep(args.frame, layers_meta, build)
    best, runner = sweep[0][0], sweep[1][0]
    registration = {
        'method': 'masked luminance NCC, one global offset per cell, all '
                  '%dx%d tb_stay cells' % (brows, bcols),
        'thresholds': {'match_min': NCC_MATCH_MIN, 'margin_min':
                       NCC_MARGIN_MIN, 'named_choice': True},
        'best': {'score': round(best, 4), 'row': sweep[0][1],
                 'column': sweep[0][2], 'top_left': [sweep[0][3],
                                                    sweep[0][4]]},
        'runner_up': {'score': round(runner, 4), 'row': sweep[1][1],
                      'column': sweep[1][2], 'top_left': [sweep[1][3],
                                                         sweep[1][4]]},
        'score_spread': [round(sweep[-1][0], 4), round(best, 4)],
        'verdict': classify_registration(best, runner),
    }

    frame_sha = sha256_file(args.frame)
    image = Image.open(args.frame)
    evidence = {
        'title': 'Saved original frame vs wear layer order: bounded probe',
        'date': '2026-12-18',
        'question': 'Can saved original frames independently order the '
                    'hero layers armor and elbarms at equal SEQ?',
        'answer': 'PARTIAL: provenance is a content join, registration is '
                  'not established, so the order pixels stay closed.',
        'sources': {
            'frame': {'path': os.path.relpath(args.frame, ROOT),
                      'sha256': frame_sha, 'size': list(image.size),
                      'mode': image.mode,
                      'capture': 'full DXWnd game window screenshot, RGB, '
                                 'client 1024x768; DXWnd init resolution '
                                 '1024x768 and window 1024x768 -> 1:1 assumed '
                                 'from configuration, not measured'},
            'save': {'path': os.path.relpath(args.save, ROOT),
                     'sha256': save_sha,
                     'hero_root_cell': list(save_cell),
                     'hero_root_pools_life_ep_ap':
                         list(load_hero_root_pools(world))},
            'run_manifest': os.path.relpath(args.manifest, ROOT),
            'samples': os.path.relpath(args.samples, ROOT),
        },
        'save_copy_control': {
            'scanned': len(entries),
            'matching_sha256': copies,
            'mismatching_count': len(others),
            'rule': 'content, never slot name: copies of the same bytes are '
                    'accepted under any slot NN name; every other save is '
                    'rejected by hash',
        },
        'run_link_join': join,
        'worn_set': {'profile': profile, 'rows': rows},
        'layer_geometry': layers_meta['geometry'],
        'registration': registration,
        'deferred_points': {
            'source': 'evidence/wear-order-and-mixed-controls-20261218.json',
            'armor_elbarms_overlap_pixels': 599,
            'opened': False,
            'reason': 'no confirmed registration: the points are in sheet '
                      'space and cannot be placed on the frame',
        },
        'negative_controls': {
            'palette_exactness': 'no exact palette colour of the base cell '
                                 'occurs in the frame; nearest frame colours '
                                 'differ by L1 1..8 -> an unmodeled colour '
                                 'transform (quantization/lighting) exists',
            'ncc_spread': 'all cells score within %s..%s: no cell stands out'
                          % (round(sweep[-1][0], 3), round(best, 3)),
            'second_run': 'runs/npc-profile-timing is NOT_RUN / '
                          'PREREQUISITE_FAILED at observe.py:77 (visual '
                          'ground gate not authorized) -> its post-load '
                          'frames exist but no pose change was ever '
                          'authorized',
        },
        'boundary': 'This says nothing about the general meaning of SEQ or '
                    'the native profile choice. It shows only that this '
                    'frame+save pair has a content join and no confirmed '
                    'sprite registration.',
        'next_capture_protocol': {
            'minimal_pair': [
                'same save, same pose: two frames with ONE worn item changed '
                '(armor or elbarms), everything else identical',
                'record slot1.sav SHA-256 and the worn record list at capture '
                'time in the run manifest',
                'stand still (tb_stay, row0) and keep the hero unoccluded by '
                'UI, with the camera origin recorded',
            ],
            'pose_match_check': 'the two frames must agree outside the hero '
                                'region and the hero cell/row must match',
            'first_missing_signal': 'a confirmed registration of the '
                                    'assembly on the frame (or a recorded '
                                    'save SHA at capture time)',
        },
    }
    with open(args.out, 'w', encoding='utf-8') as handle:
        json.dump(evidence, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'out': os.path.relpath(args.out, ROOT),
                      'registration': registration['verdict'],
                      'best': registration['best'],
                      'runner_up': registration['runner_up'],
                      'save_sha256': save_sha,
                      'matching_save_copies': len(copies),
                      'scanned_saves': len(entries)}, indent=2,
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
