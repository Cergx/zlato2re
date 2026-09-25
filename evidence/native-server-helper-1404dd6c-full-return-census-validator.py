import hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).parents[1]
FULL = ROOT / "evidence/native-server-full-disassembly-20260916.txt"
TYPE4 = ROOT / "evidence/native-server-helper-1404dd6c-type4-20260916.txt"
RESULT = ROOT / "evidence/native-server-helper-1404dd6c-full-return-census-20260916.json"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

rows = []
for line in FULL.read_text(encoding="utf-8").splitlines():
    match = re.match(r"^(?:\d+\|)?([0-9a-f]+):\s+(.*)$", line)
    if match:
        address = int(match.group(1), 16)
        if 0x1404DD6C <= address <= 0x1404E39D:
            rows.append((address, match.group(2)))
assert len(rows) == 437
assert rows[0][0] == 0x1404DD6C and rows[-1][0] == 0x1404E39D
returns = [(address, body) for address, body in rows if re.search(r"\bretl?\b", body)]
assert [address for address, _ in returns] == [0x1404DEE8, 0x1404E2D9]
assert all(re.search(r"\bretl\b", body) for _, body in returns)
text = FULL.read_text(encoding="utf-8")
assert "1404dedc: 33 c0" in text
assert "1404e2ca: b8 01 00 00 00" in text
result = json.loads(RESULT.read_text(encoding="utf-8"))
assert result["derived_from"] == [
    {"path":"evidence/native-server-full-disassembly-20260916.txt", "sha256":sha(FULL)},
    {"path":"evidence/native-server-helper-1404dd6c-type4-20260916.txt", "sha256":sha(TYPE4)},
    {"path":"evidence/native-server-helper-1404dd6c-full-return-census-validator.py", "sha256":sha(Path(__file__))},
]
assert result["terminals"] == [
    {"address":"0x1404DEDC","value":"EAX=0","return":"0x1404DEE8 retl $0x4","predecessors":["0x1404DD96","0x1404DDC2"]},
    {"address":"0x1404E2CA","value":"EAX=1","return":"0x1404E2D9 retl $0x4","predecessors":["0x1404E2C1","0x1404E2C3"]},
]
assert result["return_partition"] == {
    "0x1404DEE8":{"value":"0","assignment":"0x1404DEDC: xorl %eax,%eax"},
    "0x1404E2D9":{"value":"1","assignment":"0x1404E2CA: movl $0x1,%eax"},
}
assert result["execution"]["instruction_rows"] == len(rows)
assert result["execution"]["retl_terminals"] == ["0x1404DEE8", "0x1404E2D9"]
print(json.dumps({"status":"passed", "instruction_rows":len(rows), "retl_terminals":len(returns), "values":[result["return_partition"][key]["value"] for key in ["0x1404DEE8", "0x1404E2D9"]]}))
