import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; RESULT=ROOT/'evidence/native-server-receiver-bitmap-access-census-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines=SRC.read_text(encoding='utf-8').splitlines(); rows=[]
for line in lines:
 m=re.match(r'^([0-9a-f]+):\s+([0-9a-f ]+)\s+(.*)$',line)
 if m: rows.append((int(m.group(1),16),m.group(2),m.group(3)))
assert len(lines)==148661 and len(rows)==148649
ranges=[(0x1404E07F,0x1404E242),(0x1404F1E4,0x1404F2F4)]
raw=[a for a,_,ins in rows if any(lo<=a<=hi for lo,hi in ranges) and re.search(r'0xc\(%[a-z]+\)',ins)]
assert raw==[0x1404E095,0x1404E0A8,0x1404E0C0,0x1404E16D,0x1404E17E,0x1404E182,0x1404E1C2,0x1404E1C6,0x1404F20D,0x1404F220,0x1404F2A0,0x1404F2D2,0x1404F2E9]
receiver=[0x1404E0C0,0x1404E182,0x1404E1C6,0x1404E1E2,0x1404F20D,0x1404F220,0x1404F2A0,0x1404F2D2,0x1404F2E9]
for a in receiver: assert any(r[0]==a for r in rows)
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['scope']['source_lines_total']==len(lines) and r['scope']['source_rows_total']==len(rows)
assert [int(x['address'],16) for x in r['accesses']]==receiver
assert r['result']['stack_alias_accesses_excluded']==len(raw)-(len(receiver)-1)
assert r['derived_from'][0]=={'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)}
print(json.dumps({'status':'passed','source_lines':len(lines),'source_rows':len(rows),'raw_0xc_forms':len(raw),'receiver_accesses':len(receiver),'bit_writers':1}))
