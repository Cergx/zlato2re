"""Corpus-wide zero-stray check: every level that has a layer.jpg.

The single-level result (l1_3, zero strays) is a spot check. This runs the same
assertion over every level in levels.pak and reports the totals, so the claim
is a corpus contract rather than one example.

Per level this calls the REAL product path `input_play.compose()` - it used to
carry its own inline copy of that drawing, which meant it certified a parallel
implementation rather than the port. Every differing pixel must fall inside a
placement box or the sprite footprint. Anything outside means the f2/f3
coordinate mapping is wrong for that level.

NOTE: debug placement rectangles are opt-in now (debug=False by default), so a
normal compose() adds only the player sprite. The baseline moved when that
default was introduced; both numbers are recorded in AUTONOMOUS_RE_STATE.md.

The per-pixel loop is done with numpy-style band maths via PIL point ops where
possible; for speed the allowed mask is built once per level and compared.
"""
import io
import os
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import Player, load_scene                      # noqa: E402
from input_play import compose                                   # noqa: E402
from pak_reader import Pak                                        # noqa: E402

SUB_X, SUB_Y = 24, 18
TOL = 12


def level_names(pak):
    out = []
    for e in pak.entries:
        n = e.name.replace('/', '\\')
        if n.lower().startswith('levels\\lvl\\') and n.lower().endswith('.lvl'):
            out.append(n[len('levels\\lvl\\'):-4])
    return sorted(set(out))


def allowed_mask(scene, w, h, px, py, sw, sh):
    m = Image.new('1', (w, h), 0)
    p = m.load()
    for pl in scene.placements:
        for yy in range(pl['y'], pl['y'] + SUB_Y):
            for xx in range(pl['x'], pl['x'] + SUB_X):
                if 0 <= xx < w and 0 <= yy < h:
                    p[xx, yy] = 1
    for yy in range(py - sh, py):
        for xx in range(px - sw // 2, px - sw // 2 + sw):
            if 0 <= xx < w and 0 <= yy < h:
                p[xx, yy] = 1
    return m


def check(pak, name, sprite):
    scene = load_scene(pak, name, pak)
    if scene.lightmap_bytes is None:
        return None
    layer = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    w, h = layer.size
    # Place the player on the first placement that is on-map, else centre.
    px, py = (w // 2, h // 2)
    for pl in scene.placements:
        if 0 <= pl['x'] < w and 0 <= pl['y'] < h:
            px, py = pl['x'] + SUB_X // 2, pl['y'] + SUB_Y // 2
            break

    # THE REAL PRODUCT PATH, not a local copy of it.
    # debug=True so the tool still verifies PLACEMENT GEOMETRY - with debug=False
    # only the sprite differs from layer.jpg and the placement half of the allowed
    # mask would be vacuous. The markers are opt-in, so asking for them is explicit.
    out = compose(scene, Player(scene, px, py), sprite, debug=True)

    mask = ImageChops.difference(out, layer).convert('L')
    mask = mask.point(lambda v: 255 if v > TOL else 0)
    allowed = allowed_mask(scene, w, h, px, py, sprite.width, sprite.height)
    diff_px = 0
    stray = 0
    for a, b in zip(mask.getdata(), allowed.getdata()):
        if a:
            diff_px += 1
            if not b:
                stray += 1
    return diff_px, stray, len(scene.placements)


def main():
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'levels.pak'))
    sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
    from input_play import _player_sprite
    sprite = _player_sprite()

    names = level_names(pak)
    checked = passed = skipped = 0
    bad = []
    total_diff = 0
    for i, n in enumerate(names):
        try:
            r = check(pak, n, sprite)
        except Exception as exc:
            bad.append((n, 'ERROR %r' % (exc,)))
            continue
        if r is None:
            skipped += 1
            continue
        diff_px, stray, nplace = r
        checked += 1
        total_diff += diff_px
        if stray == 0:
            passed += 1
        else:
            bad.append((n, '%d stray pixels' % stray))
        if (i + 1) % 25 == 0:
            print('  ...%d/%d levels, %d zero-stray so far' % (i + 1, len(names), passed))
    print()
    print('levels in archive      : %d' % len(names))
    print('checked (has layer.jpg): %d' % checked)
    print('skipped (no layer.jpg) : %d' % skipped)
    print('ZERO STRAY             : %d' % passed)
    print('total differing pixels : %d' % total_diff)
    if bad:
        print('FAILURES (%d):' % len(bad))
        for n, why in bad[:20]:
            print('   %-14s %s' % (n, why))
        return 1
    print()
    print('PASS: every checked level differs from its layer.jpg ONLY inside the')
    print('      placement boxes and the sprite footprint')
    return 0


if __name__ == '__main__':
    sys.exit(main())
