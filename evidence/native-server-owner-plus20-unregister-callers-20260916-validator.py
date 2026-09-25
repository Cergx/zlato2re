import hashlib
import json
import re
import struct
from pathlib import Path
root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-unregister-callers-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def has(address, opcode):
    assert opcode in line(address)

for address, opcode in {
    0x1404814E:"8b cb", 0x14048150:"e8 cf 55 00 00",
    0x14048B7D:"8b 4d d0", 0x14048B80:"e8 9f 4b 00 00",
    0x1404B357:"8b 4d c8", 0x1404B35A:"e8 c5 23 00 00",
    0x1404B35F:"8b 4d e8", 0x1404B362:"e8 bd 23 00 00",
    0x1404F11F:"8b 4d ec", 0x1404F128:"e8 f7 e5 ff ff",
}.items(): has(address, opcode)
observed = set()
for text in rows:
    m = re.match(r"([0-9a-f]+):\s+([0-9a-f ]+)\s+calll\s+0x([0-9a-f]+)", text, re.I)
    if not m:
        continue
    opcode = bytes.fromhex(m.group(2).strip())
    if len(opcode) == 5 and opcode[0] == 0xE8:
        address = int(m.group(1), 16)
        target = address + 5 + struct.unpack("<i", opcode[1:])[0]
        if target == 0x1404D724:
            observed.add(address)
assert observed == {0x14048150, 0x14048B80, 0x1404B35A, 0x1404B362, 0x1404F128}
assert len(observed) == data["result"]["count"]
assert data["result"] == {"status":"unregister_callers_proven","target":"0x1404D724","callers":["0x14048150","0x14048B80","0x1404B35A","0x1404B362","0x1404F128"],"count":5}
print(json.dumps({"status":"passed","target":"0x1404D724","callers":5,"contract":"unregister callers proven"}))
