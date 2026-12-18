"""Which (action, row, column, mirror) of a person sheet is drawn in a saved
screenshot, and which support point the drawing uses.

Offline analysis over SAVED captures only.  Primary metric: luminance NCC -
the screen converted to PIL L, the template projected to linear luminance
(alpha 255), one scalar per opaque pixel, mean removed.  RGB pooled-mean NCC
is reported as the secondary metric.  Refusal: a match is accepted only with
luminance NCC >= 0.95 AND a margin >= 0.05 over the best competitor that
differs in (action, row, column, mirror) - otherwise the PNG is refused.

The PAD anchor is READ from the action record (+24/+28), never guessed; the
port's own convention (width // 2, height) is reported alongside so the
pixel difference between the two support points stays visible.
"""
import json
import struct
import sys

import numpy as np
from PIL import Image

if 'replay' not in sys.path:
    sys.path.insert(0, 'replay')
import scene_render as sr

ACTIONS = ('rt_go', 'tb_go', 'rt_stay', 'tb_stay')
MIN_OPAQUE = 200
ACCEPT_NCC = 0.95
ACCEPT_MARGIN = 0.05


def pad_anchor(pak, res_name, anim):
    """(ax, ay) from the action record's +24/+28 fields, or None."""
    back = chr(92)
    action = sr.ANIM_ACTION.get(anim)
    if action is None:
        return None
    key = 'persons' + back + res_name + back + res_name + '.pad'
    if key not in pak.by_name:
        return None
    raw = pak.read(key)
    if len(raw) < 16 or raw[:4] != b'PAD ':
        return None
    end = struct.unpack_from('<I', raw, 4)[0]
    off = 12
    while off + 44 <= min(end, len(raw)):
        got, size = struct.unpack_from('<2I', raw, off)
        if size < 40 or off + 4 + size > end:
            return None
        if got == action:
            return struct.unpack_from('<2i', raw, off + 24)
        off += 4 + size
    return None


def family_of(resource):
    """'L0.M14_Ghost_Guard' -> 'l0.m14_ghost_guard'."""
    return resource.strip().lower().replace('\\', '.')


def screen_gray(path):
    return np.asarray(Image.open(path).convert('L')).astype(float)


def cell_gray(frame):
    """Linear-luminance template and its opaque mask."""
    data = np.asarray(frame).astype(float)
    mask = data[..., 3] > 0
    lum = 0.299 * data[..., 0] + 0.587 * data[..., 1] + 0.114 * data[..., 2]
    return lum, mask


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den else 0.0


def rgb_ncc(want, got):
    return ncc(want.ravel(), got.ravel())


def search(png, family, position, camera, actions=ACTIONS, shifts=((0, 0),),
           pak=None):
    """Rank every (action, row, column, mirror, shift) by luminance NCC."""
    persons = pak or sr._appearance_paks()[1]
    gray = screen_gray(png)
    rgb = np.asarray(Image.open(png).convert('RGB')).astype(float)
    rows = []
    for anim in actions:
        record = sr.pad_record(persons, family, anim)
        anchor = pad_anchor(persons, family, anim)
        if record is None or anchor is None:
            continue
        cols, count, w, h, _dur = record
        for row in range(count):
            for column in range(cols):
                frame = sr.person_frame(persons, family, anim=anim,
                                        cell=row * cols + column)
                if frame is None:
                    continue
                lum, mask = cell_gray(frame)
                if mask.sum() < MIN_OPAQUE:
                    continue
                ys, xs = np.nonzero(mask)
                want = lum[ys, xs]
                want_rgb = np.asarray(frame).astype(float)[ys, xs, :3]
                for mirror in (False, True):
                    if mirror:
                        # A PIL flip reflects the frame inside its own box:
                        # source column i lands at W-1-i, so the support of
                        # the flipped frame is W-ax, not ax
                        # (screen_x = P_x - camera_x + ax - 1 - i).
                        mx = w - 1 - xs
                        support_x = w - anchor[0]
                    else:
                        mx = xs
                        support_x = anchor[0]
                    for sx, sy in shifts:
                        px = position[0] - camera[0] - support_x + sx + mx
                        py = position[1] - camera[1] - anchor[1] + sy + ys
                        if (px.min() < 0 or py.min() < 0
                                or px.max() >= gray.shape[1]
                                or py.max() >= gray.shape[0]):
                            continue
                        got = gray[py, px]
                        rows.append({
                            'ncc': ncc(want, got),
                            'rgb': rgb_ncc(want_rgb, rgb[py, px]),
                            'action': anim, 'row': row, 'column': column,
                            'mirror': bool(mirror), 'shift': [sx, sy],
                            'opaque': int(mask.sum()),
                            'origin': [int(px.min()), int(py.min())]})
    rows.sort(key=lambda r: (r['ncc'], r['rgb']), reverse=True)
    return rows


