import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-bitmap-set-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def has(address, opcode):
    assert opcode in line(address)

for address, opcode in {
    0x1404E73D:"a1 f8 8d 08 14", 0x1404E745:"8d 58 14", 0x1404E75D:"8b 53 0c", 0x1404E762:"c1 ee 03", 0x1404E76C:"83 e1 07", 0x1404E76F:"d3 e0", 0x1404E771:"08 04 16", 0x1404E777:"8b 5b 04", 0x1404E77D:"89 14 bb",
    0x1404EE3E:"8b 1d f8 8d 08 14", 0x1404EE4A:"8d 4b 14", 0x1404EE5B:"8b 73 20", 0x1404EE5E:"8b d7", 0x1404EE60:"c1 ea 03", 0x1404EE6A:"83 e1 07", 0x1404EE6D:"d3 e0", 0x1404EE6F:"08 04 32", 0x1404EE75:"8b 5b 18", 0x1404EE78:"89 14 bb",
}.items(): has(address, opcode)
assert data["result"] == {"status":"bitmap_set_registration_proven","paths":["0x1404E732->0x1404E771","0x1404EE3E->0x1404EE6F"],"operation":"bitmap[id>>3] |= 1<<(id&7)","slot_array":"owner+0x18","bitmap":"owner+0x20"}
print(json.dumps({"status":"passed","paths":2,"operation":"bitmap[id>>3] |= 1<<(id&7)","registration":"proven"}))
