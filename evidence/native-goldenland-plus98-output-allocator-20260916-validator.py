import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
image = Path(r"E:/Games/zlato22/GoldenLand.exe")
disassembly = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-plus98-output-allocator-20260916.json"
raw = image.read_bytes()
text = disassembly.read_bytes()
rows = text.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["disassembly_source_sha256"] == hashlib.sha256(text).hexdigest()

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

base = 0x4C000 + (0x80FA8 - 0x7F000)
assert base == 0x4DFA8
entries = [int.from_bytes(raw[base + i * 4:base + i * 4 + 4], "little") for i in range(4)]
assert entries == [0x40D14C, 0x40D13C, 0x40D128, 0x40D150]
assert "6a 04" in row(0x40D0F8)
assert "c7 00 a8 0f 48 00" in row(0x40D104)
assert "a3 10 48 45 00" in row(0x40D10A)
assert "ff 74 24 04" in row(0x40D13C)
assert "e8 ab a3 02 00" in row(0x40D140)
assert "c2 0c 00" in row(0x40D146)
assert "ff 52 04" in row(0x403431)
assert "89 03" in row(0x403434)
assert data["result"] == "plus98_output_allocator_target_and_forwarded_size_resolved"
print(json.dumps({
    "status": "passed",
    "global": "0x00454810",
    "vtable": "0x00480FA8",
    "slot04": "0x0040D13C",
    "forwarded_helper": "0x004374F0",
    "size_source": "4*count",
    "cleanup": "RET 0xC",
}))
