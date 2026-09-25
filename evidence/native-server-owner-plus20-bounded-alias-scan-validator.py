import hashlib,json,re
from pathlib import Path
root=Path(__file__).parents[1]; src=root/'evidence/native-server-full-disassembly-20260916.txt'; art=root/'evidence/native-server-owner-plus20-bounded-alias-scan-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines=src.read_text(encoding='utf-8').splitlines(); rows=[x for x in lines if re.match(r'^[0-9a-f]+:\s+[0-9a-f ]+\s+',x)]
def addr(x): return int(x.split(':',1)[0],16)
h=[]
for i,x in enumerate(rows):
 m=re.search(r'movl\s+0x14088df8,\s*%([a-z]+)',x.lower())
 if not m: continue
 reg=m.group(1); killed=False
 for y in rows[i+1:i+41]:
  if re.search(r'\b(?:movl|leal)\s+[^,]+,\s*%'+reg+r'\b',y.lower()): killed=True
  if re.search(r'0x20\(%'+reg+r'\)|0x20\(%'+reg+r',',y.lower()): h.append((addr(y),not killed))
d=json.loads(art.read_text()); assert len(lines)==148661 and len(rows)==148649 and len(h)==29 and sum(ok for _,ok in h)==25
assert d['result']=={'owner_loads_with_near_plus20':28,'near_plus20_accesses':29,'linear_alias_preserved_candidates':25,'candidate_writes':0,'proven_owner_plus20_writers':0,'status':'negative_writer_result_provenance_blocker'}
assert d['derived_from'][0]['sha256']==sha(src) and d['derived_from'][1]['sha256']==sha(Path(__file__))
print(json.dumps({'status':'passed','near_plus20_accesses':len(h),'linear_alias_preserved_candidates':sum(ok for _,ok in h),'candidate_writes':0}))
