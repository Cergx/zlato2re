import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-46d800-timestamp-writer-census-20260916.json"
SOURCE = ROOT / "evidence/native-parser-dispatcher-full-disassembly-20260916.txt"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
text = SOURCE.read_text(encoding="utf-8").lower()
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == data["source_sha256"]
for address in ("46d808", "46d80c", "46d810", "46d814"):
    assert address not in text
assert "408fe9" in text and "ff 15 38 30 44 00" in text
assert "408ffa" in text and "ff 15 38 30 44 00" in text
assert data["result"] == "46d800_direct_writer_boundary_resolved_via_pe_iat"
print({
    "status": "passed",
    "direct_field_addresses_absent": ["0x0046D808", "0x0046D80C", "0x0046D810", "0x0046D814"],
    "indirect_writer_boundary": "0x00443038",
    "result": data["result"],
})
