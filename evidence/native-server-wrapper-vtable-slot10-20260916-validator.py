import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-wrapper-vtable-slot10-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
b = Path(r"E:/Games/zlato2/Server.dll")
data = b.read_bytes()
assert hashlib.sha256(data).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
pe = struct.unpack_from("<I", data, 0x3C)[0]
coff = pe + 4
nsec = struct.unpack_from("<H", data, coff + 2)[0]
sizeopt = struct.unpack_from("<H", data, coff + 16)[0]
opt = coff + 20
assert struct.unpack_from("<H", data, opt)[0] == 0x10B
base = struct.unpack_from("<I", data, opt + 28)[0]
rva = 0x1408F778 - base
sec = opt + sizeopt
raw = None
for i in range(nsec):
    off = sec + i * 40
    name = data[off:off+8].rstrip(b"\0").decode("ascii", "replace")
    vs, va, rawsz, rawptr = struct.unpack_from("<IIII", data, off + 8)
    if va <= rva < va + max(vs, rawsz):
        raw = data[rawptr + rva - va:rawptr + rva - va + 0x20]
        assert name == ".data1"
        break
assert raw is not None
assert raw.hex() == d["vtable"]["window_0x20"]
assert struct.unpack_from("<I", raw, 0x10)[0] == 0x14024960
for row in (
    "14028b46: e8 f1 3c 03 00",
    "14028b4b: 8b d8",
    "14028ba0: 89 1c b2",
    "14024a3a: c7 45 00 78 f7 08 14",
    "14024960: 56",
    "14024977: 3b 05 1c 8e 08 14",
    "14024988: e8 fb 37 01 00",
    "140249c2: 8b 15 1c 8e 08 14",
):
    assert row in text, row
assert d["result"] == "size8_server_wrapper_vtable_slot10_resolved_to_timestamp_gated_update"
print({"status":"passed","vtable_slot":"0x1408F778+0x10","target":"0x14024960","family":"size8","result":d["result"]})
