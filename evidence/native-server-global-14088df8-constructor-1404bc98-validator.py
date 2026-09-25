import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; RESULT=ROOT/'evidence/native-server-global-14088df8-constructor-1404bc98-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
t=SRC.read_text(encoding='utf-8')
expected={'1404bc98':'55','1404bcc2':'c7 01 30 20 09 14','1404bce1':'8d 4a 14','1404bce4':'33 c0','1404bcfc':'c7 42 24 38 20 09 14','1404bd12':'89 42 30','1404bd15':'89 42 2c','1404bd31':'89 42 08','1404bd77':'c3'}
addresses=[int(m.group(1),16) for m in re.finditer(r'^([0-9a-f]+): ',t,re.M)]
assert 0x1404bc98 in addresses and 0x1404bd77 in addresses and 0x1404bd78 in addresses and addresses.index(0x1404bc98) < addresses.index(0x1404bd77) < addresses.index(0x1404bd78), 'constructor range boundary unavailable'
for a,b in expected.items():
 m=re.search(rf'^{a}: ([0-9a-f ]+)\s',t,re.M); assert m and m.group(1).startswith(b),(a,m and m.group(1))
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['derived_from']==[
 {'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)},
 {'path':'evidence/native-server-global-14088df8-constructor-1404bc98-validator.py','sha256':sha(Path(__file__))},
 {'path':'evidence/native-server-inline-bitmap-14092038-census-20260916.json','sha256':sha(ROOT/'evidence/native-server-inline-bitmap-14092038-census-20260916.json')},
 {'path':'evidence/native-server-inline-bitmap-14092038-census-validator.py','sha256':sha(ROOT/'evidence/native-server-inline-bitmap-14092038-census-validator.py')},
]
assert r['fields']['+0x24']=='inline bitmap subobject vtable 0x14092038 (not a pointer)' and r['fields']['+0x2C']=='zero; bitmap subobject +0x08'
print(json.dumps({'status':'passed','constructor':'0x1404BC98..0x1404BD77','fields':['+0x24','+0x2C','+0x08']}))
