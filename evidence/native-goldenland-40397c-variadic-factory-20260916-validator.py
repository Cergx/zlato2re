import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
source = root / "native-parser-dispatcher-full-disassembly-20260916.txt"
artifact = root / "native-goldenland-40397c-variadic-factory-20260916.json"
raw = source.read_bytes()
rows = raw.decode("utf-8").splitlines()
literal_source = root / "native-level-parser-object-init-40f1a8-address-map-dump-20260916.txt"
literal_raw = literal_source.read_bytes()
literal_lines = literal_raw.decode("utf-8").splitlines()
data = json.loads(artifact.read_text(encoding="utf-8"))
assert data["source_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["literal_source_sha256"] == hashlib.sha256(literal_raw).hexdigest()

dump_rows = {}
for line in literal_lines:
    match = __import__("re").match(r"\s*([0-9a-fA-F]+)\s+((?:[0-9a-fA-F]{8}\s+)+)", line)
    if match:
        dump_rows[int(match.group(1), 16)] = b"".join(bytes.fromhex(word) for word in match.group(2).split())

def literal_cstr(address):
    bases = sorted(base for base in dump_rows if base <= address)
    assert bases
    base = bases[-1]
    out = bytearray(dump_rows[base][address - base:])
    while b"\0" not in out:
        next_base = base + len(dump_rows[base])
        assert next_base in dump_rows
        base = next_base
        out.extend(dump_rows[base])
    return bytes(out).split(b"\0", 1)[0].decode("ascii")

def row(address):
    prefix = f"{address:06x}:"
    return next(value.lower().lstrip() for value in rows if value.lower().lstrip().startswith(prefix))

assert "8b 15 20 45 45 00" in row(0x40397D)
assert "83 e0 01" in row(0x403985)
assert "c1 e0 0a" in row(0x40398D)
assert "8d 98 20 3d 45 00" in row(0x403997)
assert "83 c2 01" in row(0x403990)
assert "e8 43 32 03 00" in row(0x4039A4)
assert "83 c4 0c" in row(0x4039AB)
assert "c3" in row(0x4039AF)
assert "8b 45 08" in row(0x436BF2)
assert "56" in row(0x436BF5)
assert "ff 75 10" in row(0x436BF6)
assert "ff 75 0c" in row(0x436C02)
assert "c7 45 ec 42 00 00 00" in row(0x436C05)
assert "8d 55 0c" in row(0x41221D)
assert "52" in row(0x412220)
assert "50" in row(0x412221)
assert "51" in row(0x412222)
assert "68 d8 18 48 00" in row(0x412223)
assert "e8 4f 17 ff ff" in row(0x412228)
assert "8d 55 0c" in row(0x4123DD)
assert "52" in row(0x4123E0)
assert "68 3c 19 48 00" in row(0x4123E1)
assert "e8 91 15 ff ff" in row(0x4123E6)
assert "8d 45 0c" in row(0x412446)
assert "50" in row(0x412449)
assert literal_cstr(0x4818D8) == "Forced index %d does not match index %d for sound %s"
assert literal_cstr(0x48193C) == "Can't register sound %s"
assert literal_cstr(0x481910) == "Can't register sound (out of freepos) %s"
assert literal_cstr(0x48193C) != literal_cstr(0x481910)
assert literal_cstr(0x48193C) != literal_cstr(0x4818D8)
assert data["result"] == "40397c_rotating_400_byte_variadic_formatter_contract_proven_format_semantics_open"
print({"status":"passed", "formatter":"0x0040397C", "bridge":"0x00436BEC", "workspace_base":"0x00453D20", "workspace_size":"0x400", "parser_varargs":"3"})
