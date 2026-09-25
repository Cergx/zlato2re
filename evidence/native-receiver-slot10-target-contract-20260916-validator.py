import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-receiver-slot10-target-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
TABLE = ROOT / "evidence/native-level-parser-object-init-40f1a8-address-map-dump-20260916.txt"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8").lower()
table = TABLE.read_text(encoding="utf-8").lower()
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == data["source_sha256"]
assert hashlib.sha256(TABLE.read_bytes()).hexdigest() == data["table_source_sha256"]
assert "c7 45 00 c8 13 48 00" in text
assert "c7 01 70 20 48 00" in text
assert "4813c0 ffffffff 5c154400 a8f14000 38f24000" in table
assert "4813d0 3cf44000 88fb4000 2cfc4000 841e4100" in table
assert "482070 487f4100 b87f4100 54814100 28834100" in table
assert "482080 ac844100 f4c24100 a4c24100 84c24100" in table
assert "ff 50 10" in text
assert "42deb6" in text and "42dec6" in text
assert "40fc54" in text and "40fc70" in text and "40fc78" in text and "40fc82" in text
assert "4184d4" in text and "418532" in text
assert data["result"] == "receiver_slot10_targets_resolved_40fc2c_and_4184ac"
print({
    "status": "passed",
    "global_0x469a08_slot10": "0x004184AC",
    "global_0x454a48_slot10": "0x0040FC2C",
    "dispatch_sites": ["0x0042DEB1", "0x0042DEC1"],
    "result": data["result"],
})
