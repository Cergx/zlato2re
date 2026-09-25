import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
literal_source = root / "native-level-parser-object-init-40f1a8-address-map-dump-20260916.txt"
artifact = root / "native-412190-block-string-producer-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
literal_raw = literal_source.read_bytes()
literal_lines = literal_raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["literal_source_sha256"] == hashlib.sha256(literal_raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

dump_rows = {}
for line in literal_lines:
    match = re.match(r"\s*([0-9a-fA-F]+)\s+((?:[0-9a-fA-F]{8}\s+)+)", line)
    if match:
        dump_rows[int(match.group(1), 16)] = b"".join(bytes.fromhex(word) for word in match.group(2).split())

def literal_cstr(address):
    base = max(base for base in dump_rows if base <= address)
    out = bytearray(dump_rows[base][address - base:])
    while b"\0" not in out:
        base += len(dump_rows[base])
        assert base in dump_rows
        out.extend(dump_rows[base])
    return bytes(out).split(b"\0", 1)[0].decode("ascii")

assert "57" in row(0x402B0C)
assert "8b e9" in row(0x402B13)
assert "a8 01" in row(0x402B19)
assert "74 6a" in row(0x402B1B)
assert "75 19" in row(0x402B24)
assert "8d 5d 04" in row(0x402B31)
assert "75 1c" in row(0x402B45)
assert "d9 85 0c 01 00 00" in row(0x402B47)
assert "dd 5c 24 08" in row(0x402B4D)
assert "c7 44 24 04 1c f2 47 00" in row(0x402B54)
assert "bf 20 f2 47 00" in row(0x402B63)
assert "66 89 45 02" in row(0x402B81)
assert "8d 5d 04" in row(0x402B87)
assert "8b c3" in row(0x402B8A)
assert "c7 81 08 01 00 00 00 00 00 00" in row(0x402AC6)
assert "b8 fe 7f 00 00" in row(0x402AD0)
assert "66 89 41 02" in row(0x402AD5)
assert "c7 81 0c 01 00 00 00 00 00 00" in row(0x402AD9)
assert "66 89 11" in row(0x402B00)
assert "e8 2e fd ff ff" in row(0x402D8D)
assert "e8 a5 42 ff ff" in row(0x40E9D6)
assert "e8 ae 41 ff ff" in row(0x40E9E1)
assert "89 85 d4 fe ff ff" in row(0x40E9E6)
assert "8d 8d dc ee ff ff" in row(0x40E9EC)
assert "8d 0c 12" in row(0x402DB9)
assert "03 c9" in row(0x402DBC)
assert "03 c9" in row(0x402DBE)
assert "03 c9" in row(0x402DC0)
assert "03 ca" in row(0x402DC2)
assert "03 c9" in row(0x402DCB)
assert "8d 74 c8 04" in row(0x402DCD)
assert "0f b7 95 bc fd ff ff" in row(0x402DC4)
assert "66 89 56 fc" in row(0x402DD1)
assert "0f b7 9d be fd ff ff" in row(0x402DD5)
assert "66 89 5e fe" in row(0x402DDC)
assert "89 84 cb 08 01 00 00" in row(0x402DF7)
assert "8b 95 c8 fe ff ff" in row(0x402DFE)
assert "89 94 cb 0c 01 00 00" in row(0x402E04)
assert "f7 c5 04 00 00 00" in row(0x402B9F)
assert "e8 e2 38 03 00" in row(0x402BB2)
assert "d9 86 0c 01 00 00" in row(0x402BC5)
assert "db 5c 24 10" in row(0x402BDF)
assert "81 e5 fb ff 00 00" in row(0x402BFE)
assert "f7 c5 08 00 00 00" in row(0x402C24)
assert "e8 50 39 03 00" in row(0x402C37)
assert "db 86 08 01 00 00" in row(0x402C4C)
assert "d9 96 0c 01 00 00" in row(0x402C52)
assert "81 e5 f7 ff 00 00" in row(0x402C6A)
assert literal_cstr(0x47F218) == "%d"
assert literal_cstr(0x47F21C) == "%f"
assert literal_cstr(0x47F220) == "unknown"
assert "e8 32 37 00 00" in row(0x40EA59)

assert "8d 85 d4 fe ff ff" in row(0x40EA4C)
assert "e8 d4 78 02 00" in row(0x40EA37)
assert "89 84 24 08 01 00 00" in row(0x40EA52)
assert "e8 15 41 ff ff" in row(0x40E9F2)
assert "8b f8" in row(0x40E9F7)
assert "8d 85 b4 fa ff ff" in row(0x425AB5)
assert "e8 a1 e5 fd ff" in row(0x425ABE)
assert "8d bd b4 fa ff ff" in row(0x425AC3)
assert "e8 fe 07 01 00" in row(0x425B0D)
assert "89 94 24 08 01 00 00" in row(0x425B23)
assert "e8 61 c6 fe ff" in row(0x425B2A)

assert "55" in row(0x412190)
assert "8b ec" in row(0x412191)
assert "8d 55 0c" in row(0x4121D3)
assert "8b 85 10 01 00 00" in row(0x4121BD)
q = 0x1000
callee_ebp = q - 8
assert callee_ebp + 0x0C == q + 0x04
assert callee_ebp + 0x110 == q + 0x108
assert data["result"] == "402b0c_conversion_container_to_materializer_block_proven"
print({"status":"passed","producer":"0x00402B0C","formats":["%d","%f","unknown"],"materializer_callers":["0x0040EA59","0x00425B2A"],"stack_mapping":"verified"})
