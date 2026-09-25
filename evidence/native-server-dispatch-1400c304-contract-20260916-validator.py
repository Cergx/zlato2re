import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "evidence/native-server-dispatch-1400c304-contract-20260916.json"
d = json.loads(E.read_text(encoding="utf-8"))
server = Path(r"E:/Games/zlato2/Server.dll")
assert hashlib.sha256(server.read_bytes()).hexdigest() == d["binary_sha256"]
source = ROOT / d["source"]
text = source.read_text(encoding="utf-8", errors="replace").lower()
assert hashlib.sha256(source.read_bytes()).hexdigest() == d["source_sha256"]
assert d["contract"]["receiver"] == "ECX = global context object [0x14088E00], loaded by upstream caller"
assert d["contract"]["argument"] == "one stack argument at entry+0x28, copied to EDI"
for row in (
    "1400c304: 57",
    "14018333: 8b 0d 00 8e 08 14",
    "1400c30b: 8b f1",
    "1400c30d: 8b 7c 24 28",
    "1400c311: 3b 7e 14",
    "1400c314: 74 08",
    "1400c319: e8 02 bb ff ff",
    "1400c321: e8 52 13 00 00",
    "1400c32b: e8 e0 12 00 00",
    "1400c335: e8 86 08 00 00",
    "1400c342: d8 0d d4 db 08 14",
    "1400c34a: d8 05 d8 db 08 14",
    "1400c326: 8b d8",
    "1400c330: 8b e8",
    "1400c361: db 44 24 04",
    "1400c375: 8b ce",
    "1400c377: e8 34 bc ff ff",
    "1400c37f: e8 18 9e ff ff",
    "1400c36a: d9 1c 24",
    "1400c36d: c7 44 24 04 16 00 00 00",
    "1400c389: 3d e7 03 00 00",
    "1400c390: b8 e7 03 00 00",
    "1400c39f: b8 01 00 00 00",
    "1400c3a4: 83 c4 14",
    "1400c3ab: c2 04 00",
    "1400c384: 83 f8 01",
    "1400c387: 7e 16",
    "1401832b: e8 d4 3f ff ff",
):
    assert row in text, row
assert d["result"] == "1400c304_receiver_metric_dispatch_and_clamped_result_contract_resolved"
print({"status":"passed","entry":"0x1400C304","result":d["result"]})
