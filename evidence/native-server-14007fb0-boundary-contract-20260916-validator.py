import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-14007fb0-boundary-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
server = Path(r"E:/Games/zlato2/Server.dll")
assert hashlib.sha256(server.read_bytes()).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "14007fb0: 55", "14007fb1: 8b ec", "14007fc8: 51",
    "14007fd3: 8b 8c 24 8c 2c 00 00", "14007fe6: 8b 41 48",
    "14007fe9: d9 45 08", "14007ff7: 74 09", "14007ff9: 8b c1",
    "14007ffb: 8b 50 18", "14008002: dd 45 d8", "14008012: c2 08 00",
    "14008055: 8b 45 ec", "14008058: 8b 50 48", "14008063: 8b 78 4c",
    "14008068: c1 ee 03", "14008081: 23 c6", "140085e5: 8b e5",
    "140085e8: c2 08 00", "1400c375: 8b ce", "1400c377: e8 34 bc ff ff",
    "14007e20: 57", "14007e2e: ff 50 04", "14007e42: f3 a5",
    "14007e48: ff 50 0c", "14007e53: ff 52 10", "1400d7e4: 55",
    "1400d7f0: 89 51 4c", "1400d7f3: 89 51 48",
    "1400ddf7: c7 41 18 01 00 00 00", "1400de2c: 55",
    "1400de8e: 8b 43 4c", "1400dea1: c7 43 4c 00 00 00 00",
    "1400dea8: c7 43 48 00 00 00 00",
    "1400de66: c7 45 fc ff ff ff ff",
    "1400de7b: 8b 0d 24 8e 08 14",
    "1400de84: ff 52 08",
    "1400de8e: 8b 43 4c",
    "1400dea1: c7 43 4c 00 00 00 00",
    "1400dea8: c7 43 48 00 00 00 00",
):
    assert row in text, row
assert d["contract"]["receiver"] == "ECX is the outer context object; context+0x48 and context+0x4C are direct fields"
assert d["result"] == "14007fb0_direct_outer_field_contract_restored"
print({"status":"passed","outer_fields":"+0x18 gate,+0x48 count,+0x4C bitmap","lifecycle":"0x14007E20 callbacks unresolved","result":d["result"]})
