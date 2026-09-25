import hashlib
import json
import re
import struct
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-registration-api-callers-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def has(address, opcode):
    assert opcode in line(address)

def calls(target):
    observed = set()
    for text in rows:
        m = re.match(r"([0-9a-f]+):\s+([0-9a-f ]+)\s+calll\s+0x([0-9a-f]+)", text, re.I)
        if not m:
            continue
        op = bytes.fromhex(m.group(2).strip())
        if len(op) == 5 and op[0] == 0xE8:
            address = int(m.group(1), 16)
            if address + 5 + struct.unpack("<i", op[1:])[0] == target:
                observed.add(address)
    return observed

api_a = {0x1401E321,0x14048CBF,0x1404969D,0x1404AB27,0x1404B46C,0x1404B80C,0x1404CF6D,0x1404CFCC}
api_b = {0x1402EB69,0x1402EB7E,0x1402EDF0,0x1404A138,0x1404AFB0,0x1404C964}
assert calls(0x1404E3A4) == api_a
assert calls(0x1404EC2C) == api_b
for address, opcode in {
    0x1401E321:"e8 7e 00 03 00", 0x1401E329:"89 82 4c 0f 00 00",
    0x14048CBF:"e8 e0 56 00 00", 0x14048CC4:"83 f8 ff",
    0x1404969D:"e8 02 4d 00 00", 0x140496A2:"83 f8 ff",
    0x1404AB27:"e8 78 38 00 00", 0x1404AB2F:"74 0e",
    0x1404B46C:"e8 33 2f 00 00", 0x1404B47B:"83 f8 ff",
    0x1404B80C:"e8 93 2b 00 00", 0x1404B811:"83 f8 ff",
    0x1404CF6D:"e8 32 14 00 00", 0x1404CF72:"89 44 24 08", 0x1404CF91:"83 f8 ff",
    0x1404CFCC:"e8 d3 13 00 00", 0x1404CFD1:"83 f8 ff",
    0x1404AFB0:"e8 77 3c 00 00", 0x1404AFB8:"83 f8 ff",
    0x1404C964:"e8 c3 22 00 00", 0x1404C96F:"83 fa ff",
}.items(): has(address, opcode)
assert data["result"]["apis"]["0x1404E3A4"]["count"] == len(api_a)
assert data["result"]["apis"]["0x1404EC2C"]["count"] == len(api_b)
assert data["result"]["return"] == "global object ID or -1"
print(json.dumps({"status":"passed","api_0x1404E3A4_callers":len(api_a),"api_0x1404EC2C_callers":len(api_b),"return":"global object ID or -1"}))
