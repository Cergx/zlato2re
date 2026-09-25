import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/native-server-14089048-indirect-target-20260916.json"
BODY = ROOT / "evidence/native-server-14071be8-body-20260916.txt"
REFS = ROOT / "evidence/native-server-14089048-references-20260916.txt"
SECTIONS = ROOT / "evidence/native-server-readobj-sections-20260916.txt"
RAW_CENSUS = ROOT / "evidence/native-server-14089048-raw-census-20260916.json"
BINARY = Path(r"E:/Games/zlato2/Server.dll")
EXPECTED_BINARY = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
EXPECTED_BODY = "ff307946a24f18a822766a315a06116bc53b40870833c8ae7eb724e3efdeb67d"
EXPECTED_REFS = "b22ecd9df8ba76e278d1db26e105931b100709183fc76df0f9c509b482ffc222"
EXPECTED_SECTIONS = "0f2aac6878b91b1bbdd3bec133bf281cdaa7f3248e079ce1bf825946d90618e6"
EXPECTED_RAW_CENSUS = "d5a8b769213f6eea48d3778545464c79a68c47ed159b9da3fba2c5f438e06de3"
EXPECTED_RESULT = "14089048_runtime_pointer_static_target_unresolved"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
assert sha256(BINARY) == EXPECTED_BINARY
assert sha256(BODY) == EXPECTED_BODY
assert sha256(RAW_CENSUS) == EXPECTED_RAW_CENSUS
assert sha256(REFS) == EXPECTED_REFS
assert sha256(SECTIONS) == EXPECTED_SECTIONS
assert data["raw_census_sha256"] == EXPECTED_RAW_CENSUS
assert data["binary_sha256"] == EXPECTED_BINARY
assert data["body_disassembly_sha256"] == EXPECTED_BODY
assert data["pointer_references_sha256"] == EXPECTED_REFS
assert data["section_map_sha256"] == EXPECTED_SECTIONS
assert data["result"] == EXPECTED_RESULT
body = BODY.read_text(encoding="utf-8")
for line in (
    "14071c09: a1 48 90 08 14",
    "14071c0f: 85 c0",
    "14071c13: ff d0",
):
    assert line in body
assert REFS.read_text(encoding="utf-8").splitlines() == [
    "14071c09: a1 48 90 08 14               \tmovl\t0x14089048, %eax"
]
raw_census = json.loads(RAW_CENSUS.read_text(encoding="utf-8"))
assert raw_census["binary"] == "E:\\Games\\zlato2\\Server.dll"
assert raw_census["sha256"] == EXPECTED_BINARY
assert raw_census["pattern"] == "48 90 08 14"
assert raw_census["raw_hit_count"] == 1
assert raw_census["raw_hits"] == ["0x71c0a"]
assert raw_census["result"] == "one_raw_literal_at_text_instruction_offset"
sections = SECTIONS.read_text(encoding="utf-8")
for line in (
    "Name: .data (2E 64 61 74 61 00 00 00)",
    "VirtualSize: 0x1239C",
    "VirtualAddress: 0x79000",
    "RawDataSize: 28672",
    "PointerToRawData: 0x79000",
):
    assert line in sections
assert data["contract"]["pointer_storage"] == "virtual tail of .data, RVA 0x89048; no raw file bytes at this address"
print({"status": "passed", "result": data["result"], "pointer": data["contract"]["pointer_va"], "static_target": "unresolved"})
