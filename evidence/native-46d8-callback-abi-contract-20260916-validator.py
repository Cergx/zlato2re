import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-46d8-callback-abi-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
s = ROOT / d["source"]
b = s.read_bytes()
assert hashlib.sha256(b).hexdigest() == d["source_sha256"]
t = b.decode("utf-8")
checks = [
    "40fc78: ff 15 4c d8 46 00",
    "40fc7e:",
    "40fc90: c2 04 00",
    "418532: ff 15 2c d8 46 00",
    "418538:",
    "418568: c2 04 00",
]
for x in checks:
    assert x in t, x
assert d["callbacks"]["0x0046D84C"]["signature"] == "void __cdecl callback(uint32_t timer_argument)"
assert d["callbacks"]["0x0046D82C"]["signature"] == "void __cdecl callback(uint32_t event_argument)"
assert d["result"] == "46d8_callbacks_one_arg_cdecl_contract_resolved"
print({"status": "passed", "callsites": 2, "abi": "one_arg_cdecl", "result": d["result"]})
