import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-bitmap-resize-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def assert_bytes(address, opcode):
    assert opcode in line(address)

# allocator result -> saved identity -> constructor ECX -> same saved identity -> global owner
assert_bytes(0x1403002D, "e8 9a 57 fd ff")
assert_bytes(0x14030032, "89 45 a0")
assert_bytes(0x1403004A, "8b c8")
assert_bytes(0x1403004C, "e8 47 bc 01 00")
assert_bytes(0x14030051, "8b 45 a0")
assert_bytes(0x14030054, "a3 f8 8d 08 14")
chain = [next(i for i, x in enumerate(rows) if x.lower().startswith(f"{a:08x}:")) for a in (0x14030032, 0x1403004A, 0x1403004C, 0x14030051, 0x14030054)]
assert chain == sorted(chain)
# constructor -> owner subobject helper
assert_bytes(0x1404BCD7, "8b 55 ec")
assert_bytes(0x1404BCE1, "8d 4a 14")
assert_bytes(0x1404BCE6, "68 e8 03 00 00")
assert_bytes(0x1404BCF4, "e8 4f 03 00 00")
assert_bytes(0x1404C04D, "8b e9")
assert_bytes(0x1404C0A6, "8d 1c 00")
assert_bytes(0x1404C0A9, "03 db")
assert_bytes(0x1404C0C5, "c1 ee 03")
assert_bytes(0x1404C14A, "89 5d 0c")
assert_bytes(0x1404C14D, "89 45 08")
assert data["result"] == {
    "status":"global_owner_identity_and_plus20_writer_proven",
    "allocator":"0x140057CC",
    "owner_install":"0x14030054",
    "constructor":"0x1404BC98",
    "writer_function":"0x1404C048",
    "writer_commit":"0x1404C14A",
    "owner_subobject_base":"owner+0x14",
    "logical_count":1000,
    "bit_buffer_bytes":125,
}
print(json.dumps({"status":"passed", "owner_identity":"proven", "writer":"0x1404C048", "commit":"0x1404C14A", "count":1000, "bit_buffer_bytes":125}))
