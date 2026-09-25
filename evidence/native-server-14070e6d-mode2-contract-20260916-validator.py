import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re')
E = json.loads((ROOT / 'evidence/native-server-14070e6d-mode2-contract-20260916.json').read_text())
for item in E['sources'].values():
    p = ROOT / item['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest() == item['sha256']
imports = ROOT / E['imports']
assert hashlib.sha256(imports.read_bytes()).hexdigest() == E['imports_sha256']
assert E['entry'] == '0x14070E6D'
assert any('0x400000-byte VirtualAlloc' in x and 'MEM_RESERVE=0x2000' in x for x in E['PROVEN'])
assert any('0x10000 bytes' in x and 'MEM_COMMIT=0x1000' in x for x in E['PROVEN'])
assert any('indices 0..15' in x and '0xFFFFFFF0' in x and 'indices 16..0x3FF' in x and '0xFFFFFFFF' in x for x in E['PROVEN'])
assert any('once with byte 0 and length 0x10000' in x and '16 initially committed' in x for x in E['PROVEN'])
assert E['result'] == '14070e6d_proven_mode2_private_arena_initializer'
print({'status': 'passed', 'result': E['result']})
