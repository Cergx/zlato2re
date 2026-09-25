import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-46d8-callback-target-resolution-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))

def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")

host = text(d["sources"]["host_disassembly"])
assert hashlib.sha256((ROOT / d["sources"]["host_disassembly"]).read_bytes()).hexdigest() == d["sources"]["host_disassembly_sha256"]
assert "42c6a3: 68 40 d8 46 00" in host
assert "42c6ad: ff 15 e0 c2 46 00" in host
assert "42c6b3: 68 20 d8 46 00" in host
assert "42c6bd: ff 15 dc c2 46 00" in host

client = json.loads((ROOT / d["sources"]["client_api_evidence"]).read_text(encoding="utf-8"))
client_raw = client["raw_disassembly"]
assert "0x120ca210" in client_raw.lower()
assert "0x0c(%ebx)" in client_raw.lower() or "0xc(%ebx)" in client_raw.lower()
server = text(d["sources"]["server_disassembly"])
assert "1405cc49: c7 41 0c c4 cb 05 14" in server.lower()

assert d["targets"]["0x0046D84C"]["target"] == "0x120CA210"
assert d["targets"]["0x0046D82C"]["target"] == "0x1405CBC4"
assert d["result"] == "46d8_callback_targets_resolved_via_client_server_api_tables"
print({"status": "passed", "resolved": {"0x0046D84C": "0x120CA210", "0x0046D82C": "0x1405CBC4"}, "result": d["result"]})
