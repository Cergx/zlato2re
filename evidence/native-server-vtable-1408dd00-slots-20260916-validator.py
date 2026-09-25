import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/native-server-vtable-1408dd00-slots-20260916.json"
DUMP = ROOT / "evidence/native-server-vtable-1408dd00-targets-20260916.txt"
BINARY = Path(r"E:/Games/zlato2/Server.dll")
EXPECTED_BINARY = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
EXPECTED_DUMP = "bbf24b865d5ed9b197a3b51c506dc7fdebe7976b3133a191b69176b137029377"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
assert sha256(BINARY) == EXPECTED_BINARY
assert sha256(DUMP) == EXPECTED_DUMP
assert data["binary_sha256"] == EXPECTED_BINARY
assert data["source_dump_sha256"] == EXPECTED_DUMP
assert data["vtable_va"] == "0x1408DD00"
assert data["slots"] == {"+0x0C": "0x1406B0CE", "+0x10": "0x1406B0CE"}
lines = DUMP.read_text(encoding="utf-8").splitlines()
assert lines == [
    " 1408dd00 ceb00614 ceb00614 ceb00614 ceb00614  ................",
    " 1408dd10 ceb00614 ceb00614 ceb00614 ceb00614  ................",
]
print({"status": "passed", "result": data["result"], "slot_0c": data["slots"]["+0x0C"], "slot_10": data["slots"]["+0x10"]})
