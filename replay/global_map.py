"""Static PORT_ONLY view of recovered GoldenLand global-map resources.

The script records expose pin coordinates/keys and region string IDs. This
renderer presents those assets only; pin anchors, magenta-key compositing,
region-font behavior, current location, selection, routes, and area transfers
are not established as native behavior.
"""
import io
import os
import re

from PIL import Image, ImageDraw

from host_data import pak_data_dir
from pak_reader import Pak
from sound_map import load_locimages, load_region_names, load_region_texts
from ui_font import ui_font

_KEY_COLOR = (255, 0, 255)
_MAP_BACKGROUND = 'engineres\\globalmap\\map_visible.bmp'
_MAP_PIN_PREFIX = 'engineres\\globalmap\\pictures\\'
_REGION_SCRIPT = 'scripts\\globalmap\\region_names.scr'


def _open_paks(scripts_pak, engine_resources, sdb_pak):
    if (scripts_pak is not None and engine_resources is not None
            and sdb_pak is not None):
        return scripts_pak, engine_resources, sdb_pak
    base = pak_data_dir()
    if scripts_pak is None:
        scripts_pak = Pak(os.path.join(base, 'scripts.pak'))
    if engine_resources is None:
        engine_resources = Pak(os.path.join(base, 'engineres.pak'))
    if sdb_pak is None:
        sdb_pak = Pak(os.path.join(base, 'sdb.pak'))
    return scripts_pak, engine_resources, sdb_pak


def _region_font_color(scripts_pak):
    text = scripts_pak.read(_REGION_SCRIPT).decode('cp1251', 'replace')
    match = re.search(
        r'(?m)^\s*font_color:\s*(\d+)\s+(\d+)\s+(\d+)\s*$', text)
    if match is None:
        raise ValueError('region_names.scr has no parseable font_color')
    color = tuple(int(component) for component in match.groups())
    if any(component > 255 for component in color):
        raise ValueError('region_names.scr font_color is outside RGB range')
    return color


def _paste_keyed_pin(canvas, icon, position):
    """Use exact magenta as a preview-only matte; native blit is unknown."""
    icon = icon.convert('RGB')
    pixels = icon.load()
    mask = Image.new('L', icon.size, 255)
    mask_pixels = mask.load()
    for y in range(icon.height):
        for x in range(icon.width):
            if pixels[x, y] == _KEY_COLOR:
                mask_pixels[x, y] = 0
    canvas.paste(icon, position, mask)


def render_static_global_map(
        scripts_pak=None, engine_resources=None, scale=2, sdb_pak=None):
    """Return a static preview with strict packaged region-name joins.

    `region_names.scr` IDs resolve only through the exact
    `sdb\\user_interface.sdb` member. Missing or ambiguous text refuses the
    render; font, label placement, pin matte, and map interaction remain
    PORT_ONLY or UNKNOWN.
    """
    if not isinstance(scale, int) or isinstance(scale, bool) or scale < 1:
        raise ValueError('scale must be a positive integer')
    scripts_pak, engine_resources, sdb_pak = _open_paks(
        scripts_pak, engine_resources, sdb_pak)
    background = Image.open(io.BytesIO(
        engine_resources.read(_MAP_BACKGROUND))).convert('RGB')
    width, height = background.size

    pin_names = {name.casefold(): name for name in engine_resources.by_name}
    pins = load_locimages(scripts_pak)
    for level, x, y, image_key in pins:
        path = (_MAP_PIN_PREFIX + image_key + '.bmp').casefold()
        actual_path = pin_names.get(path)
        if actual_path is None:
            raise KeyError('no global-map pin art for %s (%s)' %
                           (level, image_key))
        icon = Image.open(io.BytesIO(engine_resources.read(actual_path)))
        if x < 0 or y < 0 or x + icon.width > width or y + icon.height > height:
            raise ValueError('global-map pin is outside the background: %s' % level)
        _paste_keyed_pin(background, icon, (x, y))

    regions = load_region_names(scripts_pak)
    region_texts = load_region_texts(
        sdb_pak, (string_id for _x, _y, string_id in regions))
    color = _region_font_color(scripts_pak)
    if not pins or not regions:
        raise ValueError('global-map resource records are empty')
    if any(x < 0 or y < 0 or x >= width or y >= height
           for x, y, _string_id in regions):
        raise ValueError('global-map region label is outside the background')

    if scale != 1:
        preview = background.resize(
            (width // scale, height // scale), Image.Resampling.NEAREST)
    else:
        preview = background
    draw = ImageDraw.Draw(preview)
    font = ui_font(10)
    for x, y, string_id in regions:
        draw.text((x // scale, y // scale), region_texts[string_id],
                  fill=color, font=font)
    return preview
