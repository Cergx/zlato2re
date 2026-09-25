import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-454a48-runtime-vtable-contract-20260916.json"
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
assert "68 d4 65 19 00" in row(0x42D650)
assert "e8 63 3c fe ff" in row(0x42D670)
assert "a3 48 4a 45 00" in row(0x42D678)
assert "8b 0d 48 4a 45 00" in row(0x42DE66)
assert "8b 01" in row(0x42DE6C)
assert "ff 10" in row(0x42DE6E)
assert "8b 0d 48 4a 45 00" in row(0x42DEB9)
assert "8b 01" in row(0x42DEBF)
assert "ff 50 10" in row(0x42DEC6)
assert "8b 0d 48 4a 45 00" in row(0x42DF18)
assert "e8 6d 1e fe ff" in row(0x42DF1E)
assert "c7 45 00 c8 13 48 00" in row(0x4112E3)
assert data["result"] == "454a48_object_runtime_dispatch_vtable_proven_runtime_population_open"
print({
    "status": "passed",
    "object_global": "0x00454A48",
    "constructor": "0x004112D8",
    "indirect_slots": ["0x00", "0x10"],
    "runtime_population": "required_by_static_dispatch",
    "raw_image_table": "not_final_runtime_contents",
})
