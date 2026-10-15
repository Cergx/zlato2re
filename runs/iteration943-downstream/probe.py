"""Reuse942 exact restore/rearm machinery; add downstream break-time state only."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration942-live-boundary/probe.py'
tree=ast.parse(source.read_text(encoding='utf-8'))
for n in tree.body:
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SITES' for t in n.targets):
  n.value=ast.parse('(0x14017aa4,0x14017ad1,0x14017eac,0x14017f0b,0x14017f1a,0x14017f5f,0x14017f72,0x1401d50c,0x1401f854,0x14034228)',mode='eval').body
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):n.value=n.value.replace('iteration942-probe','iteration943-probe')
extra=ast.parse('''
if addr==0x14017aa4:
 self.actor_source=regs['ecx'];self.actor_target=word(esp+4)
def safe_raw(p,n):
 try:return low.read(ph,p,n).hex() if p and p>=0x10000 else None
 except OSError:return None
actor_offsets=[4,0x10,0x14,0x18,0x1c,0x28,0x168,0x5e0,0x604,0x608,0x638,0x63c,0x14fc,0x1504,0x2670,0x2674,0x2784,0x2990,0x2bbc]
r['actors']={}
for label,p in [('source',getattr(self,'actor_source',None)),('target',getattr(self,'actor_target',None))]:
 if p:
  r['actors'][label]={'pointer':hex(p),'fields':fields(p,actor_offsets),'action_raw':safe_raw(p+0x2788,128),'path_raw':safe_raw(p+0x640,128)}
  provider=word(p+0x5e0)
  r['actors'][label]['provider_plus244_raw']=safe_raw(provider+0x244,4) if provider else None
r['server_globals']={hex(g):word(g) for g in [0x14088dc0,0x14088dc4,0x14088de8,0x14088e00]}
r['dialogue_fields']=fields(word(0x14088de8),[0x2c0,0x2cc,0x2d0,0x2d4,0x5528])
r['world_vtable_raw']=safe_raw(word(world),64)
''').body
found=0
for n in ast.walk(tree):
 if isinstance(n,ast.FunctionDef) and n.name=='work':
  for block in ast.walk(n):
   if isinstance(block,ast.If) and ast.unparse(block.test)=='ex in low.SINGLE_BREAKS':
    i=next(i for i,x in enumerate(block.orelse) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='gates' for t in x.targets))
    block.orelse[i:i]=extra;found+=1
assert found==1
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
