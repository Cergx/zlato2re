"""Section-mapped PE loader for GoldenLand static analysis.

Lesson 38: a VA used as a file index returns EMPTY, not an error. This happened five
times (0x4450B8, 0x481788, 0x48113C, 0x411410, 0x411554) because every throwaway
script re-implemented va2off inline. Import this instead of hand-typing offsets.
"""
import struct
from pathlib import Path

PE32PLUS = 0x20B
RET_N = 0xC3
RET_IMM16 = 0xC2
PAD = (0x90, 0xCC)   # 0x00 must NOT count as padding: it eats the immediate of `ret imm16`
                      # (c2 08 00), making prev_insn_end_ok reject genuine entries like 0x413018


def load(path):
    """Return PeImage. Always use .va2off(); never index data with a VA."""
    return PeImage(Path(path).read_bytes())


class PeImage:
    def __init__(self, data):
        self.data = data
        self.image_base = 0
        self.sections = []   # (name, vsize, sva, rsize, raw)
        self._parse()

    def _parse(self):
        d = self.data
        if d[:2] != b'MZ':
            raise ValueError('not an MZ image')
        e_lfanew = struct.unpack_from('<I', d, 0x3C)[0]
        if d[e_lfanew:e_lfanew + 4] != b'PE\0\0':
            raise ValueError('no PE signature')
        coff = e_lfanew + 4
        nsec = struct.unpack_from('<H', d, coff + 2)[0]
        optsz = struct.unpack_from('<H', d, coff + 16)[0]
        opt = coff + 20
        magic = struct.unpack_from('<H', d, opt)[0]
        self.image_base = struct.unpack_from('<I' if magic != PE32PLUS else '<Q', d, opt + 28)[0]
        sh = opt + optsz
        for i in range(nsec):
            o = sh + 40 * i
            name = d[o:o + 8].rstrip(b'\0').decode('ascii', 'replace')
            vsize, sva = struct.unpack_from('<II', d, o + 8)
            rsize, raw = struct.unpack_from('<II', d, o + 16)
            self.sections.append((name, vsize, sva, rsize, raw))

    def _raw_span(self, va):
        """Return file offset, available bytes, section raw start and name."""
        r = va - self.image_base
        for name, vsize, sva, rsize, raw in self.sections:
            if sva <= r < sva + max(vsize, rsize):
                delta = r - sva
                if delta >= rsize:
                    raise ValueError(
                        f'VA {va:#x} (rva {r:#x}) is not file-backed in section '
                        f'{name} (raw size {rsize:#x})')
                off = raw + delta
                if not (0 <= off < len(self.data)):
                    raise ValueError(
                        f'VA {va:#x} -> offset {off:#x} outside file '
                        f'(len {len(self.data):#x}) in section {name}')
                available = min(rsize - delta, len(self.data) - off)
                return off, available, raw, name
        raise ValueError(f'VA {va:#x} (rva {r:#x}) maps to no section; base {self.image_base:#x}')

    def va2off(self, va, size=1):
        """Map file-backed bytes at VA to an offset; reject virtual-only tails."""
        if size < 1:
            raise ValueError(f'file-backed byte size must be positive, got {size}')
        off, available, _raw, name = self._raw_span(va)
        if size > available:
            raise ValueError(
                f'VA {va:#x} size {size:#x} exceeds file-backed bytes '
                f'in section {name} (available {available:#x})')
        return off

    def u32(self, va):
        return struct.unpack_from('<I', self.data, self.va2off(va, 4))[0]

    def prev_insn_end_ok(self, va):
        """True if VA plausibly begins a function.

        Test the ret FORM directly rather than walking backwards byte-by-byte. The
        backward walk fails on `c2 08 00` (ret imm16): after skipping 0x90/0xCC padding
        it lands ON the 0x00 of the immediate, so data[k] == 0x08, not 0xC2 - and a
        genuine entry like 0x413018 gets rejected. Removing 0x00 from PAD was
        necessary but not sufficient.

        Candidates are harvested from real call targets in current analysis, so this
        is a secondary sanity check, not the definition of a function.
        """
        o, _available, raw_start, _name = self._raw_span(va)
        d = self.data
        # `c3` immediately before, or `c2` at o-3 (ret imm16 = 3 bytes), allowing nop padding
        for back in (1, 2, 3, 4, 5, 6):
            if back > o - raw_start:
                break
            k = o - back
            if d[k] == RET_N:
                return True
            if d[k] == RET_IMM16 and back >= 3:
                return True
        return False

    def decode_terminated(self, va, cs, max_bytes=0x600, max_insns=200):
        """Disassemble from va; return (body, ended_at_ret).

        A leaf whose decode does NOT reach a ret is unclassified, not FIXED: the
        earlier 0x411554 miscount came from reading a truncated window as complete.
        """
        o, available, _raw, _name = self._raw_span(va)
        body = list(cs.disasm(self.data[o:o + min(max_bytes, available)], va))
        for n, ins in enumerate(body[:max_insns], 1):
            if ins.mnemonic in ('ret', 'retn', 'retf'):
                return body[:n], True
        return body[:max_insns], False

    def describe(self):
        out = [f'base={self.image_base:#x} len={len(self.data):#x}']
        for s in self.sections:
            out.append('  ' + ' '.join(f'{x:#x}' if isinstance(x, int) else x for x in s))
        return '\n'.join(out)


if __name__ == '__main__':
    import sys
    print(load(sys.argv[1]).describe())