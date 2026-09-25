import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-transition-dispatch-1402a2a4-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
p = ROOT / d["source"]
t = p.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(p.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "1402a2a4: 55",
    "1402a2ce: 8b 81 7c 26 00 00",
    "1402a2f0: c7 80 10 21 00 00 00 00 00 00",
    "1402a30a: 8b 0d 14 8e 08 14",
    "1402a316: ff 52 18",
    "1402a3df: ff 56 10",
    "1402a5c0: ff 53 0c",
    "1402a9c0: c7 40 08 00 00 00 00",
    "1402a9d4: c3",
):
    assert row in t, row
assert "14088e1c" not in t[t.index("1402a2a4:"):t.index("1402a9d4:")]
assert d["result"] == "1405cbc4_timestamp_publish_then_1402a2a4_server_tick_dispatch"
print({"status": "passed", "entry": "0x1402A2A4", "timestamp_reads_inside_body": 0, "result": d["result"]})
