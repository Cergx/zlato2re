import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
E = json.loads((ROOT / 'native-server-14088e8c-guards-census-20260916.json').read_text())
for key, digest_key in (('caller_disassembly', 'caller_disassembly_sha256'), ('guard_writer_scan', 'guard_writer_scan_sha256')):
    assert hashlib.sha256((ROOT.parent / E[key]).read_bytes()).hexdigest() == E[digest_key]
mods = E['module_literal_census']
assert all(not mods[name]['0x14088E8C'] and not mods[name]['0x14088E90'] for name in ('GoldenLand.exe', 'Client.dll', 'dare.dll', 'version.dll'))
assert len(mods['Server.dll']['0x14088E8C']) == 3
assert len(mods['Server.dll']['0x14088E90']) == 5
assert E['server_interpretation']['handler_callers'] == ['0x1406C9F7 calls 0x14071BE8']
assert E['result'] == '14088e8c_90_no_static_writer_or_external_literal_found'
print({'status': 'passed', 'result': E['result'], 'external_modules': 4})
