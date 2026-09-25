import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1406c18e-contract-20260916.json').read_text())
D = ROOT / Path(E['disassembly']).name
assert hashlib.sha256(D.read_bytes()).hexdigest() == E['disassembly_sha256']
assert E['calling_convention'] == 'cdecl_one_size_argument'
assert any('Mode 3 calls 0x140706C2' in x for x in E['PROVEN'])
assert any('Mode 2 rounds' in x for x in E['PROVEN'])
assert any('indirect import at 0x140770A4' in x for x in E['PROVEN'])
assert E['result'] == '1406c18e_size_allocator_facade_three_modes'
print({'status': 'passed', 'result': E['result']})
