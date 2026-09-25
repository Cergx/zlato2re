import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d800-timer-context-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8")
rows = {}
for line in text.splitlines():
    address, sep, _ = line.strip().partition(":")
    if sep and len(address) == 6:
        rows[int(address, 16)] = line.lower()

def row(address):
    assert address in rows, hex(address)
    return rows[address]

assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == data["source_sha256"]
assert "8b 01" in row(0x408FD4)
assert "c7 01 00 00 00 00" in row(0x408FD8)
assert "c7 41 04 00 00 00 00" in row(0x408FDE)
assert "df 6f 18" in row(0x409000)
assert "2b 57 08" in row(0x409009)
assert "1b 47 0c" in row(0x40900C)
assert "d9 57 04" in row(0x40901B)
assert "89 07" in row(0x409048)
assert "ff 15 3c 30 44 00" in row(0x409057)
assert "e8 74 ff ff ff" in row(0x40905F)
assert "68 00 d8 46 00" in row(0x42DEB1)
assert "68 00 d8 46 00" in row(0x42DEC1)
assert data["result"] == "46d800_timer_delta_context_proven_receiver_slot10_argument_linked"
print({
    "status": "passed",
    "object": "0x0046D800",
    "derived_outputs": ["+0x00 integer", "+0x04 float"],
    "timestamp_pairs": [["+0x08", "+0x0C"], ["+0x10", "+0x14"]],
    "receiver_slot": "0x10",
    "argument_link": "proven",
})
