import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-bitmap-entry-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
p = ROOT / d["source"]
t = p.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(p.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "1402a32c: 8b 50 04",
    "1402a33f: 8b 0a",
    "1402a341: 89 4d b4",
    "1402a34c: c1 eb 03",
    "1402a34f: 83 e1 07",
    "1402a35c: 8a 14 1e",
    "1402a369: 0f 85 66 06 00 00",
    "1402a3d7: 8b 0c ba",
    "1402a3df: ff 56 10",
    "1402a3e7: 8b 1c 5a",
    "1402a3f1: a8 02",
    "1402a3ff: ff 73 04",
    "1402a40d: e8 6a d1 fe ff",
):
    assert row in t, row
assert d["result"] == "1402a2a4_bitmap_layout_and_first_entry_dispatch_resolved"
print({"status": "passed", "layout": "array_bitmap_count", "entry_slot": "0x10", "result": d["result"]})
