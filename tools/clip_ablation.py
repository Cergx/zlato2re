"""Isolate the effect of native_clip on the corpus render.

A single run cannot attribute the change: the total moves the moment the
coverage stencil is removed, whether or not the clip does anything. So run both
arms with the stencil OFF in each:

  A  stencil OFF, clip UNWIRED  (use_clip=False)  -> baseline
  B  stencil OFF, clip WIRED    (use_clip=True)   -> measured

Only B - A isolates the clip.
"""
import os
import sys

sys.path.insert(0, 'replay')

from PIL import Image

from compositor import composite
from pak_reader import Pak
from scene_render import load_scene

PAK = os.path.join('runtime', 'original-game', 'Data', 'levels.pak')
SAMPLE = 25


def total(pak, use_clip):
    names = sorted({e.name for e in pak.entries if e.name.lower().endswith('.lvl')})
    n = diff = drawn = dropped = 0
    for name in names[:SAMPLE]:
        lvl = name.split(chr(92))[-1][:-4]
        try:
            scene = load_scene(pak, lvl, pak)
        except Exception:
            continue
        if not scene.placements or scene.lightmap_bytes is None:
            continue
        out = 'evidence-adjacent/_ablation_%s.png' % lvl
        r = composite(scene, out, pak, use_clip=use_clip)
        base = Image.open(out).convert('L')
        ref = Image.open(__import__('io').BytesIO(scene.lightmap_bytes)).convert('L')
        diff += sum(1 for a, b in zip(base.getdata(), ref.getdata()) if a != b)
        drawn += r['drawn']
        dropped += r['dropped']
        n += 1
    return n, diff, drawn, dropped


def main():
    pak = Pak(PAK)
    print('stencil is OFF in both arms')
    na, da, dra, dropa = total(pak, False)
    print('A baseline (clip UNWIRED): levels=%d differing=%d drawn=%d dropped=%d'
          % (na, da, dra, dropa))
    nb, db, drb, dropb = total(pak, True)
    print('B measured (clip WIRED)  : levels=%d differing=%d drawn=%d dropped=%d'
          % (nb, db, drb, dropb))
    print('DELTA attributable to native_clip: differing %+d, drawn %+d, dropped %+d'
          % (db - da, drb - dra, dropb - dropa))


if __name__ == '__main__':
    main()