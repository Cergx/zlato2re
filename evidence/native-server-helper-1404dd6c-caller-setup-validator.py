import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-helper-1404dd6c-type4-20260916.txt'; RESULT=ROOT/'evidence/native-server-helper-1404dd6c-caller-setup-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
t=SRC.read_text(encoding='utf-8')
expected={'1404e076':'8b 0d f8 8d 08 14','1404e07c':'83 c1 24','1404e07f':'e8 14 2f fe ff','1404e084':'85 c0','1404e08c':'8b 15 f8 8d 08 14','1404e092':'8d 42 24','1404e095':'89 44 24 0c','1404e099':'8b 42 2c'}
for a,b in expected.items():
 m=re.search(rf'^{a}: ([0-9a-f ]+)\s',t,re.M); assert m and m.group(1).startswith(b),(a,m and m.group(1))
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['derived_from']==[
 {'path':'evidence/native-server-helper-1404dd6c-type4-20260916.txt','sha256':sha(SRC)},
 {'path':'evidence/native-server-helper-1404dd6c-caller-setup-validator.py','sha256':sha(Path(__file__))},
]
assert r['contract']['fields']['scan_bound']=='same value as bitmap_size: [global+0x2C] == object+0x8'
assert r['classification']['CONTRADICTED']==['The former hypothesis that [global+0x2C] was an independent scan bound.']
print(json.dumps({'status':'passed','object':'[global]+0x24','scan_bound':'[global+0x2C]','gate':'count != 0'}))
