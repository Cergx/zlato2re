"""Validated pivot from dispatch/enqueue to the real dedicated queue consumer."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration943-downstream/probe.py';adapter=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(adapter):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('(0x14017aa4,'):
  n.value='(0x14017aa4,0x14017f72,0x1401f4a3,0x1401f517,0x1401f6bc,0x1401f737,0x1401f78c,0x1401f7e5,0x1401f65b,0x1404410c,0x140441d8)'
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('\nif addr==0x14017aa4:'):
  n.value+='''
r['world_mode']=word(world+0x605c) if world else None
for label,a in r['actors'].items():
 p=int(a['pointer'],16)
 a['queue_raw']=safe_raw(p+0x2788,0x21c)
 a['interaction_raw']=safe_raw(p+0x2660,0x128)
 a['state_fields']=fields(p,[0x5f0,0x5f4,0x634,0x638,0x63c,0x640,0x644,0x2664,0x2670,0x2674,0x2678])
q=word(regs['ebp']-0x24) if addr in (0x1401f4a3,0x1401f517,0x1401f6bc,0x1401f737,0x1401f78c,0x1401f7e5,0x1401f65b) else None
r['current_queue_pointer']=hex(q) if q else None
r['current_queue_raw']=safe_raw(q,0x21c) if q else None
'''
# Add runtime filtering to underlying base before it is compiled by the adapter.
filtering=ast.parse('''
for block in ast.walk(tree):
 if isinstance(block,ast.If) and ast.unparse(block.test)=='ex in low.SINGLE_BREAKS':
  body=block.orelse
  start=next(i for i,n in enumerate(body) if isinstance(n,ast.Expr) and ast.unparse(n.value).startswith('log.write('))
  end=next(i for i,n in enumerate(body) if isinstance(n,ast.If) and '15000' in ast.unparse(n.test))
  body[start:end+1]=[ast.If(test=ast.parse("addr not in (0x1401f4a3,0x1401f517) or (getattr(self,'actor_source',None) is not None and q in (self.actor_source+0x2788,self.actor_target+0x2788))",mode='eval').body,body=body[start:end+1],orelse=[])]
''').body
idx=next(i for i,n in enumerate(adapter.body) if isinstance(n,ast.Expr) and ast.unparse(n.value).startswith('exec('))
adapter.body[idx:idx]=filtering
exec(compile(ast.fix_missing_locations(adapter),str(source),'exec'),globals())
