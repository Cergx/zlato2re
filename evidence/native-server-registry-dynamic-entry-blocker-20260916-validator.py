import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-registry-dynamic-entry-blocker-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
p = ROOT / d["source"]
t = p.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(p.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "1405cfd9: 68 00 04 00 00",
    "1405cfe6: 89 82 64 25 00 00",
    "1405cff2: 6a 10",
    "1405d053: 89 82 68 25 00 00",
    "1405d062: c7 80 6c 25 00 00 00 01 00 00",
):
    assert row in t, row
section = t[t.index("1405cfe6:"):t.index("1405d076:")]
assert "1405d03b:" in section
assert d["result"] == "static_vtable_resolution_blocked_by_dynamic_registry_population"
print({"status": "passed", "entry_array_bytes": 0x400, "capacity": 0x100, "result": d["result"]})
