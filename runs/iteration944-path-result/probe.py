"""Real path-search input/result and5DC producer; no state forcing."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration942-live-boundary/probe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
sites=(0x14017aa4,0x140204a4,0x140204cc,0x140204ec,0x14010d38,0x1402080c,0x1401857e)
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SITES' for t in n.targets));assignment.value=ast.parse(repr(sites),mode='eval').body
extra='''
if addr==0x14017aa4:
 self.actor_source=regs['ecx'];self.actor_target=word(esp+4)
def safe_raw(p,n):
 try:return low.read(ph,p,n).hex() if p and p>=0x10000 else None
 except OSError:return None
r['actors']={}
for label,p in [('source',getattr(self,'actor_source',None)),('target',getattr(self,'actor_target',None))]:
 if p:
  offsets=[4,0x14,0x168,0x174,0x178,0x550,0x554,0x5a4,0x5a8,0x5b0,0x5b4,0x5b8,0x5bc,0x5c0,0x5c4,0x5c8,0x5cc,0x5d0,0x5d4,0x5d8,0x5dc,0x5e0,0x604,0x608,0x60c,0x610,0x634,0x638,0x63c,0x640,0x644,0x2664,0x2670,0x2674,0x2678]
  r['actors'][label]={'pointer':hex(p),'fields':fields(p,offsets),'path_request_raw':safe_raw(p+0x5b0,0x30),'queue_raw':safe_raw(p+0x2788,0x21c)}
  footprint=word(p+0x174);count=word(p+0x178)
  r['actors'][label]['footprint_raw']=safe_raw(footprint,8*count) if count is not None and 0<count<=256 else None
manager=word(0x14088da8);r['path_manager']={'pointer':hex(manager) if manager else None,'fields':fields(manager,[0x50,0x54]),'prefix_raw':safe_raw(manager,0x80)}
r['world_mode']=word(world+0x605c) if world else None
r['search_request_pointer']=hex(word(esp+4)) if addr==0x14010d38 else None
r['search_request_raw']=safe_raw(word(esp+4),0x30) if addr==0x14010d38 else None
'''
found=0
for block in ast.walk(tree):
 if isinstance(block,ast.If) and ast.unparse(block.test)=='ex in low.SINGLE_BREAKS':
  body=block.orelse;i=next(i for i,x in enumerate(body) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='gates' for t in x.targets));body[i:i]=ast.parse(extra).body
  start=next(i for i,n in enumerate(body) if isinstance(n,ast.Expr) and ast.unparse(n.value).startswith('log.write('));end=next(i for i,n in enumerate(body) if isinstance(n,ast.If) and '15000' in ast.unparse(n.test))
  condition="addr==0x14017aa4 or (getattr(self,'actor_source',None) is not None and ((addr==0x14010d38 and word(esp+4)==self.actor_source+0x5b0) or (addr in (0x140204a4,0x140204cc,0x140204ec,0x1402080c) and regs['esi']==self.actor_source) or (addr==0x1401857e and regs['ebp']==self.actor_source)))"
  body[start:end+1]=[ast.If(test=ast.parse(condition,mode='eval').body,body=body[start:end+1],orelse=[])];found+=1
assert found==1
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
assert SITES==sites
