import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-46d8-callback-side-effects-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
for key in ("client_summary", "client_complete", "server_disassembly"):
    item = d["sources"][key]
    p = ROOT / item
    assert hashlib.sha256(p.read_bytes()).hexdigest() == d["sources"][key + "_sha256"], key
client = json.loads((ROOT / d["sources"]["client_summary"]).read_text(encoding="utf-8"))
assert client["function"]["entry"] == "0x120ca210"
assert client["function"]["calling_convention"] == "ret 4"
assert any("+0x5b0" in x.lower() for x in client["observed"])
server = (ROOT / d["sources"]["server_disassembly"]).read_text(encoding="utf-8", errors="replace").lower()
for row in (
    "1405cbc4: 8b 0d 14 8e 08 14",
    "1405cbd3: 8b 4c 24 04",
    "1405cbd7: e8 e8 b0 fa ff",
    "1405cbe2: a3 1c 8e 08 14",
    "1405cbec: c2 04 00",
):
    assert row in server, row
assert d["result"] == "46d8_callback_side_effect_contracts_resolved_static"
print({"status": "passed", "client": "0x120CA210", "server": "0x1405CBC4", "result": d["result"]})
