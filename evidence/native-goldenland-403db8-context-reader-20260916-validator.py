import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-403db8-context-reader-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8b f1" in row(0x403DBD)
assert "8b 44 24 18" in row(0x403DBF)
assert "8b 7c 24 1c" in row(0x403DC3)
assert "c7 86 04 01 00 00 00 00 00 00" in row(0x403DC7)
assert "6a 01" in row(0x403DD6)
assert "e8 6c fc ff ff" in row(0x403DDB)
assert "88 9d 60 46 45 00" in row(0x403DE4)
assert "68 c8 50 44 00" in row(0x403DF2)
assert "e8 64 35 03 00" in row(0x403DF7)
assert "c7 86 04 01 00 00 01 00 00 00" in row(0x403E16)
assert "8b 86 18 01 00 00" in row(0x403E20)
assert "83 86 10 01 00 00 ff" in row(0x403ED8)
assert "c6 85 5f 46 45 00 00" in row(0x403E42)
assert "8b 44 24 18" in row(0x403EB7)
assert "bf 60 46 45 00" in row(0x403EBB)
assert "8a 17" in row(0x403EC2)
assert "88 16" in row(0x403EC7)

caller_addresses = [
    int(re.match(r"\s*([0-9a-f]+):", line, re.I).group(1), 16)
    for line in rows
    if "calll\t0x403db8" in line.lower()
]
expected_callers = [
    0x403D02, 0x403D8E, 0x403EF7, 0x425B9F, 0x42814D,
    0x428CF6, 0x4293D2, 0x429434, 0x42963D, 0x429ACE,
    0x42AF64, 0x42B055, 0x42B630, 0x42B861, 0x42BB0F,
]
assert caller_addresses == expected_callers
assert data["result"] == "403db8_reader_contract_partial_output_destination_contradiction_open"
print({
    "status": "passed",
    "helper": "0x00403DB8",
    "explicit_args": 2,
    "complete_direct_callers": len(caller_addresses),
    "global_output": "0x00454660",
    "destination_role": "mode-dependent",
})
