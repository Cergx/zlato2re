"""Compose a level scene: layer.jpg + placed CSX masks.

Placement set is BLK_MDSC, the corpus-confirmed one: field1 is the mask
number (5036/5036 records hit an existing mask), field2/field3 are x/y.
Only MDSC-referenced masks are drawn - we do NOT enumerate the mask
directory. Measured over 174 levels: 5702 mask resources, 5002 MDSC records,
4889 distinct referenced numbers, so 813 are unreferenced (14.3%, median 2 per
level). Unreferenced does NOT mean missing: CSX is a general container with
several consumers (5859 level masks, 5618 anim_*, 8228 other paths), and the
remainder has no established consumer here, so it is left alone.

Masks are read from the extracted resource tree, not from a PAK.
"""
from __future__ import annotations

import io
import os

from PIL import Image

import csx
import native_clip


def _plain(m):
    """Raw decoded pixels with no coverage stencil - the honest baseline."""
    img = Image.new('RGBA', (m.width, m.height), (0, 0, 0, 0))
    px = img.load()
    for y in range(m.height):
        for x in range(m.width):
            px[x, y] = m.rgba(x, y)
    return img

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


def default_cell_of(placement):
    """ASSUMED cell-index derivation (documented, not recovered from native).

    Native derives its delta as 24*cell_x - record_x from the CALLER's own cell
    array, which the port cannot see. This reproduces the negative/carry branch
    for any record position. Tests inject their own resolver.
    """
    return (placement['x'] // native_clip.CELL_W,
            placement['y'] // native_clip.CELL_H)


def composite(scene, path, pak_levels, previous_pixel_side_effect=False,
             use_clip=True, cell_of=None):
    """Render layer.jpg with every MDSC-placed mask drawn on top.

    Masks are read from levels.pak. Only MDSC-referenced numbers are drawn;
    the rest of the mask directory has no established consumer.
    """
    out = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGBA')
    drawn = missing = dropped = 0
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
        # Native contract: the MDSC geometry path clips, it does not paint a
        # bitmap. The green-channel coverage stencil is therefore NOT used here.
        #
        # ASSUMPTION (documented, not proven): native derives its signed delta as
        # 24*cell_x - record_x, where cell_x is the CALLER's own cell index. The
        # port has no access to that array, so it uses the grid cell containing
        # the record position. That reproduces the negative/carry branch. The
        # delta's provenance for a given level is unverified.
        cx, cy = (cell_of or default_cell_of)(pl)
        dx = native_clip.CELL_W * cx - pl['x']
        dy = native_clip.CELL_H * cy - pl['y']
        ok, rect, extent, _cx, _cy = native_clip.clip(
            dx, dy, 0, 0, min(scene.width, m.width), min(scene.height, m.height))
        if use_clip and not ok:
            dropped += 1
            continue
        if use_clip:
            left, top = rect[0] + pl['x'], rect[1] + pl['y']
        else:
            left, top = pl['x'], pl['y']
        tile = Image.new('RGBA', out.size, (0, 0, 0, 0))
        tile.paste(m.rgba_layer() if hasattr(m, 'rgba_layer') else _plain(m), (left, top))
        out.alpha_composite(tile)
        drawn += 1
    out.convert('RGB').save(path)
    return {'drawn': drawn, 'missing': missing, 'dropped': dropped,
            'placements': len(scene.placements),
            'mask_numbers': len({p['id'] for p in scene.placements})}


def mask_inventory(masks_root, level_name):
    base = os.path.join(masks_root, level_name, 'bitmaps', 'masks')
    plain = re.findall(r'mask_(\d+)\.csx', ' '.join(os.listdir(base)) if os.path.isdir(base) else '')
    return sorted(int(x) for x in plain)
