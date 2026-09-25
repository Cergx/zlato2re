import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-140770a4-heapalloc-contract-20260916.json').read_text())
for key, digest_key in (
    ('imports', 'imports_sha256'),
    ('caller_disassembly', 'caller_disassembly_sha256'),
    ('raw_slot_evidence', 'raw_slot_evidence_sha256'),
    ('section_map', 'section_map_sha256'),
):
    assert hashlib.sha256((ROOT / Path(E[key]).name).read_bytes()).hexdigest() == E[digest_key]
assert E['slot'] == '0x140770A4'
assert E['kernel32_iat_base'] == '0x14077008'
assert E['heapfree_index'] == 38
assert E['heapalloc_index'] == 39
assert E['slot_arithmetic'] == '0x14077008 + 39*4 = 0x140770A4'
assert E['heapfree_adjacency'].startswith('0x14077008 + 38*4 = 0x140770A0')
assert E['slot_file_bytes'] == '32 7D 07 00'
assert E['result'] == '140770a4_proven_kernel32_heapalloc_fallback_abi'
print({'status': 'passed', 'result': E['result'], 'slot': E['slot']})
