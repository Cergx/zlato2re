import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
E = json.loads((ROOT / 'native-server-14089048-call-contract-20260916.json').read_text())
for key, digest_key in (
    ('disassembly', 'disassembly_sha256'),
    ('initializer_helper_disassembly', 'initializer_helper_disassembly_sha256'),
):
    assert hashlib.sha256((ROOT.parent / E[key]).read_bytes()).hexdigest() == E[digest_key]
call = E['callsite']
assert call['target_load'] == '0x14071C09: movl 0x14089048, %eax'
assert call['callback_call'] == '0x14071C13: call *%eax'
assert call['stack_arguments_at_indirect_call'] == 0
assert call['ecx_at_indirect_call'] == '0x000000FC, assuming no asynchronous register mutation between pop and call'
assert E['result'] == '14089048_no_stack_args_ecx_fc_call_contract'
print({'status': 'passed', 'result': E['result'], 'stack_args': 0, 'ecx': '0xFC'})
