import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-owner-plus20-bitmap-consumer-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def line(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def has(address, opcode):
    assert opcode in line(address)

for address, opcode in {
    0x1404E3DD:"8b 0d f8 8d 08 14", 0x1404E3E3:"8b 41 1c", 0x1404E3E9:"8d 70 07", 0x1404E3EC:"c1 ee 03", 0x1404E3F6:"8b 41 20", 0x1404E3F9:"0f b6 14 18", 0x1404E403:"74 1c", 0x1404E405:"03 db", 0x1404E40F:"f6 c2 01", 0x1404E418:"d1 ea", 0x1404E4E8:"8b 0d f8 8d 08 14", 0x1404E4F3:"83 c0 01", 0x1404E4F7:"e8 fc 0d 00 00",
    0x1404EC59:"8b 0d f8 8d 08 14", 0x1404EC5F:"8b 41 1c", 0x1404EC65:"8d 70 07", 0x1404EC68:"c1 ee 03", 0x1404EC72:"8b 41 20", 0x1404EC75:"0f b6 14 18", 0x1404EC7F:"74 1c", 0x1404EC81:"03 db", 0x1404EC8B:"f6 c2 01", 0x1404EC94:"d1 ea",
}.items(): has(address, opcode)
assert data["result"] == {"status":"bitmap_first_free_slot_contract_proven","consumers":["0x1404E3A4","0x1404EC2C"],"count_field":"owner+0x1C","bitmap_field":"owner+0x20","byte_length":"(count+7)>>3","full_byte":"0xFF","selection":"first_zero_bit"}
print(json.dumps({"status":"passed","consumers":2,"selection":"first_zero_bit","count_field":"owner+0x1C","bitmap_field":"owner+0x20"}))
