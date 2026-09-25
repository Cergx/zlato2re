import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/native-server-1406b0ce-callback-20260916.json"
DISASM = ROOT / "evidence/native-server-1406b0ce-disassembly-20260916.txt"
BINARY = Path(r"E:/Games/zlato2/Server.dll")
EXPECTED_BINARY = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
EXPECTED_DISASM = "bc79e4f8ac5780a56f591ea0d08f919467fe81f14ee2e509d390752bb6fea1ec"
EXPECTED_RESULT = "1406b0ce_shared_callback_is_event19_helper_not_field_installer"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
assert sha256(BINARY) == EXPECTED_BINARY
assert sha256(DISASM) == EXPECTED_DISASM
assert data["binary_sha256"] == EXPECTED_BINARY
assert data["source_disassembly_sha256"] == EXPECTED_DISASM
assert data["function_va"] == "0x1406B0CE"
assert data["bytes"] == "6a 19 e8 0b 19 00 00 59 c3"
assert bytes.fromhex(data["bytes"]) == bytes.fromhex("6a 19 e8 0b 19 00 00 59 c3")
assert data["result"] == EXPECTED_RESULT
text = DISASM.read_text(encoding="utf-8")
for line in (
    "1406b0ce: 6a 19",
    "1406b0d0: e8 0b 19 00 00",
    "1406b0d5: 59",
    "1406b0d6: c3",
):
    assert line in text
print({"status": "passed", "result": data["result"], "target": data["function_va"], "bytes": data["bytes"]})
