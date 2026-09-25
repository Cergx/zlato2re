import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-callback-timestamp-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
p = ROOT / d["source"]
t = p.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(p.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "14007cc4: 8b 01",
    "14007cc6: c3",
    "1405cbc4: 8b 0d 14 8e 08 14",
    "1405cbd3: 8b 4c 24 04",
    "1405cbd7: e8 e8 b0 fa ff",
    "1405cbe2: a3 1c 8e 08 14",
    "14015f40: a1 1c 8e 08 14",
    "14015f45: 2b 45 00",
    "14015f48: 3d 40 1f 00 00",
    "140160a4: 8b 15 1c 8e 08 14",
    "14016eb3: 8b 15 1c 8e 08 14",
):
    assert row in t, row
assert d["result"] == "1405cbc4_timestamp_getter_and_server_elapsed_state_resolved"
print({"status": "passed", "helper": "0x14007CC4", "state": "0x14088E1C", "result": d["result"]})
