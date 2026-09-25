import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-4813c8-vtable-marker-contract-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
BINARY = Path(r"E:\Games\zlato2\GoldenLand.exe")
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8")

assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == data["binary_sha256"]
raw = BINARY.read_bytes()[0x503C8:0x503C8 + 32]
assert raw.hex(" ") == data["pe_mapping"]["raw_prefix_hex"]
assert raw[:20] == b"A.\x00\x00Belaz\x00\x00\x00Sero\x00\x00\x00\x00"
assert data["pe_mapping"] == {
    "image_base": "0x00400000",
    "va": "0x004813C8",
    "rva": "0x000813C8",
    "section": ".data1",
    "section_rva": "0x0007F000",
    "raw_offset": "0x000503C8",
    "raw_prefix_hex": "41 2e 00 00 42 65 6c 61 7a 00 00 00 53 65 72 6f 00 00 00 00 63 6d 64 20 62 72 6f 61 64 63 61 73"
}
assert data["result"] == "4813c8_runtime_vtable_use_proven_population_path_open"
text = SOURCE.read_text(encoding="utf-8")
rows = {}
for line in text.splitlines():
    if ":" in line:
        address, _, _ = line.strip().partition(":")
        if len(address) == 6:
            rows[int(address, 16)] = line.lower()

def row(address):
    assert address in rows, hex(address)
    return rows[address]

marker = "c7 01 c8 13 48 00"
marker_writes = [line for line in text.splitlines() if ("c7 01 c8 13 48 00" in line.lower() or "c7 45 00 c8 13 48 00" in line.lower())]
assert len(marker_writes) == 2
assert "c7 01 c8 13 48 00" in row(0x411E78)
assert "c7 45 00 c8 13 48 00" in row(0x4112E3)
assert "e8 ea ff ff ff" in row(0x411E89)
assert "68 c0 23 01 00" in row(0x42D616)
assert "e8 82 59 fd ff" in row(0x42D655)
assert "e8 63 3c fe ff" in row(0x42D670)
assert "a3 48 4a 45 00" in row(0x42D678)
assert data["result"] == "4813c8_runtime_vtable_use_proven_population_path_open"
assert data["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print({
    "status": "passed",
    "marker": "0x004813C8",
    "static_marker_writes": len(marker_writes),
    "child_callback": "0x00411E78",
    "pe_raw_prefix": "A.\\0\\0Belaz\\0\\0\\0Sero",
    "type_identity": "open",
    "vtable_interpretation": "runtime_use_proven_raw_image_not_final",
})
