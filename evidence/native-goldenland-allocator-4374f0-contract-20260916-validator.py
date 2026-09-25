import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-allocator-4374f0-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "ff 35 54 c4 46 00" in row(0x4374F0)
assert "ff 74 24 08" in row(0x4374F6)
assert "e8 03 00 00 00" in row(0x4374FA)
assert "83 7c 24 04 e0" in row(0x437502)
assert "e8 1c 00 00 00" in row(0x43750D)
assert "e8 8e 4c 00 00" in row(0x437521)
assert "a1 08 dd 47 00" in row(0x43752E)
assert "83 f8 03" in row(0x437538)
assert "e8 5f 3d 00 00" in row(0x437546)
assert "83 f8 02" in row(0x437552)
assert "83 e6 f0" in row(0x437562)
assert "c1 e8 04" in row(0x437574)
assert "ff 15 6c 31 44 00" in row(0x43759A)
assert "ff 35 04 dd 47 00" in row(0x437594)
assert data["result"] == "allocator_4374f0_mode_dispatch_and_default_heap_contract_resolved"
print(json.dumps({
    "status": "passed",
    "target": "0x004374F0",
    "mode_global": "0x0047DD08",
    "mode2": "0x0043BD4D(size/16)",
    "mode3": "0x0043B2AA(size)",
    "default": "HeapAlloc(0x0047DD04,0,aligned_size)",
}))
