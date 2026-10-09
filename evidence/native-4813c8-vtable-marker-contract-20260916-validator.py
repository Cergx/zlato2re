import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
from tools.pe_map import load
EVIDENCE = ROOT / "evidence/native-4813c8-vtable-marker-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
BINARY = resolve_host_path("authoritative_zlato2", must_exist=True) / "GoldenLand.exe"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8")

assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == data["binary_sha256"]
im = load(BINARY)
off = im.va2off(0x004813C8)
raw = im.data[off:off + 32]
assert off == 0x4E3C8
assert raw.hex(" ") == data["pe_mapping"]["raw_prefix_hex"]
assert [im.u32(a) for a in range(0x4813C8, 0x4813E0, 4)] == [
    0x40F1A8, 0x40F238, 0x40F43C, 0x40FB88, 0x40FC2C, 0x411E84
]
assert data["pe_mapping"] == {
    "image_base": "0x00400000",
    "va": "0x004813C8",
    "rva": "0x000813C8",
    "section": ".data1",
    "section_rva": "0x0007F000",
    "raw_offset": "0x0004E3C8",
    "raw_prefix_hex": "a8 f1 40 00 38 f2 40 00 3c f4 40 00 88 fb 40 00 2c fc 40 00 84 1e 41 00 53 56 43 5f 42 61 64 00"
}
assert data["result"] == "4813c8_static_dispatch_table_contents_mapped"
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

marker = "c7 01 c8 13 48 00"
marker_writes = [line for line in text.splitlines() if ("c7 01 c8 13 48 00" in line.lower() or "c7 45 00 c8 13 48 00" in line.lower())]
assert len(marker_writes) == 2
assert "c7 01 c8 13 48 00" in row(0x411E78)
assert "c7 45 00 c8 13 48 00" in row(0x4112E3)
assert "e8 ea ff ff ff" in row(0x411E89)
assert "68 c0 23 01 00" in row(0x42D616)
assert "e8 82 59 fd ff" in row(0x42D655)
assert "e8 63 3c fe ff" in row(0x42D670)
assert "a3 48 4a 45 00" in row(0x42D678)
assert data["result"] == "4813c8_static_dispatch_table_contents_mapped"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "marker": "0x004813C8",
    "static_marker_writes": len(marker_writes),
    "mapped_raw_offset": hex(off),
    "table_entries": [hex(im.u32(a)) for a in range(0x4813C8, 0x4813E0, 4)],
    "type_identity": "open",
    "vtable_interpretation": "static_pointer_table_confirmed",
})
