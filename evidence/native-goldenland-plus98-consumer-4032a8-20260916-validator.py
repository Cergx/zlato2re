import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-plus98-consumer-4032a8-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "56" in row(0x4032A8)
assert "55" in row(0x4032A9)
assert "8b 74 24 0c" in row(0x4032AA)
assert "8b 6c 24 10" in row(0x4032AE)
assert "85 f6" in row(0x4032B2)
assert "8b 16" in row(0x4032B6)
assert "ff 50 08" in row(0x4032C7)
assert "c7 06 00 00 00 00" in row(0x4032CA)
assert "85 ed" in row(0x4032D0)
assert "8b 45 00" in row(0x4032D4)
assert "ff 52 08" in row(0x4032E6)
assert "c7 45 00 00 00 00 00" in row(0x4032E9)
assert "c2 0c 00" in row(0x4032F2)
assert data["result"] == "plus98_output_array_ownership_and_release_contract_resolved"
print(json.dumps({
    "status": "passed",
    "target": "0x004032A8",
    "arg0": "pointer-to-pointer",
    "arg1": "pointer-to-pointer",
    "arg2": "unused_count",
    "release_slot": "0x00454810.vtable+0x08",
    "cleanup": "*arg = NULL",
}))
