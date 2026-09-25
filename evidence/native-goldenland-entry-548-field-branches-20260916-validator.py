import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-entry-548-field-branches-20260916.json"
binary = Path("E:/Games/zlato2/GoldenLand.exe")
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
pe = binary.read_bytes()
assert hashlib.sha256(pe).hexdigest() == data["binary_sha256"]

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "c7 83 90 05 00 00 00 00 00 00" in row(0x42B043)
assert "be ac 54 48 00" in row(0x42B068)
assert "be a4 54 48 00" in row(0x42B09D)
assert "be 9c 54 48 00" in row(0x42B0D2)
assert "be 94 54 48 00" in row(0x42B107)
assert "68 8c 54 48 00" in row(0x42B13E)
assert "6a 07" in row(0x42B13C)
assert "be 84 54 48 00" in row(0x42B153)
assert "e8 37 b1 00 00" in row(0x42B144)
assert "e8 a5 fd ff ff" in row(0x42B18E)
assert "e8 aa 91 fd ff" in row(0x42B1A5)
assert "89 b4 83 5c 05 00 00" in row(0x42B1CC)
assert "89 83 4c 05 00 00" in row(0x42B203)
assert "89 83 50 05 00 00" in row(0x42B236)
literal_values = {
    0x004854AC: b"suffer:",
    0x004854A4: b"die:",
    0x0048549C: b"tb_fun:",
    0x00485494: b"rt_fun:",
    0x0048548C: b"attack_",
    0x00485484: b"moved:",
}
for address, value in literal_values.items():
    raw_offset = 0x4C000 + ((address - 0x00400000) - 0x7F000)
    assert pe[raw_offset:raw_offset + len(value) + 1] == value + b"\0"
assert data["result"] == "entry_548_parser_literal_to_field_branch_contract_resolved_semantics_open"
assert "89 83 54 05 00 00" in row(0x42B296)
assert "8b 85 18 01 00 00" in row(0x42B29C)
assert data["result"] == "entry_548_parser_literal_to_field_branch_contract_resolved_semantics_open"
print({
    "status": "passed",
    "parser": "0x0042B018",
    "field_routes": {
        "0x004854AC": "+0x554",
        "0x004854A4": "+0x558",
        "0x0048549C": "+0x550",
        "0x00485494": "+0x54C",
    },
    "special_list": "+0x588 indexed by +0x590",
})
