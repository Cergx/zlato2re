import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1406c9e0-reachability-census-20260916.json').read_text())
for key, digest_key in (
    ('caller_disassembly', 'caller_disassembly_sha256'),
    ('exports_dump', 'exports_dump_sha256'),
):
    assert hashlib.sha256((ROOT / Path(E[key]).name).read_bytes()).hexdigest() == E[digest_key]
S = E['direct_relative_callscan']
expected = ['0x1406B0D0', '0x1406B8EF', '0x1406CA60', '0x1406EC86', '0x1406EF64', '0x1406F95F', '0x140717FE', '0x1407182D', '0x140718CF', '0x1407266A']
assert S['matches'] == expected
assert hashlib.sha256((ROOT / Path(S['scan_evidence']).name).read_bytes()).hexdigest() == S['scan_evidence_sha256']
assert S['event_constants']['0x1406CA60'] == '0x1A'
assert E['absolute_pointer_scan']['matches'] == []
assert E['server_context']['exports'] == ['GetServerAPI at RVA 0x5CBF0']
assert E['result'] == '1406c9e0_complete_ten_direct_event_callsites'
print({'status': 'passed', 'result': E['result'], 'images': len(E['scan_scope'])})
