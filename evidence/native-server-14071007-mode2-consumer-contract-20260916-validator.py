import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re')
E = json.loads((ROOT / 'evidence/native-server-14071007-mode2-consumer-contract-20260916.json').read_text())
for key in ('source', 'metadata_census'):
    item = E[key]
    assert hashlib.sha256((ROOT / item['path']).read_bytes()).hexdigest() == item['sha256']
assert E['entries']['release_pages'] == '0x14071007'
assert any('VirtualFree(MEM_DECOMMIT=0x4000)' in x and '0xFFFFFFFF' in x for x in E['PROVEN'])
assert any('VirtualAlloc(MEM_COMMIT=0x1000' in x and 'zero-fills each committed page' in x for x in E['PROVEN'])
assert any('up to 16 pages' in x and 'root+0x0C' in x for x in E['PROVEN'])
assert any('calls 0x14070E6D' in x and 'links the new root' in x for x in E['PROVEN'])
assert any('only the initial 16 pages' in x for x in E['CONTRADICTED'])
assert E['result'] == '14071007_proven_mode2_trim_mapping_and_growth_transition'
print({'status': 'passed', 'result': E['result']})
