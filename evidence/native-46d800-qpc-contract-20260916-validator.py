import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d800-qpc-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
BINARY = Path(r"E:\Games\zlato2\GoldenLand.exe")
CONSTANT_SOURCE = ROOT / "evidence/native-level-parser-object-init-40f1a8-address-map-dump-20260916.txt"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8").lower()
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == data["binary_sha256"]
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == data["source_sha256"]
assert hashlib.sha256(CONSTANT_SOURCE.read_bytes()).hexdigest() == data["constant_source_sha256"]
dump = CONSTANT_SOURCE.read_text(encoding="utf-8").lower()
assert "47f850 00000000 00000000 00000000 00408f40" in dump
rows = {}
for line in text.splitlines():
    address, sep, _ = line.strip().partition(":")
    if sep and len(address) == 6:
        rows[int(address, 16)] = line

def row(address):
    assert address in rows, hex(address)
    return rows[address]

assert "ff 15 38 30 44 00" in row(0x408FE9)
assert "ff 15 38 30 44 00" in row(0x408FFA)
assert "ff 15 3c 30 44 00" in row(0x409057)
assert "2b 57 08" in row(0x409009)
assert "1b 47 0c" in row(0x40900C)
assert "df 6f 18" in row(0x409000)
assert "de f1" in row(0x409019)
assert "dd 05 58 f8 47 00" in row(0x40901E)
assert data["result"] == "46d800_qpc_frequency_contract_proven"
print({
    "status": "passed",
    "iat_0x443038": "KERNEL32!QueryPerformanceCounter",
    "iat_0x44303c": "KERNEL32!QueryPerformanceFrequency",
    "counter_delta": "(+0x10/+0x14)-(+0x08/+0x0c)",
    "frequency": "+0x18",
    "result": data["result"],
})
