"""Diagnostic report: worn hero items -> herowear groups -> wear.pak layers.

Offline, from the packaged archives only:
  * the worn records of the save's BT_HERO root joined through
    sdb\\items\\tech_names.sdb to scripts\\herowear.scr groups;
  * where each group sits in the real wear.pak index, per weapon profile;
  * the HAD / IAD / SEQ descriptor structure of the standing action;
  * the measured joins: per-cell rect vs real pixel bbox, layer rects inside
    the base rectangle, descriptor grids vs CSX montage grids, SEQ rows vs
    sheet rows;
  * one diagnostic frame per sheet for ONE explicitly named cell, plus the
    coordinate frames of the assembly space and the pixel-conflict areas.

Every section states whether it is DIRECT (read from the data), STRUCTURAL
(a consistency check over the whole corpus) or HYPOTHESIS (kept apart).
No SEQ value meaning and no draw order is claimed.
"""
import argparse
import collections
import json
import os
import struct
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _entry in (os.path.join(_ROOT, 'replay'), _ROOT):
    if _entry not in sys.path:
        sys.path.insert(0, _entry)

from automation.host_paths import resolve_host_path          # noqa: E402
from csx import decode as decode_csx                         # noqa: E402
from item_labels import load_item_labels                     # noqa: E402
from pak_reader import Pak                                  # noqa: E402
from save_reader import load_hero_inventory, load_world      # noqa: E402
from wear_formats import (had_blocks, iad_blocks, parse_had,  # noqa: E402
                          parse_iad, parse_seq, signed_rect)
from wear_slots import load_wear_slots                       # noqa: E402

SAVE = os.path.join(_ROOT, 'tests', 'fixtures', 'skirmish',
                    'rl5-viewer-slot1.sav')
BACK = chr(92)
PROFILES = ('bows', 'noweapon_thrw', 'onehand_wpn', 'two_axes_maces',
            'two_spears_staffs', 'two_swords', 'xbows_guns')
STANDING = 'tb_stay'
# Action tag -> animation name: the EXE's own slot map (sub_4239c0 tag map)
# applied to its name table at 0x445220.
TAG_ANIM = {0x1: 'rt_stay', 0x2: 'rt_fun', 0x4: 'tb_stay', 0x8: 'tb_fun',
            0x10: 'tb_go', 0x20: 'rt_go', 0x40: 'cast', 0x80: 'suffer',
            0x100: 'die', 0x200: 'run', 0x400: 'ss_attack',
            0x10000: 'hits0', 0x20000: 'hits1', 0x40000: 'hits2',
            0x80000: 'hits3'}
# Layer kind order of the EXE's kind-name table (0x445260): the order its
# loader walks, NOT a draw order.
LAYER_KINDS = ('weapon', 'armor', 'shield', 'helmet', 'elbarms')
# Series colours for the frame diagram (base first).
FRAME_COLOURS = ((255, 255, 255), (255, 64, 64), (64, 160, 255),
                 (255, 200, 0), (80, 255, 120))


def data_root():
    return os.fspath(resolve_host_path('authoritative_zlato2')) + BACK + 'Data'


def open_paks():
    data = data_root()
    return {
        'scripts': Pak(os.path.join(data, 'scripts.pak')),
        'sdb': Pak(os.path.join(data, 'sdb.pak')),
        'wear': Pak(os.path.join(data, 'wear.pak')),
    }


def worn_table(world, labels, wear):
    """DIRECT: one row per worn record of the BT_HERO root (group 2)."""
    rows = []
    for record in load_hero_inventory(world)[1]:
        label = labels.get(record.item_reference) or {}
        entry = wear.get(label.get('tech') or '')
        rows.append({
            'uid': record.item_reference,
            'kind': '%#x' % record.kind,
            'tech': label.get('tech'),
            'lit': label.get('lit'),
            'wear_group': entry and entry['group'],
            'hand_slot': entry and entry['slot'],
        })
    return rows


def group_census(wear_pak, groups):
    """DIRECT: where each group's members sit in the wear.pak index."""
    census = {}
    for group in groups:
        placement = collections.Counter()
        for name in wear_pak.by_name:
            parts = name.split(BACK)
            if len(parts) >= 5 and parts[3].lower() == group.lower():
                placement['%s/%s' % (parts[1], parts[2])] += 1
        census[group] = {'placement': dict(sorted(placement.items()))}
    return census


