"""Render level trigger positions over the port's scene layer.

TDSC coordinates are pixel space (SEF cell positions times PERSON_UNIT
match their ranges). Dots are drawn at stored (x, y): green for TDSC
records whose resource has is_transition in the level SEF, red for the
rest. Projection beyond pixel plotting is not claimed.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EXIT_GREEN = (0, 200, 0)
TRIGGER_RED = (255, 0, 0)
STATIC_BLUE = (80, 140, 255)
_MARK_RADIUS = 8


def load_exit_markers(levels_pak, level_name):
    """Return source-pixel TDSC triggers/exits and SDSc statics."""
    from tdsc_reader import load_tdsc
    from travel import transition_resources
    from sdsc_reader import load_sdsc

    key = 'levels\\lvl\\' + level_name.lower() + '.lvl'
    transitions = transition_resources(levels_pak, level_name.lower())
    dots = tuple(
        (name, x, y, 'exit' if name in transitions else 'trigger')
        for _p1, _p2, x, y, _num, name in load_tdsc(levels_pak, key))
    statics = tuple(
        (name, x, y)
        for _kind, _sub, _a, x, y, name in load_sdsc(levels_pak, key))
    return dots, statics


def overlay_exit_markers(image, dots, statics, scale=1):
    """Draw source-pixel positions on a scene preview rendered at ``scale``."""
    from PIL import ImageDraw

    scale = max(1, int(scale))
    radius = max(1, _MARK_RADIUS // scale)
    draw = ImageDraw.Draw(image)
    for _name, x, y, kind in dots:
        px, py = x // scale, y // scale
        if 0 <= px < image.width and 0 <= py < image.height:
            color = EXIT_GREEN if kind == 'exit' else TRIGGER_RED
            draw.ellipse([px - radius, py - radius, px + radius, py + radius],
                         outline=color, width=1 if scale > 1 else 2)
    for _name, x, y in statics:
        px, py = x // scale, y // scale
        if 0 <= px < image.width and 0 <= py < image.height:
            draw.rectangle([px - radius, py - radius, px + radius, py + radius],
                           outline=STATIC_BLUE, width=1 if scale > 1 else 2)
    return image


def render_exits(levels_pak, level_name, out_path, scripts_pak=None,
                 persons_pak=None):
    """Render triggers + statics. Returns (path, dots, statics)."""
    from PIL import Image

    from scene_render import load_scene

    scene = load_scene(levels_pak, level_name,
                       levels_pak if scripts_pak is None else scripts_pak,
                       persons_pak=persons_pak)
    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % level_name)
    import io
    out = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    dots, statics = load_exit_markers(levels_pak, level_name)
    overlay_exit_markers(out, dots, statics)
    visible_dots = tuple(
        dot for dot in dots
        if 0 <= dot[1] < out.width and 0 <= dot[2] < out.height)
    visible_statics = tuple(
        static for static in statics
        if 0 <= static[1] < out.width and 0 <= static[2] < out.height)
    out.save(out_path)
    return out_path, visible_dots, visible_statics
