import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-412190-parser-materializer-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8b 85 10 01 00 00" in row(0x4121BD)
assert "8b 99 04 30 04 00" in row(0x4121CD)
assert "c2 0c 01" in row(0x412341)
assert "e8 d4 fd ff ff" in row(0x4121E3)
assert "e8 4f 17 ff ff" in row(0x412228)
assert "e8 b3 51 02 00" in row(0x412264)
assert "8b 0d 60 4a 45 00" in row(0x42B1AA)
assert "81 c4 f4 fe ff ff" in row(0x42B198)
assert "81 c4 f4 fe ff ff" in row(0x42B20E)
assert "81 c4 f4 fe ff ff" in row(0x42B23E)
assert "81 c4 f4 fe ff ff" in row(0x42B26E)
assert "81 c4 f4 fe ff ff" in row(0x42AFC2)
assert "e8 d0 6f fe ff" in row(0x42B1BB)
assert "e8 cd b2 00 00" in row(0x42B1C7)
assert "89 b4 83 5c 05 00 00" in row(0x42B1CC)
assert "8b 0d 60 4a 45 00" in row(0x42AFD4)
assert "c7 84 24 08 01 00 00 00 00 00 00" in row(0x42AFDA)
assert "e8 a6 71 fe ff" in row(0x42AFE5)
assert "e8 2b f4 ff ff" in row(0x42AFF0)
assert "89 b4 83 4c 05 00 00" in row(0x42AFF6)
assert "89 83 4c 05 00 00" in row(0x42B203)
assert "8b 0d 60 4a 45 00" in row(0x42B220)
assert "c7 84 24 08 01 00 00 00 00 00 00" in row(0x42B226)
assert "e8 5a 6f fe ff" in row(0x42B231)
assert "89 83 50 05 00 00" in row(0x42B236)
assert "8b 0d 60 4a 45 00" in row(0x42B250)
assert "c7 84 24 08 01 00 00 00 00 00 00" in row(0x42B256)
assert "e8 2a 6f fe ff" in row(0x42B261)
assert "89 83 58 05 00 00" in row(0x42B266)
assert "8b 0d 60 4a 45 00" in row(0x42B280)
assert "c7 84 24 08 01 00 00 00 00 00 00" in row(0x42B286)
assert "e8 fa 6e fe ff" in row(0x42B291)
assert "89 83 54 05 00 00" in row(0x42B296)
assert data["result"] == "412190_shared_context_materializer_contract_partial_semantics_blocked"
print({"status":"passed", "materializer":"0x00412190", "ordinary_parser_calls":4, "special_parser_calls":1, "parser_total":5, "nested_42AF38_calls":1, "ret_cleanup":"0x10C"})
