"""Pivot from zero search return to actual frontier-empty leaf and explored cells."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration944-path-result/probe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='sites' for t in n.targets));assignment.value=ast.parse('(0x14017aa4,0x14010d38,0x14002a16,0x14011cfc,0x140204cc,0x1401857e)',mode='eval').body
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='extra' for t in n.targets):
  n.value.value+='''
r['search_counter']=word(0x14089fd0)
r['planner_fields']=fields(manager,[0x10,0x14,0x18,0x1c,0x20,0x24,0x2c,0x30,0x40,0x44,0x48,0x4c,0x50,0x54])
r['occupancy_pointer']=word(0x14088dac)
r['service_vtable_raw']=safe_raw(word(word(0x14088e30)),0x68)
if addr==0x14002a16:r['frontier_fields']=fields(regs['ecx'],[0x14,0x20])
if addr in (0x14010d38,0x14002a16,0x14011cfc) and getattr(self,'actor_source',None) is not None and (addr!=0x14002a16 or word(esp+4)==0x14011a81):
 if word(manager+0x48)==self.actor_source+0x5b0 or (addr==0x14010d38 and word(esp+4)==self.actor_source+0x5b0):
  count=word(manager+0x50)*word(manager+0x54)
  assert 0<count<1000000
  r['arrays']={}
  for label,p in [('occupancy',word(0x14088dac)),('visited',word(manager+0x14))]:
   data=low.read(ph,p,4*count);dest=assert_writable_target(self.run/(hex(addr)+'-'+label+'.bin'))
   assert not dest.exists();dest.write_bytes(data)
   r['arrays'][label]={'path':str(dest.relative_to(ROOT)).replace('\\\\','/'),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
'''
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('addr==0x14017aa4 or '):
  n.value="addr==0x14017aa4 or (getattr(self,'actor_source',None) is not None and ((addr==0x14010d38 and word(esp+4)==self.actor_source+0x5b0) or (addr in (0x140204cc,) and regs['esi']==self.actor_source) or (addr==0x1401857e and regs['ebp']==self.actor_source) or (addr in (0x14002a16,0x14011cfc) and word(manager+0x48)==self.actor_source+0x5b0)))"
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
