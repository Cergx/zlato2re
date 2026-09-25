import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-bitmap-clear-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def has(address, opcode):
    line = next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))
    assert opcode in line

for address, opcode in {
    0x1404D73C:"8b 72 10", 0x1404D760:"8b 43 14", 0x1404D763:"8b fd", 0x1404D765:"c1 ef 03",
    0x1404D7C3:"8b 7b 0c", 0x1404D7C6:"8b 04 af", 0x1404D7C9:"8b 3d f8 8d 08 14",
    0x1404D978:"c7 04 b7 00 00 00 00", 0x1404D97F:"8b 3d f8 8d 08 14",
    0x1404D988:"8d 77 14", 0x1404D98B:"89 34 24", 0x1404D9D8:"8b 34 24",
    0x1404D9E3:"8b 76 0c", 0x1404D9E6:"35 ff 00 00 00", 0x1404D9EB:"20 04 37",
}.items(): has(address, opcode)
assert data["result"] == {"status":"bitmap_clear_unregister_proven","function":"0x1404D724","argument":"subregistry pointer in ECX","id_source":"subregistry+0x0C[EBP]","clear_site":"0x1404D9EB","slot_array":"owner+0x18[object_id]","bitmap":"owner+0x20[object_id>>3]","operation":"bitmap[id>>3] &= ~(1<<(id&7))"}
print(json.dumps({"status":"passed","clear_site":"0x1404D9EB","operation":"bitmap[id>>3] &= ~(1<<(id&7))","unregister":"proven"}))
