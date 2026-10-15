from pathlib import Path
import sys,json,struct,hashlib,collections
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from automation.goldenctl import process_rows
assert ROOT==resolve_host_path('project_root').resolve()
def load_json(p):return json.loads(p.read_text(encoding='utf-8'))
def rows(name):return [json.loads(s) for s in (ROOT/'runs'/name/'hits.jsonl').read_text().splitlines()]
def fields(r):return r['actors']['source']['fields']
def clean(name,allow_recovery=False):
 d=ROOT/'runs'/name;m=load_json(d/'manifest.json');o=load_json(d/'observation.json');p=load_json(d/'probe.json') if (d/'probe.json').exists() else None
 assert m['hkcu_restored'] and not o.get('remaining_processes') if not allow_recovery else m['hkcu_restored']
 if allow_recovery:
  recovery=load_json(d/'cleanup-recovery.json');assert recovery['reset'] and recovery['baseline_hashes_match'] and recovery['subsequent_process_inventory']==[]
  assert m['status']=='CLEANUP_FAILED' and p.get('error')=='AssertionError()'
 else:assert m['status']=='CLEANED' and not m['cleanup_errors'] and not m['remaining_experiment_processes'] and m['disposable_reset_after']['baseline_hashes_match'] and o['status']=='IDENTITY_GATED_TARGET_CLICK_CAPTURED'
 if p:assert p['detach'] and len(p['arm'])==len(p['restore'])==len(p['sites']) and all(r['matches'] and r['original']==r['readback'] for r in p['restore'])
 return {'name':name,'original_status':m['status'],'recovered':allow_recovery,'instrumented_sites':len(p['sites']) if p else 0}
a=rows('iteration944-path-result');b=rows('iteration944-frontier')
assert collections.Counter(r['site'] for r in a)=={'0x14017aa4':1,'0x140204a4':1,'0x14010d38':1,'0x140204cc':1,'0x1402080c':1,'0x1401857e':1}
req=next(r for r in a if r['site']=='0x14010d38');words=struct.unpack('<12I',bytes.fromhex(req['search_request_raw']))
assert list(words[:5])==[282,90,276,114,0] and words[6:9]==(9,22,5)
assert next(fields(r)['0x5dc'] for r in a if r['site']=='0x140204a4')==0 and fields(req)['0x5dc']==1
ret=next(r for r in a if r['site']=='0x140204cc');assert ret['registers']['eax']==0 and fields(ret)['0x5dc']==1
assert next(r for r in a if r['site']=='0x1401857e')['registers']['eax']==1
empty=next(r for r in b if r['site']=='0x14002a16');false=next(r for r in b if r['site']=='0x14011cfc')
assert empty['frontier_fields']['0x20']==0 and struct.unpack('<7I',bytes.fromhex(empty['stack_raw']))[1]==0x14011a81
assert false['search_counter']==empty['search_counter'] and next(r for r in b if r['site']=='0x140204cc')['registers']['eax']==0
for r in b:
 for file in r.get('arrays',{}).values():
  data=(ROOT/file['path']).read_bytes();assert len(data)==file['bytes'] and hashlib.sha256(data).hexdigest()==file['sha256']
width=false['path_manager']['fields']['0x50'];height=false['path_manager']['fields']['0x54'];visited=struct.unpack('<'+'I'*(width*height),(ROOT/false['arrays']['visited']['path']).read_bytes())
request=struct.unpack('<12I',bytes.fromhex(next(r for r in b if r['site']=='0x14010d38')['search_request_raw']))
sx,sy,tx,ty=request[:4];counts=collections.Counter(visited)
assert set(counts)=={0,2} and visited[sy*width+sx]==2 and visited[ty*width+tx]==0 and counts[2]==false['search_counter']+1
terrain_run=ROOT/'runs/iteration944-terrain';before=load_json(terrain_run/'target-preclick-world.json');after=load_json(terrain_run/'target-postclick-12s-world.json')
assert before['host_method_complete_byte_match'] and after['host_method_complete_byte_match'] and before['width']==after['width']==width and before['height']==after['height']==height
for capture in (before,after):
 for file in capture['files'].values():
  data=(ROOT/file['path']).read_bytes();assert len(data)==file['bytes'] and hashlib.sha256(data).hexdigest()==file['sha256']
assert before['files']['terrain-columns']['sha256']==after['files']['terrain-columns']['sha256']
raw=(ROOT/before['files']['terrain-columns']['path']).read_bytes();paired_rows=before['paired_rows'];stride=before['terrain_record_stride']
def blocked(x,y):
 flags=struct.unpack_from('<I',raw,((x//2)*paired_rows+y//2)*stride)[0]
 return bool(flags & (256 << ((x&1)+2*(y&1))))
source=before['actors']['22']['fields'];target=before['actors']['5']['fields'];start=(source['0x604'],source['0x608']);goal=(target['0x604'],target['0x608'])
assert goal==(276,114) and not blocked(*start) and not blocked(*goal)
# Permissive superset: native only moves to eight adjacent candidates, and rejects terrain bit100.
# Ignore all occupancy and all diagonal-corner/footprint restrictions. Failure here proves terrain disconnection.
seen={start};frontier=collections.deque([start])
while frontier:
 x,y=frontier.popleft()
 for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
  cell=(x+dx,y+dy)
  if not (0<cell[0]<width and 0<cell[1]<height) or cell in seen or blocked(*cell):continue
  seen.add(cell);frontier.append(cell)
assert len(seen)>1 and goal not in seen
alt=before['actors']['1'];alt_cell=(alt['fields']['0x604'],alt['fields']['0x608'])
closed_cells={(i%width,i//width) for i,v in enumerate(visited) if v==2}
# Native failure expanded set need not equal relaxed graph; verify every native visited cell is terrain-permitted.
assert all(not blocked(*p) for p in closed_cells)
result={'status':'PASS','contract':'Native path search leaves5DC1 because frontier empties; independent passive terrain graph proves source and target disconnected even without occupancy','native_request':list(words),'frontier_counter':false['search_counter'],'native_closed_count':counts[2],'native_goal_visited':False,'native_source_visited':True,'width':width,'height':height,'passive_source_cell':list(start),'target_cell':list(goal),'source_terrain_blocked':False,'target_terrain_blocked':False,'terrain_relaxed_component_size':len(seen),'target_in_relaxed_component':False,'native_closed_subset_of_relaxed':closed_cells.issubset(seen),'alternate_actor':{'id':1,'name':alt['name'],'cell':list(alt_cell),'in_relaxed_terrain_component':alt_cell in seen,'limit':'Terrain-only candidate, not native path or dialogue admission proof'},'runs':[clean('iteration944-path-result'),clean('iteration944-frontier',True),clean('iteration944-terrain')],'limitations':['No physical door or asset identity from terrain connectivity; no global unreachable claim after world changes.','A relaxed graph proves impossibility here but is not a port of native route ordering/cost/footprint/diagonal behavior.','Failed frontier probe original error and cleanup are retained; subsequent independent inventory/reset recovery verified.']}
assert not [r for r in process_rows() if r['name'].casefold() in ['goldenland.exe','dxwnd.exe']]
assert_writable_target(ROOT/'runs/iteration944-path-result/verified-contract.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
