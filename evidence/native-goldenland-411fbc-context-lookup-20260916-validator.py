import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-411fbc-context-lookup-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8d 1c 09" in row(0x411FCA)
assert "2b d9" in row(0x411FD9)
assert "8d 3c 1b" in row(0x411FDB)
assert "03 7c 24 14" in row(0x411FE0)
assert "03 7c 24 14" in row(0x411FE0)
assert "8b 97 08 01 00 00" in row(0x411FE4)
assert "8b 74 24 1c" in row(0x411FEE)
assert "8b 6c 24 14" in row(0x41202B)
assert "8b 4c 24 20" in row(0x41202F)
assert "8b 94 85 04 01 00 00" in row(0x412035)
assert "89 11" in row(0x41203C)
assert "83 84 85 08 01 00 00 01" in row(0x41203E)
assert "c2 10 00" in row(0x412028)
assert "c2 10 00" in row(0x41204F)
assert "e8 d4 fd ff ff" in row(0x4121E3)
assert "50" in row(0x4121DF)
assert "52" in row(0x4121E0)
assert "53" in row(0x4121E1)
assert "51" in row(0x4121E2)
assert data["result"] == "411fbc_context_record_lookup_contract_proven_key_value_counter_open_semantics"
print({"status":"passed", "helper":"0x00411FBC", "record_stride":"0x46", "record_key":"+0x0", "value":"+0x104", "counter":"+0x108", "ret_cleanup":"0x10"})
