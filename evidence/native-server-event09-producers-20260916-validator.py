import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-event09-producers-20260916.json').read_text())
D = ROOT / Path(E['disassembly']).name
assert hashlib.sha256(D.read_bytes()).hexdigest() == E['disassembly_sha256']
assert hashlib.sha256((ROOT / Path(E['allocator_contract']).name).read_bytes()).hexdigest() == E['allocator_contract_sha256']
assert E['callsites']['0x140717FE']['event'] == '0x09'
assert E['callsites']['0x1407182D']['event'] == '0x09'
assert '== 0' in E['callsites']['0x140717FE']['guard']
assert '== 0' in E['callsites']['0x1407182D']['guard']
assert E['result'] == 'event09_two_conditional_same_callback_paths'
print({'status': 'passed', 'result': E['result'], 'callsites': sorted(E['callsites'])})
