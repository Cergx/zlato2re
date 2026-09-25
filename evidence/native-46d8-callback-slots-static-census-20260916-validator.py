import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d8-callback-slots-static-census-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
BINARY = Path(r"E:\Games\zlato2\GoldenLand.exe")
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8").lower()
binary = BINARY.read_bytes()
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == data["source_sha256"]
assert hashlib.sha256(binary).hexdigest() == data["binary_sha256"]
data_va = 0x445000
data_virtual_size = 0x39E58
data_raw_size = 0x7000
for address in (0x46D82C, 0x46D84C):
    assert data_va <= address < data_va + data_virtual_size
    assert address >= data_va + data_raw_size
def hits(needle):
    result = []
    pos = 0
    while True:
        pos = binary.find(needle, pos)
        if pos < 0:
            return result
        result.append(pos)
        pos += 1

slot_82c = bytes.fromhex("2c d8 46 00")
slot_84c = bytes.fromhex("4c d8 46 00")
assert len(hits(slot_82c)) == 1
assert len(hits(slot_84c)) == 1
assert text.count("46d82c") == 1
assert text.count("46d84c") == 1
for slot in (slot_82c, slot_84c):
    assert bytes.fromhex("a3") + slot not in binary
    assert bytes.fromhex("c7 05") + slot not in binary
    assert bytes.fromhex("89 0d") + slot not in binary
    assert bytes.fromhex("89 15") + slot not in binary
assert data["result"] == "46d8_callback_targets_static_resolution_blocked_zero_fill_no_writers"
print({
    "status": "passed",
    "slot_0x0046D82C_raw_refs": len(hits(slot_82c)),
    "slot_0x0046D84C_raw_refs": len(hits(slot_84c)),
    "static_writers": 0,
    "result": data["result"],
})