def grid_cells(csx, columns, rows):
    """(cols, frame_w, rows, frame_h) when the sheet tiles exactly.

    The descriptor owns the grid: an IAD header names its columns and its
    per-cell table has one entry per column x row. The sheet must divide
    by that grid; the frame size is then the IAD's own claim to check.
    """
    if columns <= 0 or rows <= 0 or csx.width % columns \
            or csx.height % rows:
        raise ValueError('sheet %dx%d does not tile %dx%d'
                         % (csx.width, csx.height, columns, rows))
    return columns, csx.width // columns, rows, csx.height // rows


def cut_cell(csx, cols, rows, frame_w, frame_h, row, column):
    """One RGBA cell by the storage grid (row-major)."""
    from PIL import Image
    image = Image.new('RGBA', (frame_w, frame_h), (0, 0, 0, 0))
    ox, oy = column * frame_w, row * frame_h
    for y in range(frame_h):
        for x in range(frame_w):
            sx, sy = ox + x, oy + y
            if sx >= csx.width or sy >= csx.height:
                continue
            value = csx.pixels[sy * csx.width + sx]
            if value == -1:
                continue
            blue, green, red, stored = csx.palette[value]
            alpha = 255 - stored
            if alpha == 0:
                continue
            image.putpixel((x, y), (red, green, blue, alpha))
    return image


def cell_opaque(csx, cols, rows, frame_w, frame_h, row, column):
    """Pixels of one cell that are opaque, as (x, y) in frame coordinates."""
    ox, oy = column * frame_w, row * frame_h
    out = []
    for y in range(frame_h):
        for x in range(frame_w):
            sx, sy = ox + x, oy + y
            if sx >= csx.width or sy >= csx.height:
                continue
            value = csx.pixels[sy * csx.width + sx]
            if value == -1:
                continue
            if 255 - csx.palette[value][3] == 0:
                continue
            out.append((x, y))
    return out



def read_iad(wear_pak, profile, kind, group, tag):
    """One IAD record of a group as (header words, table entries)."""
    member = 'wear%s%s%s%s%s%s%s%s.iad' % (BACK, profile, BACK, kind,
                                          BACK, group.lower(), BACK,
                                          group.lower())
    if member not in wear_pak.by_name:
        return None
    for record in parse_iad(wear_pak.read(member)):
        if record.tag == tag:
            return iad_blocks(record)
    return None


def read_had(wear_pak, profile, tag):
    member = 'wear%s%s%s%s.had' % (BACK, profile, BACK, profile)
    for record in parse_had(wear_pak.read(member)).records:
        if record.tag == tag:
            return had_blocks(record)
    return None


def had_facts(wear_pak):
    """DIRECT fields of every HAD record (meanings only where measured)."""
    facts = {}
    for profile in PROFILES:
        had = parse_had(wear_pak.read(
            'wear%s%s%s%s.had' % (BACK, profile, BACK, profile)))
        records = {}
        for record in had.records:
            (h1, t1), (h2, t2) = had_blocks(record)
            records['%#x' % record.tag] = {
                'anim': TAG_ANIM.get(record.tag),
                'header1': list(h1),
                'table1_entries': len(t1),
                'header2': list(h2),
                'table2_entries': len(t2),
            }
        facts[profile] = {'mask': had.mask,
                          'trailer_entries': len(had.trailer) // 2,
                          'records': records}
    return facts


def iad_facts(wear_pak, group):
    """DIRECT fields of one group's standing IAD (tag 4), six profiles."""
    facts = {}
    for kind in LAYER_KINDS:
        blocks = read_iad(wear_pak, 'xbows_guns', kind, group, 0x4)
        if blocks is None:
            continue
        (h1, t1), (h2, t2) = blocks
        facts[kind] = {'header1': list(h1), 'table1_entries': len(t1),
                       'header2': list(h2), 'table2_entries': len(t2)}
    return facts


def seq_facts(wear_pak):
    """DIRECT SEQ bytes: columns, rows, value set, varying files."""
    facts = {}
    for profile in PROFILES:
        prefix = 'wear%s%s%sseq%s' % (BACK, profile, BACK, BACK)
        files = {}
        for name in sorted(n for n in wear_pak.by_name
                           if n.startswith(prefix)):
            seq = parse_seq(wear_pak.read(name))
            values = sorted({v for row in seq.matrix for v in row})
            files[name.split(BACK)[-1]] = {
                'columns': seq.columns,
                'rows': seq.rows,
                'values': values,
                'varying': len(values) > 1,
                'row_constant': all(len(set(row)) == 1 for row in seq.matrix),
            }
        facts[profile] = files
    return facts


