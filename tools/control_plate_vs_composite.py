"""Control: does the composite actually beat the bare backdrop?

The 64.3% composite was built from a model now known to be wrong (the other
layers are animation strips, centered whole). Before recording any figure,
measure the bare background.bmp against the same native frame. If the composite
is WORSE than the bare plate, the extra work is actively harmful and must not be
recorded as progress - the honest baseline is the plate alone.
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
TOL = 30   # single documented tolerance, matching the evidence entry


def agreement(a, b):
    if a.size != b.size:
        return None
    d = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).convert('L')
    return sum(d.histogram()[:TOL * 2 + 1]) / float(a.size[0] * a.size[1])


def main():
    data = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
    pak = Pak(os.path.join(data, 'engineres.pak'))
    nat = Image.open(NATIVE).convert('RGB')

    plate_keyed = load_layer(pak, 'background.bmp')       # magenta removed
    plate_raw = Image.open(io.BytesIO(pak.read(MM + 'background.bmp'))).convert('RGB')

    comp_path = os.path.join(HERE, '..', '.tmp', 'out',
                             'native_menu_with_buttons.png')
    comp = Image.open(comp_path).convert('RGB') if os.path.exists(comp_path) else None

    results = [('bare plate, key NOT removed', agreement(plate_raw, nat)),
               ('bare plate, key removed', agreement(plate_keyed.convert('RGB'), nat))]
    if comp:
        results.append(('composite (strips centered whole) + buttons', agreement(comp, nat)))

    for name, v in results:
        print('%-40s %s' % (name, 'n/a' if v is None else '%.1f%%' % (100 * v)))

    keyed = results[1][1]
    if comp and keyed is not None:
        c = results[2][1]
        print()
        print('composite vs bare plate: %+.1f points -> %s'
              % (100 * (c - keyed),
                 'composite is WORSE, extra layers are harmful'
                 if c < keyed else 'composite is better'))


if __name__ == '__main__':
    main()
