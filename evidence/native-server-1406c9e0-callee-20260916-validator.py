import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/native-server-1406c9e0-callee-20260916.json"
CALLEE = ROOT / "evidence/native-server-1406c9e0-disassembly-20260916.txt"
DOWNSTREAM = ROOT / "evidence/native-server-14071be8-14071c21-disassembly-20260916.txt"
CALLSITE = ROOT / "evidence/native-server-14007e20-callback-callsite-20260916.txt"
BINARY = Path(r"E:/Games/zlato2/Server.dll")
EXPECTED_BINARY = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
EXPECTED_CALLEE = "93c5cd9e6945cb6c2a54b4ab352a60b8a9f5611e85c180207c65c3139fd2725a"
EXPECTED_DOWNSTREAM = "92aff39d09bee1ffcfdcc49ef0378c1b8c280d7909715f842de5038b0613b484"
EXPECTED_CALLSITE = "086520d845e563321757f6a7f7286bde18288fab03dde2439234780ba6974fff"
EXPECTED_RESULT = "1406c9e0_event19_global_dispatch_no_direct_outer_field_path"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
assert sha256(BINARY) == EXPECTED_BINARY
assert sha256(CALLEE) == EXPECTED_CALLEE
assert sha256(DOWNSTREAM) == EXPECTED_DOWNSTREAM
assert sha256(CALLSITE) == EXPECTED_CALLSITE
assert data["binary_sha256"] == EXPECTED_BINARY
assert data["callee_disassembly_sha256"] == EXPECTED_CALLEE
assert data["downstream_disassembly_sha256"] == EXPECTED_DOWNSTREAM
assert data["callsite_disassembly_sha256"] == EXPECTED_CALLSITE
assert data["result"] == EXPECTED_RESULT
callee = CALLEE.read_text(encoding="utf-8")
for line in (
    "1406c9e0: a1 8c 8e 08 14",
    "1406c9fc: ff 74 24 04",
    "1406ca00: e8 1c 52 00 00",
    "1406ca5e: 6a 1a",
    "1406ca60: e8 7b ff ff ff",
):
    assert line in callee
downstream = DOWNSTREAM.read_text(encoding="utf-8")
for line in (
    "14071be8: a1 8c 8e 08 14",
    "14071c04: e8 18 00 00 00",
    "14071c21: 55",
    "14071c2a: 8b 55 08",
    "14071d73: c3",
):
    assert line in downstream
callsite = CALLSITE.read_text(encoding="utf-8")
for line in (
    "14007e50: 50",
    "14007e51: 8b cb",
    "14007e53: ff 52 10",
    "14007e56: 5b",
):
    assert line in callsite
print({"status": "passed", "result": data["result"], "entry": data["contract"]["entry"], "event": "0x19"})
