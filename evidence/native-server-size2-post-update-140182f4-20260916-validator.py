import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-size2-post-update-140182f4-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
server = Path(r"E:/Games/zlato2/Server.dll")
assert hashlib.sha256(server.read_bytes()).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
for row in (
    "140183d5: e8 1a ff ff ff",
    "140182f4: 55",
    "140182f7: 8b 85 f4 05 00 00",
    "140182fd: 3d ff 00 00 00",
    "14018302: 74 42",
    "14018346: a1 08 91 07 14",
    "1401834b: 89 45 24",
    "140182f5: 8b e9",
    "14018304: 89 45 24",
    "1401830a: 8b 0d 00 8e 08 14",
    "1401831c: 89 45 2c",
    "14018325: 89 55 30",
    "14018328: 89 45 34",
    "1401831f: 8b 85 04 15 00 00",
    "1401832b: e8 d4 3f ff ff",
    "14018339: 89 45 38",
    "1401833c: e8 6f 40 ff ff",
    "14018341: 89 45 3c",
):
    assert row in text, row
assert d["result"] == "size2_post_update_payload_and_dispatch_contract_resolved"
print({"status":"passed","entry":"0x140182F4","calls":["0x1400C304","0x1400C3B0"],"result":d["result"]})