def refine(png, family, position, camera, top, radius=10, pak=None):
    """Slide each of the top poses over a +-radius window and keep its best.

    A free shift absorbs support differences, so every refined entry keeps
    BOTH the offset and the anchored NCC: the offset is evidence about the
    position record, never silently folded into the pose score.
    """
    persons = pak or sr._appearance_paks()[1]
    gray = screen_gray(png)
    out = []
    for entry in top:
        anim, row, column, mirror = (entry['action'], entry['row'],
                                     entry['column'], entry['mirror'])
        record = sr.pad_record(persons, family, anim)
        anchor = pad_anchor(persons, family, anim)
        if record is None or anchor is None:
            continue
        cols, count, w, h, _dur = record
        frame = sr.person_frame(persons, family, anim=anim,
                                cell=row * cols + column)
        if frame is None:
            continue
        lum, mask = cell_gray(frame)
        if mask.sum() < MIN_OPAQUE:
            continue
        ys, xs = np.nonzero(mask)
        want = lum[ys, xs]
        mx = (w - 1 - xs) if mirror else xs
        best = None
        for sx in range(-radius, radius + 1):
            for sy in range(-radius, radius + 1):
                px = position[0] - camera[0] - anchor[0] + sx + mx
                py = position[1] - camera[1] - anchor[1] + sy + ys
                if (px.min() < 0 or py.min() < 0
                        or px.max() >= gray.shape[1]
                        or py.max() >= gray.shape[0]):
                    continue
                score = ncc(want, gray[py, px])
                if best is None or score > best[0]:
                    best = (score, sx, sy)
        if best is not None:
            out.append({'ncc': best[0], 'shift': [best[1], best[2]],
                        'anchored': entry['ncc'], 'action': anim,
                        'row': row, 'column': column, 'mirror': mirror})
    out.sort(key=lambda r: r['ncc'], reverse=True)
    return out


def phase_positions(run, phase, radius=None, centre=None):
    """Distinct entity-3 positions recorded in a phase, in time order."""
    import os
    path = os.path.join(run, 'samples.json')
    if not os.path.exists(path):
        return []
    data = json.load(open(path, encoding='utf-8'))
    out = []
    for entry in data.get('samples', []):
        if entry.get('phase') != phase:
            continue
        ents = {e.get('id'): e for e in entry.get('entities', [])}
        ent = ents.get(3)
        if not ent:
            continue
        pos = tuple(ent['position'])
        if radius is not None and centre is not None:
            if (abs(pos[0] - centre[0]) > radius
                    or abs(pos[1] - centre[1]) > radius):
                continue
        if not out or out[-1] != pos:
            out.append(pos)
    return out


