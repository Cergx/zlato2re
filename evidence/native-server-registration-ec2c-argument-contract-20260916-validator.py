import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-registration-ec2c-argument-contract-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()

def has(address, opcode):
    prefix = f"{address:08x}:"
    text = next(x.lower() for x in rows if x.lower().startswith(prefix))
    assert opcode in text, (hex(address), opcode, text)

for address, opcode in {
    0x1404EC2C: "55",
    0x1404EC2D: "8b ec",
    0x1404ED8D: "8b 55 08",
    0x1404ED9E: "ff 53 2c",
    0x1404EE7B: "8b 5d e0",
    0x1404EE87: "8d 4b 08",
    0x1404EE8A: "8b 45 10",
    0x1404EE8D: "89 82 b0 00 00 00",
    0x1404EFBE: "8b 45 0c",
    0x1404F080: "c2 0c 00",
    # caller 0x1402EB69: ECX, arg8, argC, arg10
    0x1402EB5D: "8b 4d e0",
    0x1402EB60: "8d 95 a0 f5 ff ff",
    0x1402EB66: "6a 00",
    0x1402EB68: "52",
    0x1402EB5A: "ff 76 30",
    0x1402EB69: "e8 be 00 02 00",
    # caller 0x1402EB7E: ECX, arg8, argC, arg10
    0x1402EB70: "8b 4d e0",
    0x1402EB73: "8d 95 a0 f5 ff ff",
    0x1402EB79: "6a 01",
    0x1402EB7B: "6a 00",
    0x1402EB7D: "52",
    0x1402EB7E: "e8 a9 00 02 00",
    # caller 0x1402EDF0: ECX, arg8, argC, arg10
    0x1402EDE5: "8d 85 ac fe ff ff",
    0x1402EDEB: "6a 01",
    0x1402EDED: "6a 00",
    0x1402EDEF: "50",
    0x1402EDF0: "e8 37 fe 01 00",
    # caller 0x1404A138: ECX, arg8, argC, arg10
    0x1404A12A: "8b 4d fc",
    0x1404A12D: "8d 85 7c ce ff ff",
    0x1404A133: "53",
    0x1404A136: "53",
    0x1404A137: "50",
    0x1404A138: "e8 ef 4a 00 00",
    # caller 0x1404AFB0: ECX, arg8, argC, arg10
    0x1404AFA0: "8b 45 d4",
    0x1404AFA3: "8b 4d c8",
    0x1404AFA6: "8d 95 7c ce ff ff",
    0x1404AFAC: "6a 01",
    0x1404AFAE: "50",
    0x1404AFAF: "52",
    0x1404AFB0: "e8 77 3c 00 00",
    # caller 0x1404C964: ECX, arg8, argC, arg10
    0x1404C951: "8d 94 24 10 01 00 00",
    0x1404C958: "ff b3 b0 00 00 00",
    0x1404C95E: "53",
    0x1404C95F: "52",
    0x1404C960: "8b 4c 24 14",
    0x1404C964: "e8 c3 22 00 00",
    # ignored returns
    0x1402EB6E: "eb 13",
    0x1402EB83: "8b 35 bc 91 08 14",
    0x1402EDF5: "8b 45 0c",
    0x1404A13D: "8b c6",
    # checked returns
    0x1404AFB5: "89 45 dc",
    0x1404AFB8: "83 f8 ff",
    0x1404C969: "89 44 24 14",
    0x1404C96F: "83 fa ff",
}.items():
    has(address, opcode)

# The epilogue is located by the unique ret 0x0C in the function range.
assert any("c2 0c 00" in x.lower() for x in rows if x.lower().startswith("1404f"))
assert data["result"] == {
    "status":"ec2c_argument_contract_proven",
    "stack_args":3,
    "return_cleanup":"ret 0x0C",
    "arg8":"provider slot +0x2C input",
    "argC":"optional source/template",
    "arg10":"stored at object +0xB0",
}
print(json.dumps({"status":"passed","function":"0x1404EC2C","stack_args":3,"return_cleanup":"ret 0x0C"}))
