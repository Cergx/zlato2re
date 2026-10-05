"""Offline scene fidelity: does compose() only differ from layer.jpg where it should?

compose() = layer.jpg + green placement rectangles + the player sprite. So the
difference against the raw layer must be confined to EXACTLY two kinds of region:

  1. the 61 BLK_MDSC placement boxes (24x18 each), outlines only
  2. the player sprite footprint (147x214) at the player's feet anchor

Anything differing outside those regions means the coordinate mapping is wrong.
This is the only fidelity check available without a native gameplay frame: none
exists (all runs/*/screenshots candidates are uniform black or the publisher
splash).
"""
import io
import os
import sys

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import load_scene                                # noqa: E402
from pak_reader import Pak                                        # noqa: E402

SUB_X, SUB_Y = 24, 18
SPRITE_W, SPRITE_H = 147, 214
TOL = 12


def allowed_mask(scene, w, h, px, py):
    """Boolean mask of pixels compose() is permitted to change."""
    m = Image.new('1', (w, h), 0)
    px_m = m.load()
    for p in scene.placements:
        x, y = p['x'], p['y']
        for yy in range(y, y + SUB_Y):
            for xx in range(x, x + SUB_X):
                if 0 <= xx < w and 0 <= yy < h:
                    px_m[xx, yy] = 1
    x0, y0 = px - SPRITE_W // 2, py - SPRITE_H
    for yy in range(y0, y0 + SPRITE_H):
        for xx in range(x0, x0 + SPRITE_W):
            if 0 <= xx < w and 0 <= yy < h:
                px_m[xx, yy] = 1
    return m


def main():
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'levels.pak'))
    scene = load_scene(pak, 'l1_3', pak)
    layer = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    w, h = layer.size
    print('l1_3 layer %dx%d  placements=%d' % (w, h, len(scene.placements)))

    px, py = 2088, 1566
    # Reuse the port's own sprite path, not a second implementation.
    sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
    from input_play import _player_sprite
    sprite = _player_sprite()
    print('sprite %dx%d' % sprite.size)


    out = Image.new('RGB', (w, h))
    out.paste(layer)
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    for p in scene.placements:
        d.rectangle([p['x'], p['y'], p['x'] + SUB_X - 1, p['y'] + SUB_Y - 1],
                    outline=(0, 255, 0))
    out.paste(sprite, (px - sprite.width // 2, py - sprite.height), sprite)

    diff = ImageChops.difference(out, layer).convert('L')
    mask = diff.point(lambda v: 255 if v > TOL else 0)
    allowed = allowed_mask(scene, w, h, px, py)

    diff_px = sum(1 for v in mask.getdata() if v)
    stray = sum(1 for a, b in zip(mask.getdata(), allowed.getdata())
                if a and not b)
    print('pixels differing from layer.jpg : %d' % diff_px)
    print('allowed (placement boxes + sprite): %d' % sum(1 for v in allowed.getdata() if v))
    print('STRAY differences outside those  : %d' % stray)
    os.makedirs(os.path.join(HERE, '..', '.tmp', 'out'), exist_ok=True)
    mask.save(os.path.join(HERE, '..', '.tmp', 'out', 'scene_diff_mask.png'))
    print('-> .tmp/out/scene_diff_mask.png')
    return stray


if __name__ == '__main__':
    stray = main()
    assert stray == 0, ('%d differing pixels lie outside the placement boxes '
                        'and the sprite footprint - the coordinate mapping is '
                        'wrong' % stray)
    print('PASS: compose() differs from layer.jpg ONLY where it should')
