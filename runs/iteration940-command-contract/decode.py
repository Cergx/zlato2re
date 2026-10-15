from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
image=load(resolve_host_path('runtime_base')/'game/Server.dll');digest=hashlib.sha256(image.data).hexdigest();assert digest=='418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837'
decoder=Cs(CS_ARCH_X86,CS_MODE_32);result={'module_sha256':digest,'ranges':{}}
for name,start,end in [('item_test',0x14040144,0x140401dc),('item_transfer',0x140401dc,0x140403dc),('parameter_get',0x140404f0,0x14040944),('experience_add',0x14040d04,0x14040d40),('reference_count',0x1404c574,0x1404c690),('argument_signature',0x14038c6c,0x14038ccc),('transfer_primitive',0x14048790,0x140489ec),('intelligence_helper',0x1400d4c0,0x1400d540)]:
 raw=image.data[image.va2off(start):image.va2off(end)];ins=list(decoder.disasm(raw,start));assert sum(i.size for i in ins)==len(raw),name
 result['ranges'][name]={'start':hex(start),'end_exclusive':hex(end),'raw':raw.hex(),'instructions':[f'{i.address:08X} {i.mnemonic} {i.op_str}' for i in ins]}
out=assert_writable_target(ROOT/'runs/iteration940-command-contract/mapped-commands.json');out.write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
