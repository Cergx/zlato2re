import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-host-c8-static-resolution-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    prefix = f"{address:06x}:"
    return next(row.lower().lstrip() for row in rows if row.lower().lstrip().startswith(prefix))

assert "89 82 c8 00 00 00" in line(0x42C422)
assert "c7 05 c8 c2 46 00 04 ca 42 00" in line(0x42C45F)
assert "c7 05 cc c2 46 00 74 ca 42 00" in line(0x42C483)
assert "8b 0d 60 d8 46 00" in line(0x42CA04)
assert "ff 50 04" in line(0x42CA0C)
assert "e8 3a 56 fe ff" in line(0x42CA15)
assert data["result"] == "host_c8_static_target_resolved_runtime_semantics_open"
print(json.dumps({
    "status": "passed",
    "host": "0x0046C200",
    "host_c8": "0x0042CA04",
    "host_cc": "0x0042CA74",
    "c8_target_kind": "host_callback_with_nested_vtable_call",
}))
