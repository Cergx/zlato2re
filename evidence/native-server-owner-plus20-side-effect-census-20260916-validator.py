import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-side-effect-census-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["status"] == "historical_superseded_direct_literal_store_census"
assert data["superseded_by"] == [
    "evidence/native-server-owner-plus20-bitmap-resize-contract-20260916.json",
    "evidence/native-server-owner-plus20-bitmap-consumer-contract-20260916.json",
]
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
reg = r"(?:ax|bx|cx|dx|si|di|bp)"
refs = [i for i, line in enumerate(rows) if re.search(r"(?<!-)0x20\(%e" + reg + r"\)", line.lower())]
stores = [i for i, line in enumerate(rows) if re.search(r"\b(?:89|c7)\b.*(?<!-)0x20\(%e" + reg + r"\)", line.lower())]
contexts = [i for i in refs if any("0x14088df8" in line.lower() for line in rows[max(0, i - 80):i + 1])]
context_stores = [i for i in stores if "0x14088df8" in "\n".join(rows[max(0, i - 100):i + 1]).lower()]
assert len(refs) == 441
assert len(stores) == 163
assert len(contexts) == 63
assert [rows[i].split(":", 1)[0].lower() for i in context_stores] == ["1404da38", "1405cb22"]
for address, opcode in {
    "1404d733:": "8b 8c 24 30 1c 00 00",
    "1404d73a:": "8b d1",
    "1404da38:": "89 42 20",
    "1405cb22:": "89 51 20",
    "1404bcee:": "89 42 20",
}.items():
    line = next(line for line in rows if line.lower().startswith(address))
    assert opcode in line.lower()
assert data["result"]["proven_new_global_owner_plus20_writers"] == []
assert data["result"]["owner_context_store_candidates_within_100_rows"] == ["0x1404DA38", "0x1405CB22 (function-boundary false-positive)"]
print(json.dumps({"status":"passed", "scoped_references":len(refs), "scoped_stores":len(stores), "owner_context_candidates":len(contexts), "new_global_owner_plus20_writers":0}))
