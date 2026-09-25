import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
image = Path(r"E:/Games/zlato22/GoldenLand.exe")
disassembly = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-host-plus98-vtable-boundary-20260916.json"
raw = image.read_bytes()
text = disassembly.read_bytes()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["disassembly_source_sha256"] == hashlib.sha256(text).hexdigest()
assert data["host_object"] == "0x0046C200"
assert data["pointed_object"] == "0x0046C1E8"

mapping = data["pe_mapping"]
assert mapping == {
    "image_base": "0x00400000",
    "data1_rva": "0x0007F000",
    "data1_raw": "0x0004C000",
    "vtable_va": "0x004852D8",
    "vtable_raw": "0x000522D8",
}
offset = int(mapping["vtable_raw"], 16)
entries = [int.from_bytes(raw[offset + i * 4:offset + i * 4 + 4], "little") for i in range(8)]
assert entries == [0x42B2B8, 0x42B3F8, 0x42BD08, 0x42BD34, 0x42BEDC, 0x42BF60, 0x42C024, 0x42C1B8]

lines = text.decode("utf-8").splitlines()
def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in lines if value.lower().lstrip().startswith(prefix))

assert "a1 e8 c1 46 00" in row(0x42C492)
assert "a3 98 c2 46 00" in row(0x42C497)
assert "c7 01 d8 52 48 00" in row(0x42C0E3)
assert "a3 e8 c1 46 00" in row(0x42CCEB)
assert data["result"] == "host_plus98_slot04_static_target_resolved"
print(json.dumps({
    "status": "passed",
    "host_object": "0x0046C200",
    "pointed_object": "0x0046C1E8",
    "vtable": "0x004852D8",
    "slot04": "0x0042B3F8",
    "slot0c": "0x0042BD34",
    "slot18": "0x0042C024",
}))
