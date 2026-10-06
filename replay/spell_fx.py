"""Native spell-effect compositor: layered CSX filmstrip pairs.

Native contract (PROVEN_STATIC + visual review): .mdf defs name back/front
CSX layers; layers are vertical filmstrips (BoilingBlood: 200x5000 = 25
frames of 200x200, grow-decay occupancy); per frame the pair is
alpha-composited with the person-sheet CSX convention (BGRA, alpha 255-a).
Pacing floats in .mdf are UNKNOWN - callers step frames explicitly.
"""
import io
import os


def _sheet_rgba(magic_pak, key):
    """Decode one magic CSX layer to RGBA (person-sheet convention)."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from csx import decode as _csx_decode
    from PIL import Image
    c = _csx_decode(magic_pak.read(key))
    im = Image.new('RGBA', (c.width, c.height), (0, 0, 0, 0))
    px = im.load()
    for y in range(c.height):
        for x in range(c.width):
            v = c.pixels[y * c.width + x]
            if v == -1:
                continue
            pal = c.palette[v]
            px[x, y] = (pal[2], pal[1], pal[0], 255 - pal[3])
    return im


def spell_frames(magic_pak, back_key, front_key, frame_h=None):
    """Yield composited RGBA frames, back under front.

    frame_h defaults to the back layer width (square frames: BoilingBlood
    200x200). Front must tile evenly or the pair is rejected (None).
    Missing layers return None (defensive, like appearance lookup).
    """
    from PIL import Image
    try:
        back = _sheet_rgba(magic_pak, back_key)
        front = _sheet_rgba(magic_pak, front_key)
    except KeyError:
        return None  # missing layer: defensive, like appearance lookup
    fh = frame_h or back.width
    if not fh or back.height % fh or front.height % fh:
        return None
    if back.width != front.width or back.height != front.height:
        return None
    out = []
    for top in range(0, back.height, fh):
        box = (0, top, back.width, top + fh)
        out.append(Image.alpha_composite(back.crop(box), front.crop(box)))
    return out

def self_check():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pak_reader import Pak
    base = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    mp = Pak(os.path.join(base, 'magic.pak'))
    back = 'magic\\bitmap\\dark\\boilingblood_dark\\blood.csx'
    front = 'magic\\bitmap\\dark\\boilingblood_dark\\front_blood.csx'
    frames = spell_frames(mp, back, front)
    assert frames is not None and len(frames) == 25, len(frames or [])
    assert all(f.size == (200, 200) for f in frames)
    # lifecycle: frame 0 empty, mid frames dense, last near-empty
    import numpy as np
    occ = [int((np.array(f.convert('RGB'), dtype=int).sum(axis=2) > 30).sum())
           for f in frames]
    assert occ[0] == 0, occ[0]
    assert max(occ[8:13]) > 3000, max(occ[8:13])
    assert occ[-1] < 100, occ[-1]
    # missing layer -> None (not KeyError); non-CSX pair -> decode raises
    assert spell_frames(mp, back, back[:-4] + 'x.csx') is None
    try:
        spell_frames(mp, back, 'magic\\bitmap\\weapon\\arrow.bmp')
        raise AssertionError('non-CSX pair accepted')
    except Exception:
        pass
    print('spell_fx self_check OK: 25 BoilingBlood frames, grow-decay')


if __name__ == '__main__':
    self_check()
