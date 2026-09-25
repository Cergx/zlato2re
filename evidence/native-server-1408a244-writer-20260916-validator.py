import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-1408a244-writer-20260916.json').read_text())
for key, digest_key in (
    ('writer_disassembly', 'writer_disassembly_sha256'),
    ('imports', 'imports_sha256'),
    ('reference_census', 'reference_census_sha256'),
):
    assert hashlib.sha256((ROOT / Path(E[key]).name).read_bytes()).hexdigest() == E[digest_key]
assert E['slot'] == '0x1408A244'
assert E['writer'] == '0x1407023A'
assert E['classified_writers'] == ['0x1407023A']
assert E['classified_reads'] == 21
assert E['reference_count'] == 22
print({'status': 'passed', 'result': E['result'], 'slot': E['slot']})
