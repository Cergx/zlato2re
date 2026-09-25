import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-412190-offset-census-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))
lea_base = [0x4121D3, 0x41221D, 0x412298, 0x4122BD, 0x4123DD, 0x412435, 0x412446]
body = []
for value in rows:
    match = re.match(r"\s*([0-9a-f]+):", value.lower())
    if match and 0x412190 <= int(match.group(1), 16) <= 0x412496:
        body.append((int(match.group(1), 16), value.lower()))
ebp_refs = [(address, value) for address, value in body if "%ebp" in value]
positive_reads = {address for address, value in ebp_refs if re.search(r"(?<!-)0x[0-9a-f]+\(%ebp\)", value) and "leal" not in value}
assert positive_reads == {0x4121BD}
lea_rows = {address for address, value in ebp_refs if "leal" in value and re.search(r"0x0?c\(%ebp\)", value)}
assert lea_rows == set(lea_base)
for address, value in ebp_refs:
    if address not in positive_reads and address not in lea_rows:
        assert "-0x" in value or any(token in value for token in ("pushl\t%ebp", "movl\t%esp, %ebp", "movl\t%ebp, %esp", "popl\t%ebp"))

assert "8b 85 10 01 00 00" in row(0x4121BD)
for address in lea_base:
    assert "8d 55 0c" in row(address) or "8d 45 0c" in row(address) or "8d 7d 0c" in row(address)
for address in (0x41221A, 0x412341, 0x41236B):
    assert "c2 0c 01" in row(address)
assert data["result"] == "412190_complete_ebp_offset_census_only_positive_block_slot_110"
print({"status":"passed", "positive_block_reads":["0x110"], "block_base_leas":len(lea_base), "returns":3, "ret_cleanup":"0x10C"})
