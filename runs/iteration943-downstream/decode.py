from pathlib import Path
import sys,hashlib,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
p=resolve_host_path('authoritative_zlato2')/'Server.dll';pe=load(p)
assert hashlib.sha256(pe.data).hexdigest()=='418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837'
spans=[(0x14017aa4,0x14017ad9),(0x14017eac,0x14017f7b),(0x1401d50c,0x1401d598),(0x1401f41c,0x1401f814),(0x1405d1bc,0x1405d1c3),(0x1401ba38,0x1401babc),(0x1401856e,0x140185c0),(0x1401f8ec,0x1401f903),(0x14020444,0x140204f6)]
lines=[];md=Cs(CS_ARCH_X86,CS_MODE_32)
for start,end in spans:
 offset=pe.va2off(start);code=pe.data[offset:offset+end-start];ins=list(md.disasm(code,start))
 assert ins and ins[-1].address+ins[-1].size==end
 lines.append(f'RANGE {start:#x}..{end:#x} SHA256 {hashlib.sha256(code).hexdigest()}')
 lines.extend(f'{i.address:#010x} {i.bytes.hex():24s} {i.mnemonic:8s} {i.op_str}' for i in ins)
assert_writable_target(ROOT/'runs/iteration943-downstream/mapped-consumer-disassembly.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'ranges':len(spans),'instructions':len(lines)-len(spans),'output':'runs/iteration943-downstream/mapped-consumer-disassembly.txt'}))
