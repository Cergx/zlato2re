from pathlib import Path
import sys,hashlib,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
md=Cs(CS_ARCH_X86,CS_MODE_32);lines=[];count=0
for name,spans,expected in [('Server.dll',[(0x140029dc,0x14002a1c),(0x14010d38,0x14011d08),(0x14020444,0x140204f6),(0x1401856e,0x140185c0)],'418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837'),('GoldenLand.exe',[(0x426234,0x42628f)],'7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff')]:
 pe=load(resolve_host_path('authoritative_zlato2')/name);assert hashlib.sha256(pe.data).hexdigest()==expected
 for start,end in spans:
  o=pe.va2off(start);raw=pe.data[o:o+end-start];ins=list(md.disasm(raw,start));assert ins[-1].address+ins[-1].size==end
  lines.append(f'{name} {start:#x}..{end:#x} SHA256 {hashlib.sha256(raw).hexdigest()}');lines.extend(f'{i.address:#010x} {i.bytes.hex():24s} {i.mnemonic:8s} {i.op_str}' for i in ins);count+=len(ins)
assert_writable_target(ROOT/'runs/iteration944-path-result/mapped-search.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'ranges':5,'instructions':count,'output':'runs/iteration944-path-result/mapped-search.txt'}))
