import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-437360-byte-search-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "33 c0" in row(0x437360)
assert "8a 44 24 08" in row(0x437362)
assert "8b 54 24 08" in row(0x43736C)
assert "7efefeff" in row(0x437398)
assert "81010100" in row(0x4373B4)
assert "33 c0" in row(0x4373D5)
assert "c3" in row(0x4373D7)
assert "8d 42 ff" in row(0x437402)
assert "8d 42 fe" in row(0x437407)
assert "8d 42 fd" in row(0x43740E)
assert "8d 42 fc" in row(0x437415)
assert "68 c8 50 44 00" in row(0x403DF2)
assert "e8 64 35 03 00" in row(0x403DF7)
assert data["result"] == "437360_byte_table_membership_contract_resolved_literal_open"
print({
    "status": "passed",
    "helper": "0x00437360",
    "contract": "byte-table membership search",
    "literal": "0x004450C8",
    "encoding": "open",
})
