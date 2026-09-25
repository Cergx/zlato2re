import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-subregistry-slot-writers-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def has(address, opcode):
    line = next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))
    assert opcode in line

for address, opcode in {
    0x1404E4EE:"8b c2", 0x1404E4F7:"e8 fc 0d 00 00", 0x1404E4FC:"89 45 ec",
    0x1404ED6A:"8b c2", 0x1404ED73:"e8 80 05 00 00", 0x1404ED78:"89 45 e8",
    0x1404F2FB:"8b d9", 0x1404F30B:"8b 6b 0c", 0x1404F33B:"8d 45 07", 0x1404F354:"8b 5b 0c",
    0x1404E8B7:"8b 57 14", 0x1404E8CB:"08 04 32", 0x1404E8CE:"8b 45 ec", 0x1404E8D1:"8b 57 0c", 0x1404E8D9:"89 04 9a",
    0x1404EEE8:"8b 7d e0", 0x1404EEEB:"8b 57 14", 0x1404EEFF:"08 04 32", 0x1404EF02:"8b 45 e8", 0x1404EF05:"8b 57 0c", 0x1404EF0D:"89 04 9a",
}.items(): has(address, opcode)
assert data["result"] == {"status":"subregistry_slot_writers_proven","field":"subregistry+0x0C[index]","writers":["0x1404E8D9","0x1404EF0D"],"bitmap_field":"subregistry+0x14","index_register":"EBX","count":2}
print(json.dumps({"status":"passed","field":"subregistry+0x0C[index]","writers":2,"contract":"proven"}))
