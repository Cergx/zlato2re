import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-4813c8-pointer-census-20260916.json"
BINARY = Path(r"E:\Games\zlato2\GoldenLand.exe")
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
b = BINARY.read_bytes()
needle = bytes.fromhex(data["needle_le"])
hits = [i for i in range(len(b)) if b.startswith(needle, i)]
assert hashlib.sha256(b).hexdigest() == data["binary_sha256"]
assert len(hits) == data["occurrences"] == 2
assert hits == [0x112E6, 0x11E7A]
assert data["mapped_occurrences"] == [
    {"section": ".text", "raw_offset": "0x000112E6", "va": "0x004112E6", "instruction": "0x004112E3"},
    {"section": ".text", "raw_offset": "0x00011E7A", "va": "0x00411E7A", "instruction": "0x00411E78"},
]
assert data["result"] == "4813c8_static_pointer_census_complete_no_additional_literals"
print({
    "status": "passed",
    "binary_bytes": len(b),
    "needle": "0x004813C8",
    "occurrences": len(hits),
    "sections_with_hits": [".text"],
    "additional_literals": 0,
})