def trajectory_match(entry, radius=10):
    """Full pose grid at every recorded position near the arrival record.

    The offset becomes a trajectory position, so a shifted match is either
    explained by a recorded sample or explicitly unexplained.
    """
    family = family_of(entry['resource'])
    positions = phase_positions(entry['run'], entry['phase'], radius,
                                tuple(entry['position']))
    rows = []
    for pos in positions:
        found = search(entry['png'], family, pos, tuple(entry['camera']))
        if not found:
            continue
        best = found[0]
        best = dict(best)
        best['position'] = list(pos)
        best['offset'] = [pos[0] - entry['position'][0],
                          pos[1] - entry['position'][1]]
        best['second'] = None
        key = (best['action'], best['row'], best['column'], best['mirror'])
        for r in found[1:]:
            if (r['action'], r['row'], r['column'], r['mirror']) != key:
                best['second'] = r
                break
        rows.append(best)
    rows.sort(key=lambda r: r['ncc'], reverse=True)
    return positions, rows


def support_score(png, family, position, camera, anim, row, column, mirror,
                  formulas, pak=None):
    """Luminance NCC of one fixed pose at each support-x formula.

    No free shift: the position is fixed, only the support formula varies,
    so a one-pixel support difference is measured, not absorbed.
    """
    persons = pak or sr._appearance_paks()[1]
    gray = screen_gray(png)
    record = sr.pad_record(persons, family, anim)
    anchor = pad_anchor(persons, family, anim)
    if record is None or anchor is None:
        return {}
    cols, count, w, h, _dur = record
    frame = sr.person_frame(persons, family, anim=anim,
                            cell=row * cols + column)
    if frame is None:
        return {}
    lum, mask = cell_gray(frame)
    if mask.sum() < MIN_OPAQUE:
        return {}
    ys, xs = np.nonzero(mask)
    want = lum[ys, xs]
    mx = (w - 1 - xs) if mirror else xs
    out = {}
    for name, ax in formulas.items():
        px = position[0] - camera[0] - ax + mx
        py = position[1] - camera[1] - anchor[1] + ys
        if (px.min() < 0 or py.min() < 0
                or px.max() >= gray.shape[1] or py.max() >= gray.shape[0]):
            out[name] = None
            continue
        out[name] = ncc(want, gray[py, px])
    return out


def support_variants(width, ax):
    """The three anchor-x formulas compared on the captures."""
    return {'ax': ax, 'W-ax': width - ax, 'W-1-ax': width - 1 - ax}


def equivalent(variants):
    """Groups of formula names that coincide numerically on this sheet."""
    groups = {}
    for name, value in variants.items():
        groups.setdefault(value, []).append(name)
    return sorted([sorted(names) for names in groups.values()
                   if len(names) > 1], key=lambda names: names[0])


def verdict(rows):
    """(status, best, competitor) under the pinned acceptance rule."""
    if not rows:
        return 'refused: no frame fits the screen', None, None
    best = rows[0]
    key = (best['action'], best['row'], best['column'], best['mirror'])
    other = [r for r in rows
             if (r['action'], r['row'], r['column'], r['mirror']) != key
             and r['shift'] == best['shift']]
    second = other[0] if other else None
    margin = best['ncc'] - (second['ncc'] if second else 0.0)
    if best['ncc'] < ACCEPT_NCC:
        return 'refused: best %.5f below %.2f' % (best['ncc'], ACCEPT_NCC), best, second
    if margin < ACCEPT_MARGIN:
        return 'refused: margin %.5f below %.2f' % (margin, ACCEPT_MARGIN), best, second
    return 'accepted', best, second


def arrivals():
    """Every runs/*/arrivals.json record with entity 3 action 5."""
    import glob
    import os
    out = []
    for path in sorted(glob.glob('runs/*/arrivals.json')):
        run = os.path.dirname(path).replace(os.sep, '/')
        try:
            data = json.load(open(path, encoding='utf-8'))
        except ValueError:
            continue
        for key, rec in data.items():
            if not isinstance(rec, dict):
                continue
            ents = {e.get('id'): e for e in rec.get('entities', [])}
            ent = ents.get(3)
            if not ent or ent.get('action') != 5:
                continue
            png = '%s/screenshots/%s.png' % (run, rec.get('phase'))
            out.append({'run': run, 'key': key, 'phase': rec.get('phase'),
                        'position': ent['position'],
                        'direction': ent.get('direction'),
                        'resource': ent.get('resource'),
                        'camera': rec.get('camera_fields_9590', [])[:2],
                        'png': png, 'present': os.path.exists(png)})
    return out


