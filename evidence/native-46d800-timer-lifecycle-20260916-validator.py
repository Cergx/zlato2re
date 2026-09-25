import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d800-timer-lifecycle-20260916.json"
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
assert "b9 00 d8 46 00" in row(0x42C96A)
assert "e8 dc c6 fd ff" in row(0x42C96F)
assert "b9 00 d8 46 00" in row(0x42C980)
assert "e8 de c6 fd ff" in row(0x42C985)
assert "b9 00 d8 46 00" in row(0x42DE7D)
assert "e8 69 b1 fd ff" in row(0x42DE82)
assert "e8 43 b1 fd ff" in row(0x42DE8C)
assert "b9 00 d8 46 00" in row(0x42DE9A)
assert "e8 4c b1 fd ff" in row(0x42DE9F)
assert "68 00 d8 46 00" in row(0x42DEB1)
assert "ff 50 10" in row(0x42DEB6)
assert "68 00 d8 46 00" in row(0x42DEC1)
assert "ff 50 10" in row(0x42DEC6)
assert data["result"] == "46d800_timer_update_precedes_receiver_slot10_proven"
print({
    "status": "passed",
    "cleanup": "0x0042C96A -> 0x00409050",
    "updates": ["0x0042DE7D", "0x0042DE9A"],
    "receiver_dispatch": ["0x0042DEB1", "0x0042DEC1"],
    "ordering": "update_then_slot10",
})
