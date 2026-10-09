"""Disassemble Server.dll at a real VA, with correct PE mapping and rel32 targets.

Reusable for every instruction-level question in this project. Hand-decoding
x86 from a hex dump produced two wrong claims in one session, so instruction
readings MUST come from here.

Usage:
    python tools/dis.py 0x14041900 [count]
    python tools/dis.py 0x14041900 400 --find 0x14088de0
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
from capstone import CS_ARCH_X86, CS_MODE_32, Cs

PATH = resolve_host_path("authoritative_zlato2", must_exist=True) / "Server.dll"


def load():
    data = open(PATH, 'rb').read()
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    nsec = struct.unpack_from('<H', data, pe + 6)[0]
    opt = pe + 24
    magic = struct.unpack_from('<H', data, opt)[0]
    base = struct.unpack_from('<I', data, opt + 28)[0]
    secs = []
    so = opt + struct.unpack_from('<H', data, pe + 20)[0]
    for i in range(nsec):
        o = so + 40 * i
        name = data[o:o + 8].rstrip(b'\x00').decode('ascii', 'replace')
        vs, va, rs, rp = struct.unpack_from('<IIII', data, o + 8)
        secs.append((name, va, vs, rp, rs))
    return data, base, secs


def va_to_off(base, secs, va):
    rva = va - base
    for _n, sva, _vs, srp, srs in secs:
        if sva <= rva < sva + srs:
            return srp + (rva - sva)
    return None


def disasm(base, secs, data, va, count=120, find=None):
    off = va_to_off(base, secs, va)
    if off is None:
        raise SystemExit('VA 0x%08X is not inside any raw-backed section' % va)
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.detail = False
    ins = list(md.disasm(data[off:off + 4096], va))
    for i in ins[:count]:
        if find and ('0x%x' % find) not in i.op_str.lower():
            continue
        extra = ''
        if i.mnemonic in ('call', 'jmp') and i.op_str.startswith('0x'):
            extra = '   ; -> VA 0x%08X' % int(i.op_str, 16)
        print('0x%08X  %-8s %-34s%s' % (i.address, i.mnemonic, i.op_str, extra))


if __name__ == '__main__':
    data, base, secs = load()
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    disasm(base, secs, data, va, n)
