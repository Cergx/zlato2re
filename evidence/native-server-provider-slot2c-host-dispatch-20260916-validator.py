import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-provider-slot2c-host-dispatch-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:08x}:"
    return next(value.lower() for value in rows if value.lower().startswith(prefix))

assert "a3 bc 91 08 14" in row(0x1405CC22)
assert "ff 50 04" in row(0x140334FB)
assert "ff 90 c8 00 00 00" in row(0x14033503)
assert "c7 01 a0 2e 09 14" in row(0x1405CDA4)

literal_global_writes = [
    value for value in rows
    if "bc 91 08 14" in value.lower()
    and any(op in value.lower() for op in (
        "a3 bc 91 08 14",
        "c7 05 bc 91 08 14",
        "89 0d bc 91 08 14",
        "89 15 bc 91 08 14",
    ))
]
assert literal_global_writes == [row(0x1405CC22)]
assert data["result"] == "host_c8_static_target_resolved_host_98_runtime_open"
print(json.dumps({
    "status": "passed",
    "literal_global_writes": ["0x1405CC22"],
    "host_c8_target": "0x0042CA04_via_related_host_artifact",
    "host_98_target": "runtime_open",
    "provider_vtable": "0x14092EA0_not_host_target",
}))
