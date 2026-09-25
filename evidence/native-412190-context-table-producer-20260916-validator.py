import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-412190-context-table-producer-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert sum("calll\t0x411fbc" in value.lower() for value in rows) == 1
assert "89 94 08 08 01 00 00" in row(0x412058)
assert "05 30 04 00 00" in row(0x412074)
assert "c7 81 00 30 04 00 00 00 00 00" in row(0x412080)
assert "c7 81 04 30 04 00 ff ff ff ff" in row(0x41208a)
assert "8b 99 04 30 04 00" in row(0x4121cd)
assert "e8 d4 fd ff ff" in row(0x4121e3)
assert "e8 2d fc ff ff" in row(0x412272)
assert "3b 91 04 30 04 00" in row(0x4122af)
assert "89 91 04 30 04 00" in row(0x4122b7)
assert "8a 17" in row(0x4122d7)
assert "c7 84 91 08 01 00 00 01 00 00 00" in row(0x4122eb)
assert "89 9c 91 04 01 00 00" in row(0x4122f6)
assert "83 81 00 30 04 00 01" in row(0x412302)
assert "8b 84 90 04 01 00 00" in row(0x41231d)
assert data["result"] == "412190_context_lookup_intern_cache_producer_contract_proven"
print({"status": "passed", "direct_411fbc_callers": 1, "entry_stride": "0x10C", "producer": "0x00412190", "contract": "key/+0x104/+0x108"})
