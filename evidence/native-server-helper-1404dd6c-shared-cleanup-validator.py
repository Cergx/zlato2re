import hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).parents[1]
SRC=ROOT/'evidence/native-server-helper-1404dd6c-type4-20260916.txt'
RESULT=ROOT/'evidence/native-server-helper-1404dd6c-shared-cleanup-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
text=SRC.read_text(encoding='utf-8')
rows=[]
for line in text.splitlines():
 m=re.match(r'^([0-9a-f]+):\s+([0-9a-f ]+)\s+(.*)$',line)
 if m: rows.append((int(m.group(1),16),m.group(3)))
target=[(a,b) for a,b in rows if re.search(r'\b0x1404e076\b',b)]
incoming=[]
for address, body in target:
 kind='jbe' if body.startswith('jbe') else 'jmp'
 incoming.append({'from':f'0x{address:08X}','to':'0x1404E076','kind':kind})
assert [a for a,_ in target]==[0x1404DE30,0x1404DED7,0x1404DF5B,0x1404E006,0x1404E066]
positions=[a for a,_ in rows]
assert positions[positions.index(0x1404E073)+1]==0x1404E076
incoming.append({'from':'0x1404E073','to':'0x1404E076','kind':'fallthrough'})
expected={
 '1404de30':'0f 86 40 02 00 00','1404ded7':'e9 9a 01 00 00','1404df5b':'0f 86 15 01 00 00',
 '1404e006':'eb 6e','1404e066':'eb 0e','1404e073':'20 04 32',
 '1404e076':'8b 0d f8 8d 08 14','1404e07f':'e8 14 2f fe ff','1404e084':'85 c0',
 '1404e086':'0f 84 76 01 00 00','1404e202':'8b 1d f8 8d 08 14','1404e238':'8b 8c 24 5c 20 00 00',
 '1404e245':'72 46','1404e29f':'8b 44 24 04','1404e2ca':'b8 01 00 00 00','1404e2d9':'c2 04 00'
}
for address, bytes_ in expected.items():
 m=re.search(rf'^{address}: ([0-9a-f ]+)\s',text,re.M)
 assert m and m.group(1).startswith(bytes_), (address,m and m.group(1))
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['derived_from']==[
 {'path':'evidence/native-server-helper-1404dd6c-type4-20260916.txt','sha256':sha(SRC)},
 {'path':'evidence/native-server-helper-1404dd6c-shared-cleanup-validator.py','sha256':sha(Path(__file__))},
]
assert r['incoming_edges']==incoming
assert 'both outcomes continue through 0x1404E29F' in r['control_flow']['shared_join']
assert r['control_flow']['final_success'].startswith('After the E238 join')
assert 'intermediate gate result' in r['control_flow']['final_success']
print(json.dumps({'status':'passed','incoming_edges':len(r['incoming_edges']),'gate':'0x1404E084','join':'0x1404E238','final_success':'0x1404E2CA->0x1404E2D9'}))
