"""Diagnostic report: worn hero items -> herowear groups -> wear.pak layers.

Reproduces, from the packaged archives and one save, the join

    save UID (+0xa8 reference) -> tech name (sdb tech_names)
        -> herowear.scr group/slot -> wear.pak layer directories

and decodes the tb_stay (standing) sheets of one profile: the profile base
sheet and the layers of the worn groups. Every output is classified:

DIRECT      read from a file byte-for-byte (sizes, names, the join).
STRUCTURAL  derived by a format rule that validates on the data (CSX line
            offsets, the 12-column montage pitch).
HYPOTHESIS  not bound to a native consumer (cell index of a layer frame,
            the meaning of HAD/IAD fields and SEQ values).

Usage:
    python tools/wear_appearance_report.py [--out runs/wear-appearance-<id>]

Offline: only the configured game archives and a project save fixture.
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
from wear_slots import load_wear_slots                       # noqa: E402

SAVE = os.path.join(_ROOT, 'tests', 'fixtures', 'skirmish',
                    'rl5-viewer-slot1.sav')
BACK = chr(92)
PROFILES = ('bows', 'noweapon_thrw', 'onehand_wpn', 'two_axes_maces',
            'two_spears_staffs', 'two_swords', 'xbows_guns')
STANDING = 'tb_stay'


def data_root():
    return os.fspath(resolve_host_path('authoritative_zlato2')) + BACK + 'Data'


def open_paks():
    data = data_root()
    return {
        'scripts': Pak(os.path.join(data, 'scripts.pak')),
        'sdb': Pak(os.path.join(data, 'sdb.pak')),
        'persons': Pak(os.path.join(data, 'persons.pak')),
        'wear': Pak(os.path.join(data, 'wear.pak')),
    }


def worn_table(world, labels, wear):
    """DIRECT: one row per worn record of the BT_HERO root (group 2)."""
    _wallet, worn = load_hero_inventory(world)
    rows = []
    for item in worn:
        label = labels.get(item.item_reference) or {}
        tech = label.get('tech')
        entry = wear.get(tech) if tech else None
        rows.append({
            'uid': item.item_reference,
            'kind': item.kind,
            'amount': item.amount,
            'condition': item.condition,
            'flags': item.flags,
            'tech': tech,
            'lit': label.get('lit'),
            'wear_group': (entry or {}).get('group'),
            'wear_slot': (entry or {}).get('slot'),
            'in_herowear_scr': entry is not None,
        })
    return rows


def group_census(wear_pak, groups):
    """DIRECT: where each group's members sit in the wear.pak index.

    Path shape: wear\\<profile>\\<slot dir>\\<group>\\...
    """
    census = {}
    names = list(wear_pak.by_name)
    for group in groups:
        needle = group.lower()
        hits = [n for n in names
                if needle in [part.lower() for part in n.split(BACK)]]
        placement = collections.OrderedDict()
        for name in hits:
            parts = name.split(BACK)
            key = '%s/%s' % (parts[1], parts[2])
            placement.setdefault(key, 0)
            placement[key] += 1
        census[group] = {'members': len(hits),
                         'placement': dict(sorted(placement.items()))}
    return census


def content_runs(flags):
    runs, start = [], None
    for index, flag in enumerate(flags + [False]):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            runs.append((start, index - 1))
            start = None
    return runs


def sheet_grid(csx):
    """(cols, frame_w, rows, frame_h) from empty separator bands.

    STRUCTURAL: a sheet is a montage on a regular grid; a cell boundary is
    accepted only when every boundary band of the candidate grid contains a
    fully transparent column/row. The column count is the largest count
    whose boundaries all validate; the row count likewise.
    """
    def validate(extent, empty, count):
        for k in range(1, count):
            edge = extent * k // count
            band = range(max(0, edge - 1), min(extent, edge + 2))
            if not any(index in empty for index in band):
                return False
        return True

    empty_cols = {x for x in range(csx.width)
                  if all(csx.pixels[y * csx.width + x] == -1
                         for y in range(csx.height))}
    empty_rows = {y for y in range(csx.height)
                  if all(csx.pixels[y * csx.width + x] == -1
                         for x in range(csx.width))}
    cols = max(count for count in range(1, 25)
               if validate(csx.width, empty_cols, count))
    rows = max(count for count in range(1, 13)
               if validate(csx.height, empty_rows, count))
    return cols, csx.width // cols, rows, csx.height // rows


def cut_cell(csx, cols, rows, frame_w, frame_h, row, column):
    """One RGBA cell by the grid; HYPOTHESIS: row-major cell order."""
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


def seq_facts(wear_pak, profile):
    """DIRECT: the SEQ bytes of one profile; HYPOTHESIS: their meaning."""
    facts = {}
    prefix = 'wear%s%s%sseq%s' % (BACK, profile, BACK, BACK)
    for name in sorted(n for n in wear_pak.by_name if n.startswith(prefix)):
        data = wear_pak.read(name)
        facts[name.split(BACK)[-1]] = {
            'bytes': len(data),
            'head': data[0],
            'values': sorted(set(data[1:])),
            'constant_tail': len(set(data[1:])) == 1,
        }
    return facts


def had_iad_facts(wear_pak, profile, slot_dir, group):
    """DIRECT sizes/magic and the shared header sentinel; fields UNBOUND."""
    facts = {}
    members = {
        'had': 'wear%s%s%s%s.had' % (BACK, profile, BACK, profile),
        'iad': ('wear%s%s%s%s%s%s%s%s.iad'
                % (BACK, profile, BACK, slot_dir, BACK, group, BACK, group)),
    }
    for role, member in members.items():
        if member not in wear_pak.by_name:
            facts[role] = None
            continue
        data = wear_pak.read(member)
        facts[role] = {
            'member': member,
            'bytes': len(data),
            'magic': data[:4].decode('ascii', 'replace'),
            'first_dwords_after_magic': list(
                struct.unpack_from('<12I', data, 4)),
            'classification': ('size and magic: DIRECT; the table that '
                               'follows is not bound to any consumer'),
        }
    return facts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    out_dir = args.out or os.path.join(
        _ROOT, 'runs', 'wear-appearance-20261218')
    os.makedirs(out_dir, exist_ok=True)

    paks = open_paks()
    labels = load_item_labels()
    wear = load_wear_slots()
    with open(SAVE, 'rb') as handle:
        world = load_world(handle.read())[1]
    rows = worn_table(world, labels, wear)
    groups = [row['wear_group'] for row in rows if row['wear_group']]

    # A discriminating control: another weapon of another hand slot.
    control_tech = 'BOW_1_01_1'
    control = wear.get(control_tech)
    census = group_census(paks['wear'], sorted(set(groups + [control['group']])))

    # Sheets of the standing action: the profile base and the worn layers.
    profile = 'xbows_guns'
    layers = collections.OrderedDict()
    layers['base'] = {
        'member': 'wear%s%s%sanimation%s%s.csx'
                  % (BACK, profile, BACK, BACK, STANDING),
        'slot_dir': None, 'group': None}
    for row in rows:
        if not row['wear_group']:
            continue
        if row['tech'] == control_tech:
            continue
        in_profile = [key for key in census[row['wear_group']]['placement']
                      if key.startswith(profile + '/')]
        if not in_profile:
            continue
        slot_dir = in_profile[0].split('/')[1]
        member = ('wear%s%s%s%s%s%s%sanimation%s%s.csx'
                  % (BACK, profile, BACK, slot_dir, BACK,
                     row['wear_group'].lower(), BACK, BACK, STANDING))
        if member in paks['wear'].by_name:
            layers['%s:%s' % (slot_dir, row['wear_group'])] = {
                'member': member, 'slot_dir': slot_dir,
                'group': row['wear_group']}

    seq = seq_facts(paks['wear'], profile)
    sheets = collections.OrderedDict()
    for key, layer in layers.items():
        csx = decode_csx(paks['wear'].read(layer['member']))
        cols, frame_w, rws, frame_h = sheet_grid(csx)
        # The SEQ files are per LAYER: the base sheet has none, so its cell is
        # the first one with no index claim.
        seq_name = ('%s_%s.seq' % (STANDING, layer['slot_dir'])
                    if layer['slot_dir'] else None)
        seq_value = ((seq.get(seq_name) or {}).get('values')
                     if seq_name else None)
        cell = cut_cell(csx, cols, rws, frame_w, frame_h, 0,
                        seq_value[0]
                        if seq_value and len(seq_value) == 1
                        and seq_value[0] < cols else 0)
        distinct = len({cut_cell(csx, cols, rws, frame_w, frame_h, row, col)
                        .tobytes()
                        for row in range(rws) for col in range(cols)})
        image_name = 'wear-%s-%s.png' % (
            layer['slot_dir'] or 'base',
            (layer['group'] or profile).lower())
        if cell is not None:
            cell.save(os.path.join(out_dir, image_name))
        sheets[key] = {
            'member': layer['member'],
            'sheet': [csx.width, csx.height],
            'montage': {'cols': cols, 'rows': rws},
            'frame': [frame_w, frame_h],
            'distinct_cells': distinct,
            'seq': seq_name if seq_name in seq else None,
            'seq_values': seq_value,
            'saved_frame': image_name if cell is not None else None,
            'classification': ('sheet size and montage: STRUCTURAL; the cell '
                               'index from SEQ: HYPOTHESIS'),
        }

    report = {
        'save': os.path.relpath(SAVE, _ROOT).replace(BACK, '/'),
        'worn': rows,
        'control': {'tech': control_tech, 'wear': control,
                    'placement': census.get(control['group'])},
        'group_census': census,
        'profile': profile,
        'sheets': sheets,
        'seq': seq,
        'had_iad': {
            'xbows_guns': had_iad_facts(paks['wear'], profile, 'weapon',
                                        'arbalet_platina'),
            'no_field_semantics_claimed': True,
        },
        'classifications': {
            'DIRECT': ['worn uid -> tech -> group join',
                       'group -> wear.pak placement',
                       'sheet member sizes', 'SEQ byte content',
                       'HAD/IAD magic and sizes'],
            'STRUCTURAL': ['CSX container validates (line offsets exact)',
                           '12-column montage pitch per sheet'],
            'HYPOTHESIS': ['SEQ value = column of row 0',
                           'HAD/IAD field meanings',
                           'native profile selection from the worn weapon'],
        },
    }
    with open(os.path.join(out_dir, 'wear-appearance.json'), 'w',
              encoding='utf-8') as handle:
        json.dump(report, handle, indent=1, ensure_ascii=False)
        handle.write('\n')
    lines = ['| uid | tech | lit | herowear group | slot | wear.pak placement |',
             '|---|---|---|---|---|---|']
    for row in rows:
        placement = census.get(row['wear_group'], {}).get('placement', {})
        lines.append('| %d | %s | %s | %s | %s | %s |' % (
            row['uid'], row['tech'] or '-', row['lit'] or '-',
            row['wear_group'] or '-', row['wear_slot'] or '-',
            ', '.join('%s (%d)' % (k, v) for k, v in placement.items()) or '-'))
    with open(os.path.join(out_dir, 'wear-appearance.md'), 'w',
              encoding='utf-8') as handle:
        handle.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    for key, sheet in sheets.items():
        print(key, sheet['sheet'], sheet['montage'], sheet['frame'],
              'seq', sheet['seq_values'], '->', sheet['saved_frame'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
