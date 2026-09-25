import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-round-float-1400619c-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
server = Path(r"E:/Games/zlato2/Server.dll")
data = server.read_bytes()
assert hashlib.sha256(data).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
pe = struct.unpack_from("<I", data, 0x3C)[0]
coff = pe + 4
nsec = struct.unpack_from("<H", data, coff + 2)[0]
sizeopt = struct.unpack_from("<H", data, coff + 16)[0]
opt = coff + 20
base = struct.unpack_from("<I", data, opt + 28)[0]
sec = opt + sizeopt
for va, expected in ((0x1408D7A0, 0x3F000000), (0x1408D7A4, 0xBF000000), (0x1408D7A8, 0x00000000)):
    rva = va - base
    found = False
    for i in range(nsec):
        off = sec + i * 40
        vs, sva, rawsz, rawptr = struct.unpack_from("<IIII", data, off + 8)
        if sva <= rva < sva + max(vs, rawsz):
            assert struct.unpack_from("<I", data, rawptr + rva - sva)[0] == expected
            found = True
            break
    assert found, hex(va)
for row in (
    "1400619c: 83 ec 18",
    "1400619f: d9 44 24 1c",
    "140061a3: d8 15 a8 d7 08 14",
    "140061ac: 76 0a",
    "140061ae: d9 05 a0 d7 08 14",
    "140061b8: d9 05 a4 d7 08 14",
    "140061c0: d9 3c 24",
    "140061c7: 0d 00 0c 00 00",
    "140061d4: db 5c 24 10",
    "140061d8: d9 2c 24",
    "140061df: 83 c4 18",
    "140061e2: c3",
    "1400c37f: e8 18 9e ff ff",
):
    assert row in text, row
assert d["result"] == "1400619c_float_rounding_contract_resolved"
print({"status":"passed","entry":"0x1400619C","constants":"0.5/-0.5/0.0","result":d["result"]})
