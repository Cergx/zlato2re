import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-entry-548-downstream-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8b 90 48 05 00 00" in row(0x42B2E8)
assert "85 d2" in row(0x42B2EE)
assert "75 10" in row(0x42B2F0)
assert "e8 6d fc ff ff" in row(0x42B3A6)
assert "e8 9e 88 fd ff" in row(0x42B3B1)
assert "c7 80 48 05 00 00 00 00 00 00" in row(0x42B3B9)
assert "8b 96 1c 01 00 00" in row(0x403C57)
assert "ff 50 08" in row(0x403C6A)
assert "c7 86 1c 01 00 00 00 00 00 00" in row(0x403C6D)
assert "89 83 4c 05 00 00" in row(0x42B203)
assert "89 83 50 05 00 00" in row(0x42B236)
assert "89 83 58 05 00 00" in row(0x42B266)
assert data["result"] == "entry_548_nonzero_path_parser_and_pending_resource_cleanup_resolved"
print(json.dumps({
    "status": "passed",
    "read_gate": "0x0042B2E8 / test+branch",
    "parser": "0x0042B018",
    "pending_resource_release": "0x00403C54 -> vtable+0x08",
    "pending_resource_field": "object+0x11C",
    "latch_clear": "0x0042B3B9",
}))
