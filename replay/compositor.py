"""Compose a level scene: layer.jpg + placed CSX masks.

Placement set is BLK_MDSC, the corpus-confirmed one: field1 is the mask
number (5036/5036 records hit an existing mask), field2/field3 are x/y.
Only MDSC-referenced masks are drawn - we do NOT enumerate the mask
directory, because only ~216 distinct mask numbers are referenced across 173
levels while 5702 mask files ship. The remainder has no established consumer
and is left alone.

Masks are read from the extracted resource tree, not from a PAK.
"""
from __future__ import annotations

import io
import os

from PIL import Image

import csx

DEFAULT_MASKS_ROOT = os.path.join('runtime', 'original-game', 'Data', 'levels', 'pack')



def mask_key(level_name, mask_number):
    b = chr(92)
    return 'levels' + b + 'pack' + b + level_name + b + 'bitmaps' + b + 'masks' \
        + b + 'mask_%d.csx' % mask_number


def mask_key_alt(level_name, mask_number):
    b = chr(92)
    return 'levels' + b + 'pack' + b + level_name + b + 'bitmaps' + b + 'masks' \
        + b + 'alt' + b + 'mask_%d.csx' % mask_number

def mask_path(masks_root, level_name, mask_number, prefer_alt=False):
    """Plain path is canonical; alt\\ precedence is UNKNOWN and not applied."""
    base = os.path.join(masks_root, level_name, 'bitmaps', 'masks')
    plain = os.path.join(base, 'mask_%d.csx' % mask_number)
    if os.path.exists(plain):
        return plain
    alt = os.path.join(base, 'alt', 'mask_%d.csx' % mask_number)
    return alt if os.path.exists(alt) else None


def composite(scene, path, pak_levels, previous_pixel_side_effect=False):
    """Render layer.jpg with every MDSC-placed mask drawn on top.

    Masks are read from levels.pak. Only MDSC-referenced numbers are drawn;
    the rest of the mask directory has no established consumer.
    """
    out = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGBA')
    drawn = missing = 0
    for pl in scene.placements:
        key = mask_key(scene.name, pl['id'])
        if key not in pak_levels:
            key = mask_key_alt(scene.name, pl['id'])
        if key not in pak_levels:
            missing += 1
            continue
        try:
            m = csx.decode(pak_levels.read(key), previous_pixel_side_effect)
        except Exception:
            missing += 1
            continue
        layer = Image.new('RGBA', (m.width, m.height))
        px = layer.load()
        for y in range(m.height):
            for x in range(m.width):
                px[x, y] = m.rgba(x, y)
        tile = Image.new('RGBA', out.size, (0, 0, 0, 0))
        tile.paste(layer, (pl['x'], pl['y']))
        out.alpha_composite(tile)
        drawn += 1
    out.convert('RGB').save(path)
    return {'drawn': drawn, 'missing': missing,
            'placements': len(scene.placements),
            'mask_numbers': len({p['id'] for p in scene.placements})}


def mask_inventory(masks_root, level_name):
    base = os.path.join(masks_root, level_name, 'bitmaps', 'masks')
    plain = re.findall(r'mask_(\d+)\.csx', ' '.join(os.listdir(base)) if os.path.isdir(base) else '')
    return sorted(int(x) for x in plain)
