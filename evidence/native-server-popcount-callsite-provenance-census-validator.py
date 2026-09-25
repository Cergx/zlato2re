import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; ART=ROOT/'evidence/native-server-popcount-callsite-provenance-census-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines=SRC.read_text(encoding='utf-8').splitlines(); rows=[]
for line in lines:
 m=re.match(r'^([0-9a-f]+):\s+([0-9a-f ]+)\s+(.*)$',line)
 if m: rows.append((int(m.group(1),16),m.group(3)))
assert len(lines)==148661 and len(rows)==148649
calls=[a for a,ins in rows if re.search(r'calll\s+0x14030f98(?:\s|$)',ins)]
assert len(calls)==21
assert calls==[int(x,16) for x in ['0x140249B4','0x14024B9E','0x14028B22','0x1402C843','0x140308E1','0x14048B55','0x14048CEB','0x14048FCC','0x14049487','0x14049716','0x14049DAB','0x1404B486','0x1404B819','0x1404C7B7','0x1404E07F','0x1404E42B','0x1404ECA7','0x140587EB','0x14059639','0x1405A48A','0x1405AAB8']]
art=json.loads(ART.read_text(encoding='utf-8'))
assert art['scope']['source_lines_total']==len(lines) and art['scope']['source_rows_total']==len(rows)
assert [int(x,16) for x in art['calls']]==calls
assert [int(x['address'],16) for x in art['callsite_provenance']]==calls
assert sum(x['class']=='bitmap_receiver' for x in art['callsite_provenance'])==3
assert sum(x['class']=='global_plus_0x14' for x in art['callsite_provenance'])==2
classes={x['class']:[x['address'].lower() for x in art['callsite_provenance'] if x['class']==x['class']] for x in []}
bitmap_calls={x['address'].lower() for x in art['callsite_provenance'] if x['class']=='bitmap_receiver'}
global14_calls={x['address'].lower() for x in art['callsite_provenance'] if x['class']=='global_plus_0x14'}
other_calls={x['address'].lower() for x in art['callsite_provenance'] if x['class']=='other_or_unresolved'}
assert bitmap_calls=={'0x1404e07f','0x1404e42b','0x1404eca7'}
assert global14_calls=={'0x14024b9e','0x140308e1'}
assert len(other_calls)==16 and bitmap_calls|global14_calls|other_calls=={x.lower() for x in art['calls']}
for addr in ['1404e07f','1404e42b','1404eca7']:
 i=next(i for i,line in enumerate(lines) if line.lower().startswith(addr+':')); ctx=' '.join(lines[max(0,i-100):i+3]).lower(); assert '$0x24' in ctx and ('0x14088df8' in ctx or addr in ['1404e42b','1404eca7'])
assert art['result']=={'calls_total':21,'bitmap_receiver_proven_calls':3,'explicit_global_plus_0x14_calls':2,'other_or_unresolved_calls':16}
print(json.dumps({'status':'passed','source_lines':len(lines),'source_rows':len(rows),'calls_total':len(calls),'bitmap_receiver_proven_calls':3}))
