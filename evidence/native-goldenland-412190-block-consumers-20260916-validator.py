import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-412190-block-consumers-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8d 55 0c" in row(0x4121D3)
assert "e8 d4 fd ff ff" in row(0x4121E3)
assert "8d 55 0c" in row(0x41221D)
assert "68 d8 18 48 00" in row(0x412223)
assert "e8 4f 17 ff ff" in row(0x412228)
assert "8d 55 0c" in row(0x412298)
assert "ff 13" in row(0x41229C)
assert "8d 7d 0c" in row(0x4122BD)
assert "8d 55 0c" in row(0x4123DD)
assert "68 3c 19 48 00" in row(0x4123E1)
assert "e8 91 15 ff ff" in row(0x4123E6)
assert "8d 45 0c" in row(0x412435)
assert "ff 12" in row(0x41243D)
assert "8d 45 0c" in row(0x412446)
assert "68 10 19 48 00" in row(0x41244A)
assert "e8 28 15 ff ff" in row(0x41244F)
assert data["result"] == "412190_block_base_consumer_routing_proven_semantics_open"
print({"status":"passed", "block_base_consumers":7, "helper_calls":6, "direct_copy_loop":1})
