"""Which instructions touch [reg+0x256C], and which of them STORE?

Scans .text with capstone from each offset that contains the disp32, keeping
only decodings that actually cover the disp32 field, then classifies by whether
the instruction reads or writes that memory operand.
"""
import re
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
import capstone

SERVER_DLL = resolve_host_path("authoritative_zlato2", must_exist=True) / "Server.dll"
b = open(SERVER_DLL, 'rb').read()
BASE = 0x14000000
TEXT = (0x1000, 0x739B6)
DISP = struct.pack('<I', 0x256C)
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = True

va, vs = TEXT
hits = Counter()
examples = {}
for m in re.finditer(re.escape(DISP), b):
    if not (va <= m.start() < va + vs):
        continue
    for start in range(max(va, m.start() - 12), m.start() + 1):
        ins = list(md.disasm(b[start:start + 12], BASE + start))
        if not ins:
            continue
        i = ins[0]
        end_off = start + i.size
        if start <= m.start() and m.start() + 4 <= end_off:
            for op in i.operands:
                if op.type != capstone.x86.X86_OP_MEM:
                    continue
                if op.mem.disp != 0x256C:
                    continue
                kind = 'WRITE' if (op.access & capstone.CS_AC_WRITE) else 'READ'
                hits[kind] += 1
                examples.setdefault(kind, []).append(
                    (i.address, '%s %s' % (i.mnemonic, i.op_str)))
            break

print('instructions touching [reg+0x256C]:', dict(hits))
for kind in ('WRITE', 'READ'):
    print('\n%s sites (%d):' % (kind, hits.get(kind, 0)))
    for a, t in examples.get(kind, [])[:10]:
        print('  0x%X  %s' % (a, t))
