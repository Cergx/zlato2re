import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re')
E = json.loads((ROOT / 'evidence/native-server-1407136d-existing-range-contract-20260916.json').read_text())
for key in ('source', 'caller_source', 'census_source'):
    item = E[key]
    assert hashlib.sha256((ROOT / item['path']).read_bytes()).hexdigest() == item['sha256']
assert hashlib.sha256((ROOT / E['census_source']['input_path']).read_bytes()).hexdigest() == E['census_source']['input_sha256']
assert E['entry'] == '0x1407136D'
assert any('page-base+0xF8' in x and 'requested size byte' in x for x in E['PROVEN'])
assert any('recognizes zero bytes' in x and 'rejects the request' in x for x in E['PROVEN'])
assert any('advances the block pointer by 8 bytes' in x and 'returns zero' in x for x in E['PROVEN'])
assert any('0x14071240' in x and 'already committed pages' in x for x in E['PROVEN'])
assert E['result'] == '1407136d_proven_existing_page_block_allocator'
print({'status': 'passed', 'result': E['result']})
