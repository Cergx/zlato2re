import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
E = json.loads((ROOT / 'native-server-1407f140-crt-table-20260916.json').read_text())
for key, digest_key in (('table_dump', 'table_dump_sha256'), ('strings_dump', 'strings_dump_sha256')):
    assert hashlib.sha256((ROOT.parent / E[key]).read_bytes()).hexdigest() == E[digest_key]
entries = E['table']['entries']
assert entries['0x000000FC'].startswith('0x140773B8')
assert 'handler branch exits before formatting' in entries['0x000000FC']
assert 'runtime error' in entries['0x000000FF']
assert 'R6025' in entries['0x00000013']
assert E['result'] == '1407f140_msvc_crt_error_table_confirmed'
print({'status': 'passed', 'result': E['result'], 'entries': len(entries)})
