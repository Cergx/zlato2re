import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-registry-registration-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
p = ROOT / d["source"]
t = p.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(p.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "14036978: 55",
    "14036989: 6a 02",
    "140369bc: 8d 8b 64 25 00 00",
    "140369da: 8b 93 64 25 00 00",
    "140369e0: 89 04 b2",
    "14036ac6: 0f 85 14 00 00 00",
    "14036ad4: ff 4d f8",
    "140357a4: 55",
    "140368d4: 56",
    "1403691c: 56",
):
    assert row in t, row
assert d["result"] == "dynamic_entry_registration_and_inactive_bit_polarity_resolved"
assert "enabled-bit mask" in d["CONTRADICTED"][0]
print({"status": "passed", "writer": "0x14036978", "entry_factory": "0x1405C83C(2)", "result": d["result"]})
