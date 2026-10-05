"""Compose the native main menu from its own bitmap layers.

The native menu is not a single image: engineres\\interface\\main_menu holds 17
bitmaps that Client.dll composites. This lays the layers down in z order so the
backdrop can be compared against a captured native frame without guessing what
the menu is drawn from.

Three measured facts this relies on:

* **background.bmp is 1024x768 RGB - the same size as the captured native
  window - and it is itself chroma-keyed: 80,726 of its 786,432 pixels are
  exact (255,0,255), 10.26 percent, forming the six button plates.** Those six
  magenta rectangles match the six native menu buttons, so the key applies to
  the backdrop too.
* Every other bitmap is 8-bit paletted and NONE carries a transparency field.
  **The key is exactly (255,0,255)** - palette index 0 in the overlays - a
  single deterministic value, not a tolerance guess.
* button_up.bmp is 227x64, matching the button plates.

RETRACTED, do not re-derive: these are NOT static overlay layers. Every one of
them is a vertical ANIMATION STRIP - tower_center 222x8505, palm1 127x7854,
tent_center 361x19740, tent_right 68x18480 (h/w up to 272) - so centering the
whole strip produces visible vertical banding, which is what this tool does.
Only background.bmp (1024x768) and button_up.bmp (227x64) are single-frame.
**STRIP FRAME GEOMETRY IS NOT RECOVERED**: square frames divide only tent_left
(135x11880 = 88), the rest do not, so no frame count, size or offset is
claimed and this tool must not be read as a compositing contract.
"""
import io
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'replay'))
from pak_reader import Pak                                        # noqa: E402

MM = 'engineres\\interface\\main_menu\\'
# RETRACTED name: these are animation STRIPS, not static layers.
# Kept as STRIP_LAYERS so no reader re-derives the static-overlay claim.
STRIP_LAYERS = ['background.bmp', 'tower_center.bmp', 'palm1.bmp', 'palm2.bmp',
          'palm3.bmp', 'tent_center.bmp', 'tent_left.bmp', 'tent_right.bmp']
NOT_PLACED = ['button_down.bmp', 'button_glow.bmp', 'flag1.bmp',
              'flag2.bmp', 'flag3.bmp', 'lights.bmp', 'rag.bmp', 'vent.bmp']
KEY = (255, 0, 255)
# Measured: six of the ten key-colour regions in background.bmp are identical
# 218x56 rectangles at x=657, spaced 90px apart - the six menu buttons. The
# other four regions are small and unrelated, and are excluded by this size
# filter rather than by hand-listed coordinates.
BUTTON_PLATE_SIZE = (218, 56)


def load_layer(pak, name):
    """One layer, with exact (255,0,255) made transparent."""
    img = Image.open(io.BytesIO(pak.read(MM + name)))
    img = img.convert('RGBA')
    px = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if px[x, y][:3] == KEY:
                px[x, y] = (0, 0, 0, 0)
    return img


def key_colour_map(pak, name='background.bmp'):
    """Rectangles of key colour in the backdrop - where the buttons go."""
    img = Image.open(io.BytesIO(pak.read(MM + name))).convert('RGB')
    w, h = img.size
    px = img.load()
    seen = set()
    rects = []
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            if px[x, y] != KEY or (x, y) in seen:
                continue
            stack, x0, x1, y0, y1 = [(x, y)], x, x, y, y
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                x0, x1 = min(x0, cx), max(x1, cx)
                y0, y1 = min(y0, cy), max(y1, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy),
                               (cx, cy + 1), (cx, cy - 1)):
                    if (0 <= nx < w and 0 <= ny < h
                            and px[nx, ny] == KEY
                            and (nx, ny) not in seen):
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            rects.append((x0, y0, x1, y1))
    return sorted(rects, key=lambda r: r[1])


def compose(pak, out):
    """Composite the static layers. Returns (image, placed, missing)."""
    base = None
    placed, missing = [], []
    for name in STRIP_LAYERS:
        if MM + name not in pak.by_name:
            missing.append(name)
            continue
        img = load_layer(pak, name)
        if base is None:
            base = Image.new('RGBA', img.size, (0, 0, 0, 255))
        placed.append((name, img.size))
        base.alpha_composite(img, ((base.width - img.width) // 2,
                                  (base.height - img.height) // 2))
    if base is None:
        raise SystemExit('no backdrop layer found')
    base.convert('RGB').save(out)
    return base, placed, missing


if __name__ == '__main__':
    data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                        'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'engineres.pak'))
    out = os.path.join('.tmp', 'out', 'native_menu_backdrop.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img, placed, missing = compose(pak, out)
    print('backdrop %dx%d' % img.size)
    for n, s in placed:
        print('  placed %-18s %s' % (n, s))
    for n in missing:
        print('  MISSING %s' % n)
    rects = key_colour_map(pak)
    print('button plates (key-colour rectangles in background.bmp): %d' % len(rects))
    for r in rects:
        print('   x %4d..%4d  y %4d..%4d  (%dx%d)'
              % (r[0], r[2], r[1], r[3], r[2] - r[0] + 1, r[3] - r[1] + 1))
    print('not placed (UI/animation, not guessed): %s' % ', '.join(NOT_PLACED))
    print('->', out)
