"""Score candidate strip frame heights against the captured native frame.

The menu layers are vertical animation strips whose frame geometry is unknown.
Rather than assume a divisor, SEARCH: for each strip, take its topmost frame
under every candidate height, place it at the strip's natural position, and
score the resulting match against the native frame. The correct height should
stand out sharply; if nothing wins clearly, the honest answer is that the
geometry is not recoverable offline and the search stops.

Score = fraction of pixels within +-15/channel over the strip's own footprint.
"""
import io
import os
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
sys.path.insert(0, HERE)

from compose_native_menu import MM, load_layer                 # noqa: E402
from pak_reader import Pak                                        # noqa: E402

NATIVE = os.path.join(HERE, '..', 'runs', '20261003T171653.623502Z-input-8b62dfaa',
                      'screenshots', 'step-000-baseline.png')
STRIP = 'tower_center.bmp'
TOL = 15


def candidates(h, lo=8, hi=1400):
    """Every divisor, plus near-divisors (a strip may carry a header)."""
    out = set()
    for d in range(lo, min(hi, h)):
        if h % d == 0:
            out.add(d)
        if h % d in (0, 1, 2, 3):
            out.add(d)
    return sorted(out)


def score_frame(strip, nat, x0, y0, h):
    """Match fraction of the strip's top frame at (x0,y0) with height h."""
    if h <= 0 or y0 + h > strip.height or x0 + strip.width > nat.width:
        return None
    patch = strip.crop((0, 0, strip.width, h)).convert('RGB')
    region = nat.crop((x0, y0, x0 + strip.width, y0 + h))
    d = ImageChops.difference(patch, region).convert('L')
    close = sum(d.histogram()[:TOL * 2 + 1])
    return close / float(strip.width * h)


def main():
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'engineres.pak'))
    nat = Image.open(NATIVE).convert('RGB')
    strip = load_layer(pak, STRIP)
    print('%s  %dx%d   native %s' % (STRIP, strip.width, strip.height, nat.size))

    hs = candidates(strip.height)
    results = []
    for h in hs:
        for y0 in (0,):
            s = score_frame(strip, nat, (nat.width - strip.width) // 2, y0, h)
            if s is not None:
                results.append((s, h))
    results.sort(reverse=True)
    print('candidates tried: %d' % len(results))
    for s, h in results[:8]:
        print('   h=%-5d match=%.1f%%' % (h, 100 * s))
    if results:
        best = results[0][0]
        runner = results[1][0] if len(results) > 1 else 0.0
        spread = best - results[-1][0]
        print('best %.1f%% vs runner-up %.1f%%' % (100 * best, 100 * runner))
        print('spread max-min = %.1f points over %d candidates'
              % (100 * spread, len(results)))
        print('verdict: %s'
              % ('SHARP WIN' if best > runner * 1.15 + 0.02 else 'NO CLEAR WINNER'))

        # Control: a deliberately WRONG strip must land in the same band. If it
        # does, the search has no discriminating power, so "no winner" means
        # the method is blind rather than the geometry being subtle.
        ctrl = []
        for h in candidates(strip.height):
            s2 = score_frame(load_layer(pak, 'palm3.bmp'), nat,
                             (nat.width - strip.width) // 2, 0, h)
            if s2 is not None:
                ctrl.append(s2)
        ctrl.sort(reverse=True)
        print('control, deliberately wrong strip palm3: best %.1f%%  spread %.1f'
              % (100 * ctrl[0], 100 * (ctrl[0] - ctrl[-1])))
        print('   -> %s'
              % ('METHOD IS BLIND - control scores like the real search'
                 if ctrl[0] > best * 0.9 else 'search does discriminate'))
    else:
        print('no candidate produced a score')


if __name__ == '__main__':
    main()
