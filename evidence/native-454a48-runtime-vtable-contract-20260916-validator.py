import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
from tools.pe_map import load
EVIDENCE = ROOT / "evidence/native-454a48-runtime-vtable-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
BINARY = resolve_host_path("authoritative_zlato2", must_exist=True) / "GoldenLand.exe"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8")
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == data["binary_sha256"]
im = load(BINARY)
off = im.va2off(0x004813C8)
assert off == 0x4E3C8
assert im.data[off:off + 32].hex(" ") == data["target_mapping"]["raw_prefix_hex"]
assert data["target_mapping"] == {
    "va": "0x004813C8",
    "rva": "0x000813C8",
    "section": ".data1",
    "section_rva": "0x0007F000",
    "raw_offset": "0x0004E3C8",
    "raw_prefix_hex": "a8 f1 40 00 38 f2 40 00 3c f4 40 00 88 fb 40 00 2c fc 40 00 84 1e 41 00 53 56 43 5f 42 61 64 00"
}
assert [im.u32(a) for a in range(0x4813C8, 0x4813E0, 4)] == [
    0x40F1A8, 0x40F238, 0x40F43C, 0x40FB88, 0x40FC2C, 0x411E84
]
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
assert data["result"] == "454a48_object_static_dispatch_table_proven"
print({
    "status": "passed",
    "object_global": "0x00454A48",
    "constructor": "0x004112D8",
    "indirect_slots": ["0x00", "0x10"],
    "static_table": "section-mapped pointer entries confirmed",
    "raw_image_table": "statically initialized dispatch table",
})
