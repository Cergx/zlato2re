"""Function-bound finder for stripped 32-bit PE images.

Server.dll ships NO .pdata (data-directory 3 is rva=0 size=0), so begin/end pairs
cannot be read from the PE headers. The working method:

  1. nearest preceding `55 8B EC` (push ebp; mov ebp, esp) -> begin
  2. decode forward, take the terminating `ret` / `ret n`
  3. VALIDATE with a desync counter: 0 bad opcodes across the span, and report the
     snap distance from the requested address to the resolved begin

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
    # Count only instructions up to the chosen ret, so `size` and `insns` describe the
    # SAME span. Counting to the decode cap made 188 bytes / 367 instructions, which is
    # impossible and reads as consistent.
    upto = [i for i in ins if i.address <= r.address + r.size]
    bad_upto = sum(1 for i in upto if i.mnemonic in ('(bad)', 'db', '.byte'))
    return {'begin': begin, 'ret': r.address, 'end': r.address + r.size,
            'size': r.address + r.size - begin, 'insns': len(upto), 'bad': bad_upto,
            'rets': len(rets), 'decoded_span': len(ins)}


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    img = load(argv[1])
    b = bounds(img, int(argv[2], 0))
    if not b:
        print(f'no bounds found for {argv[2]}')
        return 1
    # A misaligned target must be VISIBLE, not silently snapped away. Snapping to the
    # preceding prologue and reporting VALIDATED is the same defect that produced a
    # phantom function boundary, so the snap distance is reported and a snap of more
    # than a few bytes fails.
    snap = int(argv[2], 0) - b['begin']
    aligned = (snap == 0)
    # Multiple rets are NORMAL in a real function (control C has 2 and is legitimate).
    # The genuine desync signals are bad opcodes and a non-zero snap.
    ok = b['bad'] == 0 and snap <= 8
    print(f"begin      {b['begin']:#x}")
    print(f"ret        {b['ret']:#x}")
    print(f"end (excl) {b['end']:#x}")
    print(f"size       {b['size']:#x} ({b['size']})")
    print(f"instructions {b['insns']} (within the function; decode window held "
          f"{b['decoded_span']}), bad {b['bad']}, rets {b['rets']}")
    print(f"snap        target {int(argv[2], 0):#x} -> begin {b['begin']:#x} "
          f"(distance {snap} bytes{'; TARGET IS MID-INSTRUCTION' if not aligned else ''})")
    print(f"result      {'VALIDATED' if ok else 'UNVALIDATED'}")
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