def geometry_joins(paks, rows):
    """STRUCTURAL joins over the whole corpus; exceptions counted."""
    wear_pak = paks['wear']
    out = {}
    # HAD base frame and per-cell table vs the base CSX montage.
    had_match = had_bad = 0
    for profile in PROFILES:
        had = parse_had(wear_pak.read(
            'wear%s%s%s%s.had' % (BACK, profile, BACK, profile)))
        for record in had.records:
            anim = TAG_ANIM.get(record.tag)
            member = 'wear%s%s%sanimation%s%s.csx' % (BACK, profile, BACK,
                                                     BACK, anim)
            if member not in wear_pak.by_name:
                continue
            csx = decode_csx(wear_pak.read(member))
            (h1, t1), _ = had_blocks(record)
            try:
                cols, frame_w, rws, frame_h = grid_cells(
                    csx, h1[1], len(t1) // h1[1])
            except ValueError:
                had_bad += 1
                continue
            if (h1[4], h1[5]) == (frame_w, frame_h) and len(t1) == cols * rws:
                had_match += 1
            else:
                had_bad += 1
    out['had_frame_and_cells_vs_csx'] = {'match': had_match, 'mismatch': had_bad}
    # IAD frame vs the descriptor-owned CSX grid, and SEQ rows vs IAD rows.
    iad_forms = collections.Counter()
    seq_forms = collections.Counter()
    for name in wear_pak.by_name:
        parts = name.split(BACK)
        if name.endswith('.iad') and len(parts) == 5:
            profile, kind, group = parts[1], parts[2].lower(), parts[3].lower()
            for record in parse_iad(wear_pak.read(name)):
                anim = TAG_ANIM.get(record.tag)
                member = BACK.join(('wear', profile, kind, group,
                                    'animation', anim + '.csx'))
                if member not in wear_pak.by_name:
                    continue
                csx = decode_csx(wear_pak.read(member))
                (h1, t1), _ = iad_blocks(record)
                try:
                    cols, frame_w, rws, frame_h = grid_cells(
                        csx, h1[0], len(t1) // h1[0])
                except ValueError:
                    iad_forms['does not tile'] += 1
                    continue
                if (h1[1], h1[2]) == (frame_w, frame_h) \
                        and len(t1) == cols * rws:
                    iad_forms['exact'] += 1
                else:
                    iad_forms['frame differs'] += 1
        elif name.endswith('.seq') and len(parts) == 4:
            profile = parts[1]
            anim, kind = parts[3][:-4].rsplit('_', 1)
            seq = parse_seq(wear_pak.read(name))
            prefix = 'wear%s%s%s%s%s' % (BACK, profile, BACK, kind, BACK)
            iads = [n for n in wear_pak.by_name
                    if n.startswith(prefix) and n.endswith('.iad')]
            if not iads:
                seq_forms['no iad'] += 1
                continue
            for iad_name in iads:
                for record in parse_iad(wear_pak.read(iad_name)):
                    if TAG_ANIM.get(record.tag) != anim:
                        continue
                    (h1, t1), _ = iad_blocks(record)
                    if seq.columns == h1[0] and seq.rows == len(t1) // h1[0]:
                        seq_forms['exact'] += 1
                    else:
                        seq_forms['differs'] += 1
    out['iad_frame_vs_csx_grid'] = dict(iad_forms)
    out['seq_rows_vs_iad_rows'] = dict(seq_forms)
    # Per-cell rect vs the real pixel bbox (xbows_guns, worn groups, one
    # cell table per record): bbox == (x1+1, y1+1, x2, y2).
    exact = other = 0
    for row in rows:
        group = row['wear_group']
        if not group:
            continue
        kind = row['kinds'][0]
        for tag in (0x1, 0x4, 0x10, 0x20, 0x80, 0x100, 0x400):
            blocks = read_iad(wear_pak, 'xbows_guns', kind, group, tag)
            if blocks is None:
                continue
            (h1, t1), _ = blocks
            anim = TAG_ANIM[tag]
            member = ('wear%sxbows_guns%s%s%s%s%sanimation%s%s.csx'
                      % (BACK, BACK, kind, BACK, group.lower(), BACK, BACK,
                         anim))
            if member not in wear_pak.by_name:
                continue
            csx = decode_csx(wear_pak.read(member))
            try:
                cols, frame_w, rws, frame_h = grid_cells(
                    csx, h1[0], len(t1) // h1[0])
            except ValueError:
                continue
            for index, entry in enumerate(t1):
                r, c = divmod(index, cols)
                bbox = cut_cell(csx, cols, rws, frame_w, frame_h, r, c) \
                    .getbbox()
                if bbox is None:
                    continue
                x1, y1, x2, y2 = signed_rect(entry)
                if bbox == (x1 + 1, y1 + 1, x2, y2):
                    exact += 1
                else:
                    other += 1
    out['iad_cell_rect_vs_pixel_bbox'] = {'exact_plus_one': exact,
                                         'other': other}
    # Layer rects inside the base rectangle of the same action.
    inside = outside = 0
    for profile in PROFILES:
        had = parse_had(wear_pak.read(
            'wear%s%s%s%s.had' % (BACK, profile, BACK, profile)))
        base = {}
        for record in had.records:
            (h1, _), _ = had_blocks(record)
            base[record.tag] = (h1[2], h1[3], h1[4], h1[5])
        for name in wear_pak.by_name:
            parts = name.split(BACK)
            if not name.endswith('.iad') or parts[1] != profile:
                continue
            for record in parse_iad(wear_pak.read(name)):
                if record.tag not in base:
                    continue
                (h1, _), _ = iad_blocks(record)
                bx, by, bw, bh = base[record.tag]
                x, y, w, h = h1[3], h1[4], h1[1], h1[2]
                if bx <= x and by <= y and x + w <= bx + bw \
                        and y + h <= by + bh:
                    inside += 1
                else:
                    outside += 1
    out['layer_rect_inside_base_rect'] = {'inside': inside,
                                          'outside': outside}
    return out


def chosen_cell(paks, rows):
    """The first cell (row-major) with opaque content in all five sheets."""
    wear_pak = paks['wear']
    sheets = []
    sheet_rows = []
    had = parse_had(wear_pak.read(
        'wear%sxbows_guns%sxbows_guns.had' % (BACK, BACK)))
    base = next(r for r in had.records if r.tag == 0x4)
    (bh1, bt1), _ = had_blocks(base)
    sheets.append(('base', decode_csx(wear_pak.read(
        'wear%sxbows_guns%sanimation%stb_stay.csx' % (BACK, BACK, BACK)))))
    sheet_rows.append(len(bt1) // bh1[1])
    for kind in ('weapon', 'armor', 'helmet', 'elbarms'):
        row = next(r for r in rows if kind in r['kinds'])
        member = BACK.join(('wear', 'xbows_guns', kind,
                            row['wear_group'].lower(), 'animation',
                            'tb_stay.csx'))
        sheets.append((kind, decode_csx(wear_pak.read(member))))
        (h1, t1), _ = read_iad(wear_pak, 'xbows_guns', kind,
                              row['wear_group'], 0x4)
        sheet_rows.append(len(t1) // h1[0])
    grids = [(label, csx) + grid_cells(csx, 12, rows)
             for (label, csx), rows in zip(sheets, sheet_rows)]
    for r in range(min(g[4] for g in grids)):
        for c in range(min(g[2] for g in grids)):
            if all(cell_opaque(csx, cols, rws, fw, fh, r, c)
                   for _, csx, cols, fw, rws, fh in grids):
                return r, c, grids
    return None


def cell_diagnostics(paks, rows, out_dir):
    """One named cell of all five sheets: separate frames, frames diagram,
    pixel-conflict counts. No composition: the draw order is unproven."""
    from PIL import Image, ImageDraw
    wear_pak = paks['wear']
    picked = chosen_cell(paks, rows)
    if picked is None:
        return None
    row, column, grids = picked
    base_had = read_had(wear_pak, 'xbows_guns', 0x4)
    (bh1, _), _ = base_had
    placed = []
    files = []
    for label, csx, cols, fw, rws, fh in grids:
        cell = cut_cell(csx, cols, rws, fw, fh, row, column)
        name = 'cell-%s.png' % label
        cell.save(os.path.join(out_dir, name))
        files.append(name)
        if label == 'base':
            x, y = bh1[2], bh1[3]
        else:
            row_info = next(r for r in rows if label in r['kinds'])
            blocks = read_iad(wear_pak, 'xbows_guns', label,
                              row_info['wear_group'], 0x4)
            (h1, _), _ = blocks
            x, y = h1[3], h1[4]
        opaque = cell_opaque(csx, cols, rws, fw, fh, row, column)
        placed.append((label, x, y, fw, fh,
                       {(x + px, y + py) for px, py in opaque}))
    # Coordinate frames: the rects in the shared assembly space.
    minx = min(p[1] for p in placed)
    miny = min(p[2] for p in placed)
    maxx = max(p[1] + p[3] for p in placed)
    maxy = max(p[2] + p[4] for p in placed)
    scale = 3
    image = Image.new('RGB', ((maxx - minx + 8) * scale, (maxy - miny + 8) * scale),
                      (16, 16, 16))
    draw = ImageDraw.Draw(image)
    for index, (label, x, y, w, h, _) in enumerate(placed):
        colour = FRAME_COLOURS[index]
        box = ((x - minx + 4) * scale, (y - miny + 4) * scale,
               (x - minx + 4 + w) * scale - 1, (y - miny + 4 + h) * scale - 1)
        draw.rectangle(box, outline=colour)
        draw.text((box[0] + 2, box[1] + 2), label, fill=colour)
    image.save(os.path.join(out_dir, 'frames.png'))
    files.append('frames.png')
    # Pixel conflicts: shared assembly coordinates between layer pairs.
    conflicts = {}
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            a, b = placed[i], placed[j]
            shared = a[5] & b[5]
            if shared:
                conflicts['%s/%s' % (a[0], b[0])] = len(shared)
    return {'cell': {'row': row, 'column': column,
                     'basis': 'first row-major cell with opaque content in '
                              'all five sheets - a named choice, not an '
                              'animation frame index'},
            'files': files,
            'frames': {p[0]: {'x': p[1], 'y': p[2], 'w': p[3], 'h': p[4]}
                       for p in placed},
            'conflicts': conflicts}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    out_dir = args.out or os.path.join(_ROOT, 'runs', 'wear-formats-20261218')
    os.makedirs(out_dir, exist_ok=True)

    paks = open_paks()
    labels = load_item_labels()
    wear = load_wear_slots()
    with open(SAVE, 'rb') as handle:
        world = load_world(handle.read())[1]
    rows = worn_table(world, labels, wear)
    groups = sorted({row['wear_group'] for row in rows if row['wear_group']})
    census = group_census(paks['wear'], groups)
    for row in rows:
        placement = (census.get(row['wear_group']) or {}).get(
            'placement') or {}
        row['wear_pak'] = ', '.join('%s (%d)' % item
                                    for item in placement.items()) or None
        row['kinds'] = sorted({key.split('/')[1] for key in placement})
    result = {
        'save': SAVE,
        'worn': rows,
        'census': census,
        'had': had_facts(paks['wear']),
        'iad_standing': iad_facts(paks['wear'], 'Dospeh_serebro'),
        'seq': seq_facts(paks['wear']),
        'joins': geometry_joins(paks, rows),
        'cell_diagnostics': cell_diagnostics(paks, rows, out_dir),
        'confidence': {
            'format': 'containers, record walk, block segmentation, table '
                      'bytes = 8 x cells, IAD per-cell rect = pixel bbox + 1, '
                      'layer rects inside the base rect, SEQ rows x 12 bytes',
            'rendering': 'nothing: the draw order, the SEQ value meaning and '
                         'the active-profile choice are not bound',
        },
    }
    path = os.path.join(out_dir, 'wear-formats.json')
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    lines = ['# wear formats 20261218', '',
             'worn items: %d, groups %d' % (len(rows), len(groups)), '',
             '| uid | tech | group | slot | wear.pak |',
             '|---|---|---|---|---|']
    for row in rows:
        lines.append('| %d | %s | %s | %s | %s |' % (
            row['uid'], row['tech'], row['wear_group'],
            row['hand_slot'] or '-', row['wear_pak'] or '-'))
    lines += ['', '## joins', '']
    for key, value in result['joins'].items():
        lines.append('- %s: %s' % (key, value))
    cell = result['cell_diagnostics']
    if cell:
        lines += ['', '## cell diagnostics', '',
                  'cell (row %d, column %d): %s' % (
                      cell['cell']['row'], cell['cell']['column'],
                      cell['cell']['basis']),
                  'frames: %s' % json.dumps(cell['frames']),
                  'pixel conflicts: %s' % json.dumps(cell['conflicts']),
                  'files: %s' % ', '.join(cell['files'])]
    with open(os.path.join(out_dir, 'wear-formats.md'), 'w',
              encoding='utf-8') as handle:
        handle.write('\n'.join(lines) + '\n')
    print(json.dumps({k: result[k] for k in ('joins',)},
                     indent=1, ensure_ascii=False))
    if cell:
        print('cell', cell['cell'], 'conflicts', cell['conflicts'])
    print('wrote', path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
