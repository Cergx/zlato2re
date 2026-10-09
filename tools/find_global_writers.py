"""Where is the global pointer at 0x14088DC4 WRITTEN?

Reads are uninteresting - it is a world-state singleton used 303 times. The
constructor is the site that STORES into it. Decodes only instructions whose
decoded memory operand displacement is exactly 0x88DC4 and that WRITE it.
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
TEXT = (0x1000, 0x739B6)          # .text raw range
GLOBAL = 0x14088DC4   # capstone reports the FULL VA as mem.disp, not the RVA
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = True

va, vs = TEXT
pat = struct.pack('<I', GLOBAL)
kinds = Counter()
examples = {}
for m in re.finditer(re.escape(pat), b):
    if not (va <= m.start() < va + vs):
        continue
    for start in range(max(va, m.start() - 12), m.start() + 1):
        ins = list(md.disasm(b[start:start + 12], BASE + start))
        if not ins:
            continue
        i = ins[0]
        if not (start <= m.start() and m.start() + 4 <= start + i.size):
            continue
        for op in i.operands:
            if op.type != capstone.x86.X86_OP_MEM or op.mem.disp != GLOBAL:
                continue
            kind = 'WRITE' if (op.access & capstone.CS_AC_WRITE) else 'READ'
            # Capstone mis-decodes some alignments into `add [ecx+disp], ah`;
            # keep only accesses that name the absolute address directly.
            if kind == 'WRITE' and 'ecx +' in i.op_str:
                kind = 'MISALIGNED'
            kinds[kind] += 1
            examples.setdefault(kind, []).append(
                (i.address, '%s %s' % (i.mnemonic, i.op_str)))
        break

print('touching 0x%X:' % GLOBAL, dict(kinds))
for kind in ('WRITE', 'MISALIGNED'):
    ex = examples.get(kind, [])
    print('\n%s (%d), first 12:' % (kind, len(ex)))
    for a, t in ex[:12]:
        print('  0x%X  %s' % (a, t))
