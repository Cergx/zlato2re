import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-plus98-enumerator-4033f4-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "57" in row(0x4033F4)
assert "56" in row(0x4033F5)
assert "55" in row(0x4033F6)
assert "53" in row(0x4033F7)
assert "8b 5c 24 14" in row(0x4033FC)
assert "e8 6b 00 00 00" in row(0x403400)
assert "85 db" in row(0x403407)
assert "74 59" in row(0x403409)
assert "85 ed" in row(0x40340B)
assert "c7 03 00 00 00 00" in row(0x40340F)
assert "8b 0d 10 48 45 00" in row(0x40341E)
assert "ff 52 04" in row(0x403431)
assert "89 03" in row(0x403434)
assert "8b 5e 04" in row(0x403436)
assert "8b 7e 0c" in row(0x40343F)
assert "8b 3c 97" in row(0x403442)
assert "8b 5f 04" in row(0x40344B)
assert "89 18" in row(0x40344E)
assert "8b 7f 08" in row(0x403450)
assert "83 c0 04" in row(0x403453)
assert "8b c5" in row(0x403464)
assert "c2 04 00" in row(0x40346A)
assert data["result"] == "plus98_single_node_value_output_contract_corrected"
print(json.dumps({
    "status": "passed",
    "target": "0x004033F4",
    "receiver": "ECX",
    "out_array_arg": "[ESP+0x14] after prologue",
    "count_helper": "0x00403470",
    "allocator": "0x00454810.vtable+0x04",
    "slot_count_offset": "0x04",
    "slot_array_offset": "0x0C",
    "node_link_offset": "0x08",
    "output_value_offset": "0x04",
    "ret_cleanup": "0x4",
}))
