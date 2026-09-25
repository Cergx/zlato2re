import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/native-all-modules-14089048-writer-census-20260916.json"
CENSUS = ROOT / "evidence/native-all-modules-14089048-raw-census-20260916.json"
EXPECTED_CENSUS = "2cdb3c2e58ae8b4c8b53db24db4d75740634e671fb619c86d90b918c8e994515"
EXPECTED_RESULT = "14089048_no_external_module_literal_writer_found"
EXPECTED = {
    "E:/Games/zlato2/GoldenLand.exe": ("7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff", 0),
    "E:/Games/zlato2/Client.dll": ("fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16", 0),
    "E:/Games/zlato2/Server.dll": ("418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837", 1),
    "E:/Games/zlato2/dare.dll": ("5060b2a671619744e09b3b1fea9354be023a89d8759f5083df3bdaa20d2d9a31", 0),
    "E:/Games/zlato22/version.dll": ("81a67d01f7ba6c4739f399d5ffe59dfd76244ec3cd33c3e0233ebb9376eb3a2a", 0),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
census = json.loads(CENSUS.read_text(encoding="utf-8"))
assert sha256(CENSUS) == EXPECTED_CENSUS
assert data["census_sha256"] == EXPECTED_CENSUS
assert data["target_va"] == "0x14089048"
assert data["pattern"] == "48 90 08 14"
assert data["result"] == EXPECTED_RESULT
assert census["pattern"] == "48 90 08 14"
assert len(census["modules"]) == len(EXPECTED)
for row in census["modules"]:
    normalized = row["path"].replace("\\", "/")
    expected_sha, expected_count = EXPECTED[normalized]
    assert row["sha256"] == expected_sha
    assert row["raw_hit_count"] == expected_count
    if normalized.endswith("/Server.dll"):
        assert row["raw_hits"] == ["0x71c0a"]
    else:
        assert row["raw_hits"] == []
print({"status": "passed", "result": data["result"], "modules": len(census["modules"]), "external_hits": 0})
