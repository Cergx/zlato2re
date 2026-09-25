import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-bitmap-consumer-caller-flow-20260916.json"
raw = source.read_bytes()
text = raw.decode("utf-8").lower()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
expected = {
    "1404e3dd:": "8b 0d f8 8d 08 14",
    "1404e3f6:": "8b 41 20",
    "1404ec59:": "8b 0d f8 8d 08 14",
    "1404ec72:": "8b 41 20",
    "1401e31f:": "8b ce",
    "1402eb5d:": "8b 4d e0",
    "1404cfc8:": "8b 4c 24 0c",
}
for address, opcode in expected.items():
    line = next(line for line in text.splitlines() if line.startswith(address))
    assert opcode in line
assert text.count("calll\t0x1404e3a4") == 8
assert text.count("calll\t0x1404ec2c") == 6
assert data["result"]["callers_0x1404E3A4"] == ["0x1401E321", "0x14048CBF", "0x1404969D", "0x1404AB27", "0x1404B46C", "0x1404B80C", "0x1404CF6D", "0x1404CFCC"]
assert data["result"]["callers_0x1404EC2C"] == ["0x1402EB69", "0x1402EB7E", "0x1402EDF0", "0x1404A138", "0x1404AFB0", "0x1404C964"]
assert data["result"]["direct_callers_total"] == 14
assert data["result"]["caller_ecx_controls_owner_map"] is False
print(json.dumps({"status":"passed", "consumer_0x1404e3a4_callers":8, "consumer_0x1404ec2c_callers":6, "total_direct_callers":14}))
