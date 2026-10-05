"""Find the level of the native gameplay frame, with proper controls.

Three earlier level claims were all refuted, for one recurring reason: the layer was
squashed across aspect ratios and the native frame was matched with its UI and
sprites still on top. This does it correctly:

  * crops are taken at NATIVE aspect and resized, never squashed
  * the target is the UNOCCLUDED top-left of the native frame - the minimap,
    action bar and dialogue panel are excluded
  * the two levels already refuted by eye (l1_3, l2_2_1) run as CONTROLS, so a
    candidate only means something if it beats the controls by a wide margin
"""
import io
import os
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import load_scene                                # noqa: E402
from pak_reader import Pak                                        # noqa: E402

NATIVE = os.path.join(HERE, '..', 'evidence-adjacent', 'native_gameplay.png')
# Unoccluded region of the native frame: excludes the minimap (top-right),
# the action bar (bottom strip) and the dialogue panel (lower centre).
TARGET_BOX = (0, 0, 512, 400)
CANDIDATES = ['l2_2_1', 'tl27', 'l4_2_1', 'l18_2', 'l10_2_1']
CONTROLS = ['l1_3', 'l2_2_1']          # both refuted by eye
TOL = 16
CROP_WIDTHS = (400, 600, 800)


def best_match(layer, tgt):
    """Best match% over scale-preserving 4:3 crops of the layer."""
    w, h = layer.size
    best = (0.0, None)
    for cw in CROP_WIDTHS:
        ch = int(round(cw * 3 / 4.0))
        if ch > h or cw > w:
            continue
        step_x, step_y = max(4, cw // 10), max(4, ch // 10)
        for y in range(0, h - ch + 1, step_y):
            for x in range(0, w - cw + 1, step_x):
                crop = layer.crop((x, y, x + cw, y + ch)).convert('L').resize(tgt.size)
                d = ImageChops.difference(crop, tgt)
                score = sum(d.histogram()[:TOL]) / float(tgt.size[0] * tgt.size[1])
                if score > best[0]:
                    best = (score, (cw, x, y))
    return best


def main():
    nat = Image.open(NATIVE).convert('L')
    tgt = nat.crop(TARGET_BOX)
    print('native target %s (unoccluded region)' % (tgt.size,))
    lv = Pak(os.path.join(HERE, '..', 'runtime', 'original-game', 'Data', 'levels.pak'))

    def score(name):
        try:
            scene = load_scene(lv, name, lv)
            if scene.lightmap_bytes is None:
                return None
            return best_match(Image.open(io.BytesIO(scene.lightmap_bytes)), tgt)
        except Exception as exc:
            print('  %-10s ERROR %r' % (name, exc))
            return None

    print('\nCONTROLS (both refuted by eye - these define the noise floor):')
    ctrl = {}
    for n in CONTROLS:
        r = score(n)
        if r:
            ctrl[n] = r[0]
            print('  %-10s best=%.1f%%  crop=%s' % (n, 100 * r[0], r[1]))
    floor = max(ctrl.values()) if ctrl else 0.0

    print('\nCANDIDATES:')
    rows = []
    for n in CANDIDATES:
        r = score(n)
        if r:
            rows.append((r[0], n, r[1]))
    rows.sort(reverse=True)
    for sc, n, c in rows:
        flag = '  <-- beats controls' if sc > floor * 3 + 0.02 else ''
        print('  %-10s best=%.1f%%  crop=%s%s' % (n, 100 * sc, c, flag))

    print('\nnote: a high score still needs a visual check - the controls prove the')
    print('metric rejects a wrong level, not that the top hit is right.')


if __name__ == '__main__':
    main()