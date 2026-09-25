import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
E = json.loads((ROOT / 'native-server-14089048-error-path-20260916.json').read_text())
for key, digest_key in (
    ('disassembly', 'disassembly_sha256'),
    ('strlen_helper', 'strlen_helper_sha256'),
    ('strings', 'strings_sha256'),
    ('imports', 'imports_sha256'),
):
    assert hashlib.sha256((ROOT.parent / E[key]).read_bytes()).hexdigest() == E[digest_key]
assert 'ordinary formatting branch' in E['facts']['14071c21']
assert 'MessageBoxA' in E['facts']['14073abe']
assert 'length helper' in E['facts']['1406f650']
assert '0xFC handler call and the later 0xFF call' in E['facts']['14089048_context']
assert E['result'] == '14089048_fc_hook_before_ff_crt_dialog'
print({'status': 'passed', 'result': E['result']})
