import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-42ee0c-context-destructor-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"

data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8")
rows = {}
for line in text.splitlines():
    if ":" in line:
        address, _, _ = line.strip().partition(":")
        if len(address) == 6:
            rows[int(address, 16)] = line.lower()

def row(address):
    assert address in rows, hex(address)
    return rows[address]

assert "55" in row(0x42EE0C)
assert "89 4d e8" in row(0x42EE33)
assert "89 4d ec" in row(0x42EE36)
assert "e8 08 32 fe ff" in row(0x42EE47)
assert "8d 90 08 b4 04 00" in row(0x42EE5B)
assert "68 80 00 00 00" in row(0x42EE61)
assert "68 08 01 00 00" in row(0x42EE66)
assert "8d 90 08 30 04 00" in row(0x42EE79)
assert "e8 4c 88 00 00" in row(0x42EE8A)
assert "8b 45 08" in row(0x42EE8F)
assert "a8 01" in row(0x42EE92)
assert "50" in row(0x42EE99)
assert "e8 0d 41 fd ff" in row(0x42EE9A)
assert "e8 a0 14 00 00" in row(0x42D967)
assert "c7 05 60 4a 45 00 00 00 00 00" in row(0x42D96C)
assert "8b 7c 24 08" in row(0x402FAD)
assert "e8 88 44 03 00" in row(0x402FC9)
assert "a1 08 dd 47 00" in row(0x437462)
assert "6a 00" in row(0x4374AE)
assert "ff 35 04 dd 47 00" in row(0x4374B0)
assert "ff 15 68 31 44 00" in row(0x4374B6)
assert "c2 04 00" in row(0x42EEB0)

assert data["result"] == "42ee0c_context_destructor_releases_children_and_owner_proven"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "destructor": "0x0042EE0C",
    "child_regions": 2,
    "child_count_each": 0x80,
    "owner_release": "0x00402FAC->0x00437456",
    "global_clear": "0x0042D96C",
})
