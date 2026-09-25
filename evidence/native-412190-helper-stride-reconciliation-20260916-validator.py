import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-412190-helper-stride-reconciliation-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "c2 10 00" in row(0x412028)
assert "8b 6c 24 18" in row(0x411fc0)
assert "03 d9" in row(0x411fd3)
assert "2b d9" in row(0x411fd9)
assert "8b 97 08 01 00 00" in row(0x411fe4)
assert "8b 74 24 1c" in row(0x411fee)
assert "8b 4c 24 20" in row(0x41202f)
assert "8b 94 85 04 01 00 00" in row(0x412035)
assert "89 11" in row(0x41203c)
assert "83 84 85 08 01 00 00 01" in row(0x41203e)
assert "0f b7 95 bc fd ff ff" in row(0x402dc4)
assert "8d 74 c8 04" in row(0x402dcd)
assert "89 84 cb 08 01 00 00" in row(0x402df7)
assert "89 94 cb 0c 01 00 00" in row(0x402e04)
assert data["result"] == "412190_stride_apparent_contradiction_resolved_as_two_tables"
print({"status": "passed", "helper_stride": "0x10C", "record_stride": "0x110", "contradiction": "resolved"})
