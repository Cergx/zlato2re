import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
artifact = root / "native-goldenland-437360-byte-table-20260916.json"
binary = Path("E:/Games/zlato2/GoldenLand.exe")
data = json.loads(artifact.read_text(encoding="utf-8"))
raw = binary.read_bytes()
assert hashlib.sha256(raw).hexdigest() == data["binary_sha256"]
assert data["file_offset"] == "0x450C8"
chunk = raw[0x450C8:0x450C8 + 5]
assert chunk == bytes.fromhex("27 22 3b 2c 00")
assert chunk.split(b"\0", 1)[0] == b"'\";,"
assert data["virtual_address"] == "0x004450C8"
assert data["section"] == ".data"
assert data["result"] == "4450c8_character_table_extracted_and_linked"
print({
    "status": "passed",
    "binary_sha256": hashlib.sha256(raw).hexdigest(),
    "virtual_address": "0x004450C8",
    "file_offset": "0x450C8",
    "bytes_hex": chunk.hex(" "),
    "value": "'\";,",
})
