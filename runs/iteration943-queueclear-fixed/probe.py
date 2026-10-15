"""Direct AST assembly avoids nested adapter predicate substitution."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration942-live-boundary/probe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
sites=(0x14017aa4,0x14017f72,0x1401f8ec,0x1401f902,0x14021bc8,0x1401f517,0x1401f4a3,0x1401f6bc,0x1404410c)
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SITES' for t in n.targets));assignment.value=ast.parse(repr(sites),mode='eval').body
adapter=ast.parse((ROOT/'runs/iteration943-downstream/probe.py').read_text(encoding='utf-8'))
extra_source=next(n.value for n in ast.walk(adapter) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('\nif addr==0x14017aa4:'))
consumer=ast.parse((ROOT/'runs/iteration943-consumer/probe.py').read_text(encoding='utf-8'))
extra_source+=next(n.value for n in ast.walk(consumer) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith("\nr['world_mode']="))
extra_source+='''
if addr in (0x1401f8ec,0x1401f902):
 r['reset_queue_raw']=safe_raw(regs['ecx'],0x21c)
'''
found=0
for block in ast.walk(tree):
 if isinstance(block,ast.If) and ast.unparse(block.test)=='ex in low.SINGLE_BREAKS':
  body=block.orelse;i=next(i for i,x in enumerate(body) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='gates' for t in x.targets));body[i:i]=ast.parse(extra_source).body
  start=next(i for i,n in enumerate(body) if isinstance(n,ast.Expr) and ast.unparse(n.value).startswith('log.write('));end=next(i for i,n in enumerate(body) if isinstance(n,ast.If) and '15000' in ast.unparse(n.test))
  condition="addr != 0x1401f4a3 or (getattr(self,'actor_source',None) is not None and q in (self.actor_source+0x2788,self.actor_target+0x2788))"
  body[start:end+1]=[ast.If(test=ast.parse(condition,mode='eval').body,body=body[start:end+1],orelse=[])];found+=1
assert found==1
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
assert SITES==sites
