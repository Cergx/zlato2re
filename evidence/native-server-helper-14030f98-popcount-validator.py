import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]
SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'
RESULT=ROOT/'evidence/native-server-helper-14030f98-popcount-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
text=SRC.read_text(encoding='utf-8'); rows=[]
for line in text.splitlines():
 m=re.match(r'^([0-9a-f]+):\s+([0-9a-f ]+)\s+(.*)$',line)
 if m: rows.append((int(m.group(1),16),m.group(2),m.group(3)))
body=[r for r in rows if 0x14030F98<=r[0]<=0x14031028]
assert body[0][0]==0x14030F98 and body[-1][0]==0x14031028
assert all(body[i+1][0]==body[i][0]+len(body[i][1].split()) for i in range(len(body)-1))
for a,b in [(0x14030FA3,'83 c1 07'),(0x14030FA9,'b8 00 00 00 00'),(0x14030FBA,'0f b6 34 02'),(0x14030FC1,'81 fe ff 00 00 00'),(0x14030FC9,'8b fe'),(0x14031013,'3b c1'),(0x14031015,'72 a3'),(0x1403101E,'8b c3'),(0x14031020,'83 c4 08'),(0x14031024,'c3'),(0x14031025,'83 c3 08')]:
 row=next((r for r in body if r[0]==a),None); assert row and row[1].startswith(b),(hex(a),row)
assert next(r for r in body if r[0]==0x1403101E)[2].startswith('movl')
assert next(r for r in body if r[0]==0x14031020)[2].startswith('addl')
assert next(r for r in body if r[0]==0x14031024)[2].startswith('retl')
callers=[]
for a,_,ins in rows:
 if re.search(r'calll\s+0x14030f98\b',ins): callers.append(f'0x{a:08X}')
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['callers']==callers and len(callers)==21
assert r['derived_from']==[
 {'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)},
 {'path':'evidence/native-server-helper-14030f98-popcount-validator.py','sha256':sha(Path(__file__))},
]
assert r['contract']['input']=='ECX points to object; object+0x08 is a bit-count/bitmap bound, object+0x0C points to byte array'
assert r['contract']['algorithm']=='ceil((object+0x08+7)>>3) bytes; sum set bits in each byte'
assert any('0x1404E084' in x and 'nonzero' in x for x in r['classification']['PROVEN'])
assert any('Unused high bits in a partial final byte are not masked' in x for x in r['classification']['OPEN'])
print(json.dumps({'status':'passed','body_rows':len(body),'callers':len(callers),'return':'population count'}))
