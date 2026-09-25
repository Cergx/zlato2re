import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1407c8e0-indirect-target-20260916.json').read_text())
for key in ('data_dump', 'target_disassembly', 'caller_disassembly', 'rdata_dump', 'imports_dump'):
    assert (ROOT / Path(E[key]).name).exists()
assert hashlib.sha256((ROOT / Path(E['imports_dump']).name).read_bytes()).hexdigest() == E['imports_dump_sha256']
M = E['va_raw_mapping']
assert M['image_base'] == '0x14000000'
assert M['section'] == '.data'
assert M['section_virtual_address'] == '0x79000' and M['section_pointer_to_raw_data'] == '0x79000'
assert M['va_dump_offset'] == '0x7C8E0' and M['raw_offset'] == '0x793E0'
assert M['va_dump_bytes'] == '35 B9 06 14' and M['file_offset_bytes'] == '12 07 17 00'
assert M['decoded_little_endian_value'] == '0x1406B935'
C = E['contract']
assert C['pointer'] == '0x1407C8E0'
assert C['initialized_value'] == '0x1406B935'
assert C['target'] == '0x1406B935 pushes (0, 1, caller_argument_at_0xC) and calls 0x1406B955'
assert '0x14077094 as TerminateProcess' in E['PROVEN'][3]
assert 'TerminateProcess(GetCurrentProcess(), 0xFF)' in E['PROVEN'][4]
assert 'ExitProcess(0xFF)' in E['PROVEN'][5]
assert E['result'] == '1407c8e0_proven_process_termination_both_branches'
print({'status': 'passed', 'result': E['result'], 'target': C['initialized_value']})
