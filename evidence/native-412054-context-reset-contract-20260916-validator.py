import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-412054-context-reset-contract-20260916.json"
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

assert "33 c0" in row(0x412054)
assert "89 94 08 08 01 00 00" in row(0x412058)
assert "89 94 08 14 02 00 00" in row(0x41205F)
assert "89 94 08 20 03 00 00" in row(0x412066)
assert "89 94 08 2c 04 00 00" in row(0x41206D)
assert "05 30 04 00 00" in row(0x412074)
assert "3d 00 30 04 00" in row(0x412079)
assert "c7 81 00 30 04 00 00 00 00 00" in row(0x412080)
assert "c7 81 04 30 04 00 ff ff ff ff" in row(0x41208A)
assert "c3" in row(0x412094)

callers = [line for line in text.splitlines() if "calll\t0x412054" in line.lower()]
assert len(callers) == 5
for address in (0x4127CC, 0x4185AB, 0x418926, 0x42CA15, 0x42EE47):
    assert "calll\t0x412054" in row(address)

assert data["result"] == "412054_resets_exactly_0x400_context_entries_proven"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "reset": "0x00412054",
    "groups": 0x43000 // 0x430,
    "entries": 0x400,
    "direct_callers": len(callers),
    "metadata": ["+0x43000=0", "+0x43004=-1"],
})
