import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
parser = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
server = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-entry-548-latch-census-20260916.json"
data = json.loads(artifact.read_text(encoding="utf-8"))

parser_raw = parser.read_bytes()
server_raw = server.read_bytes()
assert data["source_sha256"][parser.name] == hashlib.sha256(parser_raw).hexdigest()
assert data["source_sha256"][server.name] == hashlib.sha256(server_raw).hexdigest()
parser_rows = parser_raw.decode("utf-8").splitlines()
server_text = server_raw.decode("utf-8")

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in parser_rows if value.lower().lstrip().startswith(prefix))

# Exact object-field operands, not suffix matches or stack locals.
assert "8b 90 48 05 00 00" in row(0x42B2E8)
assert "85 d2" in row(0x42B2EE)
assert "75 10" in row(0x42B2F0)
object_sites = [
    0x42B2E8,
    0x42B3B9,
    0x42B42E,
    0x42B438,
    0x42B442,
    0x42B44C,
    0x42B456,
    0x42B46E,
    0x42BE60,
]
assert len(object_sites) == 9
positive_operand_addresses = []
for line in parser_rows:
    if re.search(r"(?<!-)0x548\(%[a-z0-9]+(?:,[^)]*)?\)", line, re.I):
        positive_operand_addresses.append(int(line.strip().split(":", 1)[0], 16))
assert sorted(positive_operand_addresses) == sorted(object_sites)
assert "c7 80 48 05 00 00 00 00 00 00" in row(0x42B3B9)
for address in (0x42B42E, 0x42B438, 0x42B442, 0x42B44C, 0x42B456):
    assert "89 9e 48 05 00 00" in row(address)
assert "c7 82 48 05 00 00 01 00 00 00" in row(0x42B46E)
assert "c7 80 48 05 00 00 01 00 00 00" in row(0x42BE60)


# Native server has -0x548 stack locals, but no positive 0x548(%reg) operand.
assert not re.search(r"(?<!-)0x548\(%[a-z0-9]+\)", server_text, re.I)
assert "48 05 00 00" not in server_text.lower()
assert data["result"] == "entry_548_exact_object_operand_census_resolved"
print(json.dumps({
    "status": "passed",
    "goldenland_positive_object_sites": len(object_sites),
    "native_server_positive_object_sites": 0,
    "native_server_negative_result": "only -0x548 stack-local matches",
    "values": [0, 1],
}))
