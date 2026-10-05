"""Identify which level the native gameplay frame shows, by GEOMETRY.

A name match locates the asset, never the level - character scripts and dialogue
sets are shared across levels, which already misled this project twice. Only the
rendered room identifies the level.

The native frame is a SMALL ENCLOSED STONE INTERIOR with bookshelves, tables and a
lectern. So the signature is: a bright floor filling most of the frame, walls on the
upper-left/upper-right, and black beyond. l1_3 is refuted - it is a large complex
with a circular chamber and corridors.

Scored per level on the downscaled layer: brightness profile and how much of the
frame is lit floor versus black surround.
"""
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import load_scene                                # noqa: E402
from pak_reader import Pak                                        # noqa: E402

SMALL = (128, 96)


def signature(img):
    """(lit fraction, mean luminance, row/col profile) for a downscaled layer."""
    small = img.convert('L').resize(SMALL)
    px = list(small.getdata())
    lit = sum(1 for v in px if v > 24)
    mean = sum(px) / float(len(px))
    # bottom-heavy vs top-heavy: a room's floor is lower in frame
    rows = [sum(small.getpixel((x, y)) for x in range(SMALL[0])) / SMALL[0]
            for y in range(0, SMALL[1], 6)]
    return lit / float(len(px)), mean, rows


def main():
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'levels.pak'))
    nat = Image.open(os.path.join(HERE, '..', 'evidence-adjacent',
                                  'native_gameplay.png')).convert('RGB')
    n_lit, n_mean, n_rows = signature(nat)
    print('NATIVE frame      lit=%.3f mean=%6.1f' % (n_lit, n_mean))
    print('  row profile:', ' '.join('%4.0f' % v for v in n_rows))

    rows = []
    for e in pak.entries:
        n = e.name.replace('/', '\\')
        if not (n.lower().startswith('levels\\lvl\\') and n.lower().endswith('.lvl')):
            continue
        name = n[len('levels\\lvl\\'):-4]
        try:
            scene = load_scene(pak, name, pak)
            if scene.lightmap_bytes is None:
                continue
            img = Image.open(io.BytesIO(scene.lightmap_bytes))
        except Exception:
            continue
        lit, mean, prof = signature(img)
        # distance in the two features that characterise a small lit room
        d = abs(lit - n_lit) * 3.0 + abs(mean - n_mean) / 120.0
        rows.append((d, name, lit, mean))
    rows.sort()
    print()
    print('closest 15 levels by (lit fraction, mean luminance):')
    for d, name, lit, mean in rows[:15]:
        print('  d=%.3f  %-14s lit=%.3f mean=%6.1f' % (d, name, lit, mean))
    print()
    print('NOTE: lit/mean alone is weak - a room and a corridor can match. The next')
    print('step is to render the top candidates and compare visually.')


if __name__ == '__main__':
    main()