def _main(argv):
    if argv[:1] == ['metric']:
        png, family = 'runs/movement-slot1-timing/screenshots/before-command.png', 'l0.m14_ghost_guard'
        rows = search(png, family, (801, 720), (176, 294), actions=('rt_go',))
        best = [r for r in rows if (r['row'], r['column'], r['mirror']) == (5, 2, False)][0]
        print('rt_go r5c2 straight: luminance %.8f  RGB %.8f' % (best['ncc'], best['rgb']))
    elif argv[:1] == ['search']:
        png, family = argv[1], family_of(argv[2])
        pos = (int(argv[3]), int(argv[4]))
        cam = (int(argv[5]), int(argv[6]))
        rows = search(png, family, pos, cam, shifts=((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        status, best, second = verdict(rows)
        print('status', status)
        for r in rows[:8]:
            print('%.5f rgb %.5f %s r%d c%d mirror=%s shift=%s origin=%s' % (
                r['ncc'], r['rgb'], r['action'], r['row'], r['column'],
                r['mirror'], r['shift'], r['origin']))
    elif argv[:1] == ['sweep']:
        for rec in arrivals():
            print(json.dumps(rec, ensure_ascii=False))
    elif argv[:1] == ['match']:
        derived = {'nonsouthwest-arrival': 'detour-arrival',
                   'southward-contract-arrival': 'detour-arrival',
                   'detour-original-arrival': 'detour-arrival'}
        table = []
        for rec in arrivals():
            entry = dict(rec)
            if not entry['present']:
                phase = entry['phase']
                alt = derived.get(phase)
                path = '%s/screenshots/%s.png' % (entry['run'], alt)
                import os
                if alt and os.path.exists(path):
                    entry['png'] = path
                    entry['present'] = True
                    entry['derived_name'] = True
            if not entry['present']:
                entry['status'] = 'unknown: no PNG for this phase'
                table.append(entry)
                continue
            rows = search(entry['png'], family_of(entry['resource']),
                          tuple(entry['position']), tuple(entry['camera']),
                          shifts=((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
            status, best, second = verdict(rows)
            entry['status'] = status
            entry['best'] = best
            entry['second'] = second
            entry['top'] = rows[:5]
            top_poses = []
            seen = set()
            for r in rows:
                k = (r['action'], r['row'], r['column'], r['mirror'])
                if k not in seen:
                    seen.add(k)
                    top_poses.append(r)
                if len(top_poses) == 8:
                    break
            refined = refine(entry['png'], family_of(entry['resource']),
                             tuple(entry['position']), tuple(entry['camera']),
                             top_poses)
            entry['refined'] = refined[:3]
            positions, tracked = trajectory_match(entry)
            entry['trajectory_positions'] = [list(p) for p in positions]
            entry['tracked'] = tracked[:3]
            if refined:
                first = refined[0]
                runner = refined[1]['ncc'] if len(refined) > 1 else 0.0
                ok = (first['ncc'] >= ACCEPT_NCC
                      and first['ncc'] - runner >= ACCEPT_MARGIN)
                entry['refined_status'] = 'accepted' if ok else 'refused'
            table.append(entry)
        with open('runs/npc-orientation/sweep.json', 'w', encoding='utf-8') as fh:
            json.dump(table, fh, indent=1, ensure_ascii=False)
        for entry in table:
            best = entry.get('best') or {}
            print('%s %s %s -> %s %s' % (
                entry['run'].split('/')[-1], entry['phase'], entry['status'],
                best.get('action'), (best.get('row'), best.get('column'),
                                     best.get('mirror')) if best else None))
    else:
        print(__doc__)


if __name__ == '__main__':
    _main(sys.argv[1:])
