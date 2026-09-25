import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-454a48-vtable-slot-abi-20260916.json"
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
assert "8b 0d 48 4a 45 00" in row(0x42DE66)
assert "8b 01" in row(0x42DE6C)
assert "ff 10" in row(0x42DE6E)
assert "8b 0d 48 4a 45 00" in row(0x42DEB9)
assert "8b 01" in row(0x42DEBF)
assert "68 00 d8 46 00" in row(0x42DEC1)
assert "ff 50 10" in row(0x42DEC6)
assert "8b 0d 48 4a 45 00" in row(0x42DF18)
assert "e8 6d 1e fe ff" in row(0x42DF1E)
assert data["result"] == "454a48_vtable_slots_0_and_10_abi_proven_targets_open"
print({
    "status": "passed",
    "receiver": "0x00454A48",
    "slot_0": {"args_visible": 0},
    "slot_10": {"args_visible": 1, "argument": "0x0046D800"},
    "targets": "open",
})
