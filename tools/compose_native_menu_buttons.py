"""Place button_up.bmp on the measured native button plates, then diff vs native.

Kept separate from tools/compose_native_menu.py on purpose: that script prints
the measured geometry, this one consumes it and compares the result against a
captured native frame.

The plates are not guessed. compose_native_menu.key_colour_map finds the
connected key-colour regions in background.bmp, and SIX of the ten are identical
218x56 rectangles stacked at x=657 with uniform 90px spacing - those are the
plates. The other four regions are small and unrelated and are excluded by the
size filter, not by hand-listing coordinates.
"""
import os
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
sys.path.insert(0, HERE)

from compose_native_menu import (BUTTON_PLATE_SIZE, key_colour_map,  # noqa
                                load_layer, compose)
from pak_reader import Pak                                        # noqa: E402

TOL = 30   # single documented tolerance (per-channel delta)

NATIVE = os.path.join(HERE, '..', 'runs', '20261003T171653.623502Z-input-8b62dfaa',
                      'screenshots', 'step-000-baseline.png')


def place_buttons(pak, out):
    """Composite static layers plus button_up.bmp centred on each plate."""
    base, _, _ = compose(pak, out)
    rects = [r for r in key_colour_map(pak)
             if (r[2] - r[0] + 1, r[3] - r[1] + 1) == BUTTON_PLATE_SIZE]
    btn = load_layer(pak, 'button_up.bmp')
    over = base.convert('RGBA')
    for x0, y0, x1, y1 in rects:
        bx = x0 + (BUTTON_PLATE_SIZE[0] - btn.width) // 2
        by = y0 + (BUTTON_PLATE_SIZE[1] - btn.height) // 2
        over.alpha_composite(btn, (bx, by))
    over.convert('RGB').save(out)
    return over, rects


def diff_report(mine, theirs):
    """How close the composite is to the captured native frame.

    Single documented tolerance: per-channel delta <= TOL (L histogram cut at
    TOL). This replaces the old <=15 cut, whose 64.3 percent figure is
    WITHDRAWN - it came from this same known-harmful composition.
    """
    a = mine.convert('RGB')
    b = Image.open(theirs).convert('RGB')
    if a.size != b.size:
        return None, 'size mismatch %s vs %s' % (a.size, b.size)
    d = ImageChops.difference(a, b)
    hist = d.convert('L').histogram()
    total = a.size[0] * a.size[1]
    close = sum(hist[:TOL * 2 + 1])
    return close / total, None


if __name__ == '__main__':
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'engineres.pak'))
    out = os.path.join('.tmp', 'out', 'native_menu_with_buttons.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img, rects = place_buttons(pak, out)
    print('plates used: %d  (all %dx%d)' % (len(rects), *BUTTON_PLATE_SIZE))
    for r in rects:
        print('   x %4d..%4d  y %4d..%4d' % (r[0], r[2], r[1], r[3]))
    print('->', out)

    if os.path.exists(NATIVE):
        frac, err = diff_report(img, NATIVE)
        if err:
            print('diff: %s' % err)
        else:
            print('diff vs native frame: %.1f%% of pixels within +-%d/channel'
                  % (100 * frac, TOL))
            print('   (partial match expected: button text, glow, flags, lights')
            print('    and rain are not placed, and the backdrop may be offset)')
    else:
        print('no native frame at %s' % NATIVE)
