import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-403ee4-string-compare-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "57" in row(0x403EE4)
assert "81 ec 04 01 00 00" in row(0x403EE7)
assert "8b e9" in row(0x403EED)
assert "8b b4 24 14 01 00 00" in row(0x403EFC)
assert "8d 3c 24" in row(0x403F03)
assert "8a 17" in row(0x403F06)
assert "3a 16" in row(0x403F08)
assert "83 c7 02" in row(0x403F18)
assert "83 c6 02" in row(0x403F1B)
assert "33 c0" in row(0x403F22)
assert "1b c0" in row(0x403F26)
assert "e8 8d fb ff ff" in row(0x403F3E)
assert "c2 04 00" in row(0x403F4C)
assert "68 f8 42 48 00" in row(0x42B037)
assert "e8 a1 8e fd ff" in row(0x42B03E)
for address in (0x425A91, 0x425B76, 0x428B15, 0x429427, 0x429AB8, 0x42AF57, 0x42B84D, 0x42BAFB):
    assert "403ee4" in row(address)
assert data["result"] == "403ee4_context_text_equality_contract_resolved_encoding_open"
print({
    "status": "passed",
    "helper": "0x00403EE4",
    "explicit_args": 1,
    "return": "RET 0x4",
    "comparison": "generated local buffer vs explicit argument",
    "encoding": "open",
})
