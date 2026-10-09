"""Find code that indexes the .data descriptor around 0x140790E0.

Byte-scanning for the literal VA failed because a base+index walk never
mentions it. This does a LINEAR sweep with capstone from each function
boundary and looks for memory operands whose address lands in the descriptor
range, including indexed forms.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
import capstone

SERVER_DLL = resolve_host_path("authoritative_zlato2", must_exist=True) / "Server.dll"
SEC = {'.text': (0x1000, 0x739B6), '.text1': (0x75000, 0x112C)}
BASE = 0x14000000
TARGET_LO, TARGET_HI = 0x140790E0, 0x14079130   # the descriptor neighbourhood


def load():
    return open(SERVER_DLL, 'rb').read()


def linear_instructions(b):
    """Yield (va, insn) from a linear sweep of .text, resyncing at junk."""
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = False
    va, vs = SEC['.text']
    end = va + vs
    cur = va
    while cur < end:
        chunk = b[cur:min(cur + 0x400, end)]
        got = False
        for i in md.disasm(chunk, BASE + cur):
            yield i
            got = True
        if not got:
            cur += 1
        else:
            cur = i.address + len(i.bytes) - BASE
            if cur <= va:
                cur = va + 1


def main():
    b = load()
    hits = []
    for i in linear_instructions(b):
        for tok in i.op_str.replace('[', ' ').replace(']', ' ').split(','):
            t = tok.strip().rstrip(']')
            if not t.lower().startswith('0x'):
                continue
            try:
                v = int(t, 16)
            except ValueError:
                continue
            if TARGET_LO <= v <= TARGET_HI:
                hits.append((i.address, i.mnemonic, i.op_str))
                break
    print('linear sweep: %d instructions touching 0x%X-0x%X'
          % (len(hits), TARGET_LO, TARGET_HI))
    for a, m, o in hits[:20]:
        print('  0x%X  %-22s %s' % (a, m, o))


if __name__ == '__main__':
    main()