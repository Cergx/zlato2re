import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-entry-548-parser-call-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8d 8d b8 fa ff ff" in row(0x42B37D)
assert "50" in row(0x42B388)
assert "68 b4 54 48 00" in row(0x42B38A)
assert "e8 1c 89 fd ff" in row(0x42B38F)
assert "8b 45 08" in row(0x42B398)
assert "8b 4d ec" in row(0x42B39B)
assert "8d 95 b8 fa ff ff" in row(0x42B39E)
assert "50" in row(0x42B3A4)
assert "52" in row(0x42B3A5)
assert "e8 6d fc ff ff" in row(0x42B3A6)
assert "c2 08 00" in row(0x42B015)
assert "8b 9c 24 48 06 00 00" in row(0x42B030)
assert "68 f8 42 48 00" in row(0x42B037)
assert "e8 a1 8e fd ff" in row(0x42B03E)
for address, bytes_ in (
    (0x42B203, "89 83 4c 05 00 00"),
    (0x42B236, "89 83 50 05 00 00"),
    (0x42B266, "89 83 58 05 00 00"),
):
    assert bytes_ in row(address)
assert data["result"] == "entry_548_parser_abi_and_temporary_object_contract_resolved_format_open"
print(json.dumps({
    "status": "passed",
    "caller": "0x0042B3A6",
    "arg1": "&local_parser_object (-0x548)",
    "arg2": "object",
    "parser": "0x0042B018",
    "format": "open",
}))
