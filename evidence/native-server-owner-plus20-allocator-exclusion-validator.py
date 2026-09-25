import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-allocator-exclusion-20260916.json"
text = source.read_text(encoding="utf-8")
sha = hashlib.sha256(source.read_bytes()).hexdigest()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == sha
for anchor in ("1404bc30:", "1404bc34:", "1404bc38:", "1404bc5c:", "1404bc64:", "1404bc6e:", "1404bc80:", "1404bc91:", "1404e3f6:", "1404ec72:"):
    assert anchor in text.lower()
assert data["result"]["allocation_size"] == "0x13C"
assert data["result"]["owner_plus20_writer_in_0x1404BC04"] is False
assert data["result"]["status"] == "child_allocation_proven_return_contract_corrected_owner_field_unresolved"
assert data["result"]["return_value"] == "owner+0x08 scalar"
assert data["result"]["child_pointer_returned"] is False
print(json.dumps({"status": "passed", "source_sha256": sha, "allocation_size": "0x13C", "return_value": "owner+0x08 scalar"}))
