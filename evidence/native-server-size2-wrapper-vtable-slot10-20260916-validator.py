import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-size2-wrapper-vtable-slot10-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
b = Path(r"E:/Games/zlato2/Server.dll")
data = b.read_bytes()
assert hashlib.sha256(data).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
assert d["scope"] == "size-2 family created by 0x14036978 -> 0x1405C83C(2) -> 0x14018F7C"
assert d["registration_path"] == {
    "caller": "0x14036978",
    "factory_call": "0x1403698B calls 0x1405C83C after pushing immediate 2",
    "result_store": "factory result stored at local -0x34 and passed to 0x14018990",
    "registry_insert": "result is stored into receiver+0x2564[index]"
}
pe = struct.unpack_from("<I", data, 0x3C)[0]
coff = pe + 4
nsec = struct.unpack_from("<H", data, coff + 2)[0]
sizeopt = struct.unpack_from("<H", data, coff + 16)[0]
opt = coff + 20
base = struct.unpack_from("<I", data, opt + 28)[0]
rva = 0x1408E4A8 - base
sec = opt + sizeopt
raw = None
for i in range(nsec):
    off = sec + i * 40
    name = data[off:off+8].rstrip(b"\0").decode("ascii", "replace")
    vs, va, rawsz, rawptr = struct.unpack_from("<IIII", data, off + 8)
    if va <= rva < va + max(vs, rawsz):
        assert name == ".data1"
        pos = rawptr + rva - va
        raw = data[pos:pos + 0x20]
        assert hex(pos) == "0x824a8"
        break
assert raw is not None
assert raw.hex() == d["vtable"]["window_0x20"]
assert struct.unpack_from("<I", raw, 0x10)[0] == 0x14018350
for row in (
    "14036978: 55",
    "14036989: 6a 02",
    "1403698b: e8 ac 5e 02 00",
    "140369a7: 52",
    "140369ae: e8 dd 1f fe ff",
    "140369e0: 89 04 b2",
    "14018fb5: c7 03 a8 e4 08 14",
    "14018350: 57",
    "140183b7: 8b 85 54 01 00 00",
    "140183bd: 3b 05 1c 8e 08 14",
    "140183ce: e8 b5 fd 01 00",
    "140183d5: e8 1a ff ff ff",
):
    assert row in text, row
assert d["result"] == "size2_server_wrapper_vtable_slot10_resolved_to_distinct_timestamp_update"
print({"status":"passed","vtable_slot":"0x1408E4A8+0x10","target":"0x14018350","family":"size2","result":d["result"]})
