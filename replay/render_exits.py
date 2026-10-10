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


def render_exits(levels_pak, level_name, out_path, scripts_pak=None,
                 persons_pak=None):
    """Render triggers + statics. Returns (path, dots, statics)."""
    from PIL import Image, ImageDraw

    from scene_render import load_scene
    from tdsc_reader import load_tdsc
    from travel import transition_resources

    scene = load_scene(levels_pak, level_name,
                       levels_pak if scripts_pak is None else scripts_pak,
                       persons_pak=persons_pak)
    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % level_name)
    import io
    out = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    key = 'levels\\lvl\\' + level_name + '.lvl'
    records = load_tdsc(levels_pak, key)
    transitions = transition_resources(levels_pak, level_name)
    draw = ImageDraw.Draw(out)
    dots = []
    for _p1, _p2, x, y, _num, name in records:
        is_exit = name in transitions
        color = EXIT_GREEN if is_exit else TRIGGER_RED
        if 0 <= x < out.width and 0 <= y < out.height:
            draw.ellipse([x - _MARK_RADIUS, y - _MARK_RADIUS,
                          x + _MARK_RADIUS, y + _MARK_RADIUS],
                         outline=color, width=2)
            dots.append((name, x, y, 'exit' if is_exit else 'trigger'))
    from sdsc_reader import load_sdsc
    statics = []
    for _kind, _sub, _a, x, y, name in load_sdsc(levels_pak, key):
        if 0 <= x < out.width and 0 <= y < out.height:
            draw.rectangle([x - _MARK_RADIUS, y - _MARK_RADIUS,
                            x + _MARK_RADIUS, y + _MARK_RADIUS],
                           outline=STATIC_BLUE, width=2)
            statics.append((name, x, y))
    out.save(out_path)
    return out_path, tuple(dots), tuple(statics)
