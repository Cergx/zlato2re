import hashlib
import json
import struct
from pathlib import Path

root = Path(__file__).parent
source = root / "native-server-full-disassembly-20260916.txt"
artifact = root / "native-server-provider-vtable-14088dfc-contract-20260916.json"
slot_artifact = root / "native-server-provider-slot2c-contract-20260916.json"
server = Path(r"E:\Games\zlato22\Server.dll")
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
slot_data = json.loads(slot_artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
server_raw = server.read_bytes()
assert hashlib.sha256(server_raw).hexdigest() == slot_data["provenance"]["module_sha256"]

def row(address):
    return next(x.lower() for x in rows if x.lower().startswith(f"{address:08x}:"))

def has(address, opcode):
    text = row(address)
    assert opcode in text, (hex(address), opcode, text)

refs = [x for x in rows if "14088dfc" in x.lower()]
loads = [x for x in refs if "8b 0d fc 8d 08 14" in x.lower()]
writes = [x for x in refs if "89 0d fc 8d 08 14" in x.lower()]
assert len(loads) == 24, len(loads)
assert len(writes) == 1, len(writes)
assert row(0x1405CC91).startswith("1405cc91: 89 0d fc 8d 08 14")
has(0x1405CC8E, "8b 4a 24")
has(0x1404ED87, "8b 0d fc 8d 08 14")
has(0x1404ED9E, "ff 53 2c")
assert data["result"] == {
    "status":"provider_vtable_static_slot_resolved",
    "global":"0x14088DFC",
    "writer":"0x1405CC91",
    "source_offset":"+0x24",
    "vtable":"0x14092EA0",
    "slot":"+0x2C",
    "slot_entry":"0x14092ECC",
    "target":"0x140334D8",
    "direct_writer_count":1,
    "direct_load_count":24,
}
assert row(0x140334D8).startswith("140334d8: 55")
pe = struct.unpack_from("<I", server_raw, 0x3C)[0]
sections = struct.unpack_from("<H", server_raw, pe + 6)[0]
opt_size = struct.unpack_from("<H", server_raw, pe + 20)[0]
section_base = pe + 24 + opt_size
rva = 0x14092ECC - 0x14000000
mapped_offset = None
for index in range(sections):
    section = section_base + index * 40
    virtual_size, virtual_address, raw_size, raw_offset = struct.unpack_from("<IIII", server_raw, section + 8)
    if virtual_address <= rva < virtual_address + max(virtual_size, raw_size):
        mapped_offset = raw_offset + rva - virtual_address
        break
assert mapped_offset == 0x86ECC
assert server_raw[mapped_offset:mapped_offset + 4] == bytes.fromhex("d8340314")
assert struct.unpack_from("<I", server_raw, mapped_offset)[0] == 0x140334D8
assert slot_data["provenance"]["raw_bytes"] == "d8340314"
assert slot_data["provenance"]["dword_le"] == "0x140334D8"
print(json.dumps({"status":"passed","global":"0x14088DFC","writer":"0x1405CC91","direct_loads":24,"slot":"+0x2C","resolution":"static","target":"0x140334D8","raw_offset":"0x86ECC"}))
