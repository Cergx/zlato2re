import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).parents[1]; SRC=ROOT/'evidence/native-server-full-disassembly-20260916.txt'; ART=ROOT/'evidence/native-server-bitmap-plus20-provenance-blocker-20260916.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines=SRC.read_text(encoding='utf-8').splitlines(); rows=[line for line in lines if re.match(r'^[0-9a-f]+:\s+[0-9a-f ]+\s+',line)]
candidates=[line for line in rows if re.search(r'0x44\(%[a-z]+\)|0x44\(%[a-z]+,%',line.lower())]
assert len(lines)==148661 and len(rows)==148649 and len(candidates)==594
assert any(line.lower().startswith('1404e3f6:') and '0x20(%ecx)' in line.lower() for line in lines)
assert any(line.lower().startswith('1404ec72:') and '0x20(%ecx)' in line.lower() for line in lines)
def addr(line): return int(line.split(':',1)[0],16)
resize=[line for line in rows if 0x1404f1e4 <= addr(line) < 0x1404f2f8]
assert not any('0x44' in line.lower() for line in resize)
d=json.loads(ART.read_text(encoding='utf-8')); assert d['source_lines_total']==len(lines) and d['source_rows_total']==len(rows); assert d['candidate_raw_offset_0x44_hits']==len(candidates)
assert d['result']['proven_owner_plus_0x20_reads']==['0x1404E3F6','0x1404EC72'] and d['result']['proven_receiver_plus_0x20_reads']==[] and d['result']['resize_plus_0x44_writes']==0
assert d['derived_from'][0]['sha256']==sha(SRC) and d['derived_from'][1]['sha256']==sha(Path(__file__))
print(json.dumps({'status':'passed','source_lines':len(lines),'source_rows':len(rows),'raw_offset_0x44_candidates':len(candidates),'proven_owner_plus_0x20_reads':2,'proven_receiver_plus_0x20_reads':0,'resize_plus_0x44_writes':0}))
