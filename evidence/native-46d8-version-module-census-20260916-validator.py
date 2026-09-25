import hashlib
import json
from pathlib import Path

p = Path(__file__).resolve().parent / "native-46d8-version-module-census-20260916.json"
d = json.loads(p.read_text(encoding="utf-8"))
m = d["module"]
b = Path(m["path"]).read_bytes()
assert len(b) == m["size"]
assert hashlib.sha256(b).hexdigest() == m["sha256"]
assert b.count(bytes.fromhex("2c d8 46 00")) == 0
assert b.count(bytes.fromhex("4c d8 46 00")) == 0
assert d["result"] == "46d8_version_module_no_literal_refs"
print({"status": "passed", "refs_46d82c": 0, "refs_46d84c": 0, "result": d["result"]})
