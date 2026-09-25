import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; RESULT=ROOT/'evidence/native-server-global-14088df8-init-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
t=SRC.read_text(encoding='utf-8')
expected={'14030026':'6a 01','14030028':'68 6c 01 00 00','1403004c':'e8 47 bc 01 00','14030054':'a3 f8 8d 08 14','1404bcfc':'c7 42 24 38 20 09 14','1404bd15':'89 42 2c','1404bd31':'89 42 08'}
for a,b in expected.items():
 m=re.search(rf'^{a}: ([0-9a-f ]+)\s',t,re.M); assert m and m.group(1).startswith(b),(a,m and m.group(1))
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['derived_from']==[
 {'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)},
 {'path':'evidence/native-server-global-14088df8-init-validator.py','sha256':sha(Path(__file__))},
 {'path':'evidence/native-server-global-14088df8-constructor-1404bc98-20260916.json','sha256':sha(ROOT/'evidence/native-server-global-14088df8-constructor-1404bc98-20260916.json')},
 {'path':'evidence/native-server-global-14088df8-constructor-1404bc98-validator.py','sha256':sha(ROOT/'evidence/native-server-global-14088df8-constructor-1404bc98-validator.py')},
 {'path':'evidence/native-server-inline-bitmap-14092038-census-20260916.json','sha256':sha(ROOT/'evidence/native-server-inline-bitmap-14092038-census-20260916.json')},
 {'path':'evidence/native-server-inline-bitmap-14092038-census-validator.py','sha256':sha(ROOT/'evidence/native-server-inline-bitmap-14092038-census-validator.py')},
]
assert r['classification']['OPEN']==['Indirect/runtime initialization of inline subobject vtable 0x14092038.','Semantic meaning of owner+0x2C beyond its observed zero initialization and later use as bitmap size.']
print(json.dumps({'status':'passed','global':'0x14088DF8','allocation_size':'0x16C','constructor':'0x1404BC98'}))
