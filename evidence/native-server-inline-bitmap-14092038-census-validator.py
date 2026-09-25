import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; RESULT=ROOT/'evidence/native-server-inline-bitmap-14092038-census-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
t=SRC.read_text(encoding='utf-8'); refs=re.findall(r'^([0-9a-f]+): .*14092038',t,re.M)
assert refs==['1404bcfc','1404be32','1404bfc0'],refs
r=json.loads(RESULT.read_text(encoding='utf-8'))
assert r['derived_from']==[{'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)},{'path':'evidence/native-server-inline-bitmap-14092038-census-validator.py','sha256':sha(Path(__file__))}]
assert r['negative_result'].startswith('No fourth exact immediate reference')
assert r['field_writer_attribution'].startswith('No post-publication writer')
print(json.dumps({'status':'passed','exact_reference_count':len(refs),'separate_initializer':'not exposed'}))
