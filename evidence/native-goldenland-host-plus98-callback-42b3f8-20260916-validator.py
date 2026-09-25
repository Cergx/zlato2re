import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-host-plus98-callback-42b3f8-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "57" in row(0x42B3F8)
assert "83 ec 0c" in row(0x42B3FA)
assert "8b e9" in row(0x42B3FD)
assert "8d 04 24" in row(0x42B3FF)
assert "50" in row(0x42B402)
assert "83 c5 08" in row(0x42B403)
assert "8b cd" in row(0x42B406)
assert "e8 e7 7f fd ff" in row(0x42B408)
assert "89 9e 48 05 00 00" in row(0x42B42E)
assert "89 9e 48 05 00 00" in row(0x42B438)
assert "c7 82 48 05 00 00 01 00 00 00" in row(0x42B46E)
assert "50" in row(0x42B482)
assert "52" in row(0x42B483)
assert "6a 00" in row(0x42B486)
assert "e8 1b 7e fd ff" in row(0x42B488)
assert "c3" in row(0x42B492)
assert data["result"] == "host_plus98_callback_batch_state_contract_resolved"
print(json.dumps({
    "status": "passed",
    "target": "0x0042B3F8",
    "receiver_delta": "0x08",
    "enumerator": "0x004033F4",
    "state_offset": "0x548",
    "consumer": "0x004032A8",
    "abi": "ECX receiver, zero explicit entry stack args, plain RET",
}))
