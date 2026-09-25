import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-140700d9-selector-20260916.json').read_text())
for item in E['disassembly_sources'].values():
    assert hashlib.sha256((ROOT / Path(item['path']).name).read_bytes()).hexdigest() == item['sha256']
assert hashlib.sha256((ROOT / Path(E['helper_contract']).name).read_bytes()).hexdigest() == E['helper_contract_sha256']
assert hashlib.sha256((ROOT / Path(E['imports']).name).read_bytes()).hexdigest() == E['imports_sha256']
assert hashlib.sha256((ROOT / Path(E['host_linker_evidence']).name).read_bytes()).hexdigest() == E['host_linker_evidence_sha256']
assert E['entry'] == '0x140700D9'
assert any('returns mode 1 immediately' in x for x in E['PROVEN'])
assert any('direct accepted modes are 1, 2, or 3' in x for x in E['PROVEN'])
assert any('host these bytes are 06 00' in x and 'mode 3' in x for x in E['PROVEN'])
assert any('OptionalHeader MajorLinkerVersion' in x for x in E['INFERRED'])
assert E['result'] == '140700d9_proven_environment_and_version_mode_selector'
print({'status': 'passed', 'result': E['result']})
