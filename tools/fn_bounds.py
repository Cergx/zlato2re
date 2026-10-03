"""Function-bound finder for stripped 32-bit PE images.

Server.dll ships NO .pdata (data-directory 3 is rva=0 size=0), so begin/end pairs
cannot be read from the PE headers. The working method:

  1. nearest preceding `55 8B EC` (push ebp; mov ebp, esp) -> begin
  2. decode forward, take the terminating `ret` / `ret n`
  3. VALIDATE with a desync counter: 0 bad opcodes across the span and exactly 1 ret

Step 3 is what makes the result trustworthy. A decode that starts mid-instruction
almost always yields stray rets or bad opcodes, so "1 ret, 0 bad opcodes" is a
positive control rather than an inference from adjacency.

Usage:  python tools/fn_bounds.py <image> <target_va>
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from capstone import Cs, CS_ARCH_X86, CS_MODE_32  # noqa: E402
from tools.pe_map import load  # noqa: E402

PROLOGUE = b'\x55\x8b\xec'
BACK_WINDOW = 0x4000
MAX_SPAN = 0x20000


def fo(img, va):
    """VA -> file offset, via section VIRTUAL extent (not raw size)."""
    for s in img.sections:
        _, vsz, sva, rsz, sptr = s[0], s[1], s[2], s[3], s[4]
        if img.image_base + sva <= va < img.image_base + sva + max(vsz, rsz):
            return sptr + (va - img.image_base - sva)
    raise ValueError(f'VA {va:#x} is not mapped')


def va(img, off):
    for s in img.sections:
        _, vsz, sva, rsz, sptr = s[0], s[1], s[2], s[3], s[4]
        if sptr <= off < sptr + max(vsz, rsz):
            return img.image_base + sva + (off - sptr)
    raise ValueError(f'offset {off:#x} is not mapped')


def find_begin(img, target):
    hi = fo(img, target) + len(PROLOGUE)
    i = img.data.rfind(PROLOGUE, max(0, hi - BACK_WINDOW), hi)
    return va(img, i) if i >= 0 else None


def bounds(img, target):
    begin = find_begin(img, target)
    if begin is None:
        return None
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    off = fo(img, begin)
    # Stop at the NEXT prologue: that is the function's far side, so the validation
    # counters describe the function rather than the whole decode window.
    nxt = img.data.find(PROLOGUE, off + len(PROLOGUE))
    span = (nxt - off) if nxt > 0 else MAX_SPAN
    ins = list(md.disasm(img.data[off:off + span], begin))
    bad = sum(1 for i in ins if i.mnemonic in ('(bad)', 'db', '.byte'))
    rets = [i for i in ins if i.mnemonic.startswith('ret')]
    if not rets:
        return None
    r = rets[0]
    return {'begin': begin, 'ret': r.address, 'end': r.address + r.size,
            'size': r.address + r.size - begin, 'insns': len(ins), 'bad': bad, 'rets': len(rets)}


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    img = load(argv[1])
    b = bounds(img, int(argv[2], 0))
    if not b:
        print(f'no bounds found for {argv[2]}')
        return 1
    ok = b['bad'] == 0 and b['rets'] == 1
    print(f"begin      {b['begin']:#x}")
    print(f"ret        {b['ret']:#x}")
    print(f"end (excl) {b['end']:#x}")
    print(f"size       {b['size']:#x} ({b['size']})")
    print(f"instructions {b['insns']}, bad {b['bad']}, rets {b['rets']} -> "
          f"{'VALIDATED' if ok else 'UNVALIDATED'}")
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
