import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-411ea4-free-entry-index-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8b 5c 24 0c" in row(0x411ea6)
assert "8b 4c 24 10" in row(0x411eac)
assert "8b 84 83 08 01 00 00" in row(0x411ed2)
assert "05 0c 01 00 00" in row(0x411f96)
assert "b8 ff ff ff ff" in row(0x411fa5)
assert "c2 08 00" in row(0x411fac)
assert sum("calll\t0x411ea4" in value.lower() for value in rows) == 1
assert "68 00 04 00 00" in row(0x41226c)
assert "51" in row(0x412271)
assert "e8 2d fc ff ff" in row(0x412272)
assert "83 f8 ff" in row(0x41227a)
assert "83 84 85 08 01 00 00 01" in row(0x41203e)
assert "c7 84 91 08 01 00 00 01 00 00 00" in row(0x4122eb)
assert "89 9c 91 04 01 00 00" in row(0x4122f6)
assert "83 81 00 30 04 00 01" in row(0x412302)
assert data["result"] == "411ea4_first_free_context_slot_and_412190_self_population_proven"
print({"status": "passed", "resolver": "0x00411EA4", "scan_limit": "0x400", "return": "first_free_or_-1", "direct_callers": 1, "self_population": "verified"})
