import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d8-cross-module-census-20260916.json"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
for name, item in data["modules"].items():
    path = Path(item["path"])
    b = path.read_bytes()
    assert len(b) == item["size"], name
    assert hashlib.sha256(b).hexdigest() == item["sha256"], name
    for key, needle in (("refs_46d82c", bytes.fromhex("2c d8 46 00")), ("refs_46d84c", bytes.fromhex("4c d8 46 00"))):
        count = b.count(needle)
        assert count == item[key], (name, key, count, item[key])
assert data["modules"]["GoldenLand.exe"]["refs_46d82c"] == 1
assert data["modules"]["GoldenLand.exe"]["refs_46d84c"] == 1
assert all(data["modules"][name][key] == 0 for name in ("Client.dll", "Server.dll", "dare.dll", "protect.dll") for key in ("refs_46d82c", "refs_46d84c"))
assert data["result"] == "46d8_no_external_module_literal_writer_found_runtime_boundary_remains"
print({
    "status": "passed",
    "modules": len(data["modules"]),
    "external_literal_refs": 0,
    "result": data["result"],
})
