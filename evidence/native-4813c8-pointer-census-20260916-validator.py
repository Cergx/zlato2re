import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path
from tools.pe_map import load
EVIDENCE = ROOT / "evidence/native-4813c8-pointer-census-20260916.json"
BINARY = resolve_host_path("authoritative_zlato2", must_exist=True) / "GoldenLand.exe"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
b = BINARY.read_bytes()
needle = bytes.fromhex(data["needle_le"])
hits = [i for i in range(len(b)) if b.startswith(needle, i)]
assert hashlib.sha256(b).hexdigest() == data["binary_sha256"]
im = load(BINARY)
off = im.va2off(0x004813C8)
assert off == 0x4E3C8
assert data["target_mapping"] == {
    "va": "0x004813C8",
    "rva": "0x000813C8",
    "section": ".data1",
    "section_rva": "0x0007F000",
    "raw_offset": "0x0004E3C8",
    "raw_prefix_hex": "a8 f1 40 00 38 f2 40 00 3c f4 40 00 88 fb 40 00 2c fc 40 00 84 1e 41 00 53 56 43 5f 42 61 64 00"
}
assert im.data[off:off + 32].hex(" ") == data["target_mapping"]["raw_prefix_hex"]
assert [im.u32(a) for a in range(0x4813C8, 0x4813E0, 4)] == [
    0x40F1A8, 0x40F238, 0x40F43C, 0x40FB88, 0x40FC2C, 0x411E84
]
assert len(hits) == data["occurrences"] == 2
assert hits == [0x112E6, 0x11E7A]
assert data["mapped_occurrences"] == [
    {"section": ".text", "raw_offset": "0x000112E6", "va": "0x004112E6", "instruction": "0x004112E3"},
    {"section": ".text", "raw_offset": "0x00011E7A", "va": "0x00411E7A", "instruction": "0x00411E78"},
]
assert data["result"] == "4813c8_static_dispatch_table_present_two_pointer_literals_found"
print({
    "status": "passed",
    "binary_bytes": len(b),
    "needle": "0x004813C8",
    "occurrences": len(hits),
    "sections_with_hits": [".text"],
    "target_raw_offset": hex(off),
    "target_table_entries": [hex(im.u32(a)) for a in range(0x4813C8, 0x4813E0, 4)],
    "additional_literals": 0,
})
