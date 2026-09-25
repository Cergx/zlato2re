import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-454a60-context-owner-contract-20260916.json"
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

assert "68 0c 38 05 00" in row(0x42CB6B)
assert "e8 67 64 fd ff" in row(0x42CB70)
assert "a3 60 4a 45 00" in row(0x42CB97)
assert "81 c1 08 30 04 00" in row(0x41277B)
assert "68 08 01 00 00" in row(0x41278B)
assert "05 08 b4 04 00" in row(0x4127AA)
assert "68 80 00 00 00" in row(0x4127AF)
assert "68 08 01 00 00" in row(0x4127B4)
assert "e8 83 f8 ff ff" in row(0x4127CC)
assert "8b 0d 60 4a 45 00" in row(0x42D959)
assert "e8 a0 14 00 00" in row(0x42D967)
assert "c7 05 60 4a 45 00 00 00 00 00" in row(0x42D96C)

publication = [line for line in text.splitlines() if "a3 60 4a 45 00" in line.lower()]
zeroing = [line for line in text.splitlines() if "c7 05 60 4a 45 00 00 00 00 00" in line.lower()]
assert len(publication) == 1
assert len(zeroing) == 1
assert data["result"] == "454a60_global_context_owner_and_lifecycle_proven"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "global": "0x00454A60",
    "allocation_size": "0x5380C",
    "publish_writers": len(publication),
    "release_zero_writers": len(zeroing),
    "reset": "0x00412054",
})
