import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-plus98-count-helper-403470-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "55" in row(0x403470)
assert "56" in row(0x403471)
assert "8b c1" in row(0x403472)
assert "8b 48 04" in row(0x403474)
assert "33 ed" in row(0x403477)
assert "33 d2" in row(0x403479)
assert "85 c9" in row(0x40347B)
assert "76 23" in row(0x40347D)
assert "8b 40 0c" in row(0x40347F)
assert "8b 3c 90" in row(0x403485)
assert "83 c2 01" in row(0x403488)
assert "85 ff" in row(0x40348B)
assert "8b 7f 08" in row(0x403491)
assert "83 c5 01" in row(0x403494)
assert "8b c5" in row(0x4034A2)
assert "c3" in row(0x4034A6)
assert data["result"] == "plus98_linked_node_count_contract_resolved"
print(json.dumps({
    "status": "passed",
    "target": "0x00403470",
    "slot_count_offset": "0x04",
    "slot_array_offset": "0x0C",
    "node_link_offset": "0x08",
    "return": "non-null linked-node count",
    "abi": "ECX receiver, plain RET",
}))
