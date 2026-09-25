import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-411e80-child-cleanup-callback-20260916.json"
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

assert "ff 55 14" in row(0x43771D)
assert "29 75 08" in row(0x437717)
assert "ff 4d 10" in row(0x437712)
assert "c2 10 00" in row(0x437740)
assert "53" in row(0x411E84)
assert "8b d9" in row(0x411E85)
assert "8b 44 24 08" in row(0x411E8E)
assert "a8 01" in row(0x411E92)
assert "53" in row(0x411E96)
assert "e8 10 11 ff ff" in row(0x411E97)
assert "c2 04 00" in row(0x411E9E)
assert "c7 01 c8 13 48 00" in row(0x411E78)
assert "68 80 1e 41 00" in row(0x42EE53)
assert "68 80 00 00 00" in row(0x42EE61)
assert "68 08 01 00 00" in row(0x42EE66)
assert "52" in row(0x42EE6B)
assert "e8 6a 88 00 00" in row(0x42EE6C)
assert "68 80 1e 41 00" in row(0x42EE71)
assert "68 80 00 00 00" in row(0x42EE7F)
assert "68 08 01 00 00" in row(0x42EE84)
assert "52" in row(0x42EE89)
assert "e8 4c 88 00 00" in row(0x42EE8A)
assert data["result"] == "411e80_callback_resets_child_elements_and_42ee0c_releases_owner_proven"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "helper": "0x004376DB",
    "callback": "0x00411E80",
    "element_destructor": "0x00411E78",
    "child_regions": 2,
    "callback_stride": "0x108",
    "callback_count": 0x80,
})
