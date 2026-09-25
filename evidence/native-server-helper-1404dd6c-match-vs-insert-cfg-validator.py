import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
DISASM = ROOT / "evidence/native-server-helper-1404dd6c-type4-20260916.txt"
FULL = ROOT / "evidence/native-server-full-disassembly-20260916.txt"
DATAFLOW = ROOT / "evidence/native-server-helper-1404dd6c-index-dataflow-20260916.json"
CFG = ROOT / "evidence/native-server-helper-1404dd6c-match-vs-insert-cfg-20260916.json"
SEARCH = ROOT / "evidence/native-server-helper-1404dd6c-indexed-write-consumer-search-20260916.json"
RESULT = ROOT / "evidence/native-server-helper-1404dd6c-match-vs-insert-cfg-validator-20260916.json"
SCRIPT = ROOT / "evidence/native-server-helper-1404dd6c-match-vs-insert-cfg-validator.py"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

source_sha = sha(DISASM)
full_sha = sha(FULL)
script_sha = sha(SCRIPT)
text = DISASM.read_text(encoding="utf-8")
expected = {
    "1404e099": "8b 42 2c",
    "1404e0b8": "3b d8",
    "1404e0ba": "0f 83 9a 00 00 00",
    "1404e0df": "74 79",
    "1404e140": "8b 7c 24 14",
    "1404e154": "0f 84 8c 01 00 00",
    "1404e2fa": "73 0f",
    "1404e35c": "c7 44 81 04 00 00 00 00",
}
for address, byte_span in expected.items():
    match = re.search(rf"^{address}: ([0-9a-f ]+)\s", text, re.M)
    assert match and match.group(1).strip().startswith(byte_span), (address, match and match.group(1))
assert "1404e154: 0f 84 8c 01 00 00" in text
assert "1404e2fa: 73 0f" in text
assert "1404e35c: c7 44 81 04 00 00 00 00" in text
cfg = json.loads(CFG.read_text(encoding="utf-8"))
assert cfg["derived_from"] == [
    {"path": "evidence/native-server-helper-1404dd6c-type4-20260916.txt", "sha256": source_sha},
    {"path": "evidence/native-server-full-disassembly-20260916.txt", "sha256": full_sha},
]
expected_spans = {
    "0x1404E099": ("0x1404E09B", "8b 42 2c"),
    "0x1404E0BA": ("0x1404E0BF", "0f 83 9a 00 00 00"),
    "0x1404E0B8": ("0x1404E0B9", "3b d8"),
    "0x1404E0DF": ("0x1404E0E0", "74 79"),
    "0x1404E0EB": ("0x1404E0EC", "75 53"),
    "0x1404E140": ("0x1404E143", "8b 7c 24 14"),
    "0x1404E154": ("0x1404E159", "0f 84 8c 01 00 00"),
    "0x1404E2FA": ("0x1404E2FB", "73 0f"),
    "0x1404E35C": ("0x1404E363", "c7 44 81 04 00 00 00 00"),
}
span_map = {s["start"]: (s["end"], s["bytes"]) for s in cfg["byte_spans"]}
assert span_map == expected_spans
edge_set = {(e["from"], e["to"], e["kind"]) for e in cfg["cfg_edges"]}
for edge in [("0x1404E0BA", "0x1404E15A", "jae"), ("0x1404E0DF", "0x1404E15A", "je"), ("0x1404E0EB", "0x1404E140", "jne"), ("0x1404E154", "0x1404E2E6", "je"), ("0x1404E2FA", "0x1404E30B", "jae"), ("0x1404E2FA", "0x1404E2FC", "fallthrough")]:
    assert edge in edge_set, edge
assert "unreachable from 0x1404E154" in cfg["reachability_invariants"]["e2fa_guard"]
search = json.loads(SEARCH.read_text(encoding="utf-8"))
dataflow = json.loads(DATAFLOW.read_text(encoding="utf-8"))
assert dataflow["derived_from"][0]["sha256"] == source_sha
assert dataflow["derived_from"][1]["sha256"] == sha(CFG)
assert dataflow["symbolic_data_flow"]["algebraic_identity"] == "For a common numeric index i: table + 8*i + 4 == table + (2*i)*4 + 4."
assert "mutually exclusive" in dataflow["symbolic_data_flow"]["route_constraint"]
assert search["derived_from"] == cfg["derived_from"]
assert search["result"] == "match_and_no_match_routes_separated_by_cfg"
result = json.loads(RESULT.read_text(encoding="utf-8"))
assert result["derived_from"] == [
    {"path": "evidence/native-server-helper-1404dd6c-type4-20260916.txt", "sha256": source_sha},
    {"path": "evidence/native-server-full-disassembly-20260916.txt", "sha256": full_sha},
    {"path": "evidence/native-server-helper-1404dd6c-match-vs-insert-cfg-20260916.json", "sha256": sha(CFG)},
    {"path": "evidence/native-server-helper-1404dd6c-indexed-write-consumer-search-20260916.json", "sha256": sha(SEARCH)},
    {"path": "evidence/native-server-helper-1404dd6c-index-dataflow-20260916.json", "sha256": sha(DATAFLOW)},
    {"path": "evidence/native-server-helper-1404dd6c-match-vs-insert-cfg-validator.py", "sha256": script_sha},
]
assert result["execution_output"]["parsed_edges"] == len(edge_set)
assert result["execution_output"]["asserted_edges"] == 6
assert result["execution_output"]["checked_byte_spans"] == len(expected_spans)
print(json.dumps({"status": "passed", "source_sha256": source_sha, "full_sha256": full_sha, "script_sha256": script_sha, "parsed_edges": len(edge_set), "asserted_edges": 6, "checked_byte_spans": len(expected_spans)}))
