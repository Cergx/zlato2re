import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; ART=ROOT/'evidence/native-server-popcount-bitmap-callsite-dataflow-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines=SRC.read_text(encoding='utf-8').splitlines(); assert len(lines)==148661
rows=[line for line in lines if re.match(r'^[0-9a-f]+:\s+[0-9a-f ]+\s+',line)]; assert len(rows)==148649
art=json.loads(ART.read_text(encoding='utf-8')); assert art['derived_from'][0]=={'path':'evidence/native-server-full-disassembly-20260916.txt','sha256':sha(SRC)}
assert art['derived_from'][1]['path']=='evidence/native-server-popcount-bitmap-callsite-dataflow-validator.py'
assert art['source_lines_total']==len(lines) and art['source_rows_total']==len(rows)
checks=[('1404e07f','1404e076','1404e07c'),('1404e42b','1404e3dd','1404e428'),('1404eca7','1404ec59','1404eca4')]
for call,load,add in checks:
 assert any(line.lower().startswith(load+':') and '0x14088df8' in line.lower() and '%ecx' in line.lower() for line in lines)
 assert any(line.lower().startswith(add+':') and 'addl\t$0x24, %ecx' in line.lower() for line in lines)
 assert any(line.lower().startswith(call+':') and 'calll\t0x14030f98' in line.lower() for line in lines)
 assert lines[next(i for i,line in enumerate(lines) if line.lower().startswith(add+':'))+1].lower().startswith(call+':')
assert [x['address'].lower() for x in art['calls']]==['0x'+x[0] for x in checks]
assert any('previous count of one' in x.lower() for x in art['classification']['CONTRADICTED'])
print(json.dumps({'status':'passed','source_lines':len(lines),'source_rows':len(rows),'bitmap_consumers':3}))
