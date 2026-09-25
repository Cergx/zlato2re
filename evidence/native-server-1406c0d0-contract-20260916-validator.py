import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1406c0d0-contract-20260916.json').read_text())
for item in E['sources'].values():
    assert hashlib.sha256((ROOT / Path(item['path']).name).read_bytes()).hexdigest() == item['sha256']
assert E['entry'] == '0x1406C0D0'
assert any('scans the first string' in x and 'returns zero on no match' in x for x in E['PROVEN'])
assert any('0x140701C2' in x and 'module path occurs' in x for x in E['PROVEN'])
assert any('base argument 10' in x for x in E['PROVEN'])
assert E['result'] == '1406c0d0_proven_substring_search_and_selector_format_boundary'
print({'status': 'passed', 'result': E['result']})
