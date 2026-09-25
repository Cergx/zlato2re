import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1406c150-contract-20260916.json').read_text())
D = ROOT / 'native-server-1406c150-contract-20260916.txt'
assert hashlib.sha256(D.read_bytes()).hexdigest() == E['disassembly_sha256']
assert hashlib.sha256((ROOT / Path(E['allocator_contract']).name).read_bytes()).hexdigest() == E['allocator_contract_sha256']
assert any('0x1406C150 is a leaf wrapper' in x for x in E['PROVEN'])
assert any('size expression' in x for x in E['PROVEN'])
assert E['result'] == '1406c150_one_argument_size_checked_wrapper'
print({'status': 'passed', 'result': E['result']})
