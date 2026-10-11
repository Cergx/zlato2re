from __future__ import annotations
import ctypes as C, importlib.util, json, struct, sys, time, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
OUT=assert_writable_target(Path(__file__).parent)
spec=importlib.util.spec_from_file_location('repeated',ROOT/'runs/movement756-ground-only/observe.py')
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
q.OUT=OUT;q.command.OUT=OUT;q.m.OUT=OUT;q.base.OUT=OUT
original=q.capture;world_frames={};nav_identity=None
# Named gap: the exact occupancy/footprint trigger, complete route buffer and
# initialized/index distinction. No process writes, debugger or injected calls.
def capture(handle,label):
 global nav_identity
 row=original(handle,label);m=q.m;actor=int(row['server']['actor'],16)
 blob=m.read(handle,actor,0x650);u=lambda o:struct.unpack_from('<I',blob,o)[0];i=lambda o:struct.unpack_from('<i',blob,o)[0]
 nav=m.u32(handle,0x14088DA8);width=m.u32(handle,nav+0x50);height=m.u32(handle,nav+0x54);grid=m.u32(handle,0x14088DAC)
 if not(80<=width<=2048 and 90<=height<=2048) or not grid:raise RuntimeError('native navigation dimensions/pointer gate failed')
 last=i(0x5D8)
 if not(-1<=last<111):raise RuntimeError('native route last index exceeds fixed buffer')
 footprint_count=u(0x178)
 if footprint_count>9:raise RuntimeError('native footprint exceeds actor occupied-cell array')
 footprint=[list(struct.unpack_from('<2i',m.read(handle,u(0x174),footprint_count*8),n*8)) for n in range(footprint_count)]
 row['server']['route']={'initialized':u(0x550),'remaining_index':i(0x554),'retry':u(0x558),'cell_transition_pending':u(0x560),'next_cell':list(struct.unpack_from('<2i',blob,0x4F4)),'current_cell':list(struct.unpack_from('<2i',blob,0x604)),'destination':list(struct.unpack_from('<2i',blob,0x60C)),'obstacle_at_destination':i(0x5D0),'last_index':last,'cells':[list(struct.unpack_from('<2i',blob,0x17C+n*8)) for n in range(last+1)],'footprint':footprint,'request_hex':blob[0x5B0:0x5E0].hex()}
 raw=b''.join(m.read(handle,grid+4*(width*y+54),4*26) for y in range(64,90));key=hashlib.sha256(raw).hexdigest()
 if key not in world_frames:world_frames[key]={'bounds':[54,64,80,90],'width':width,'height':height,'occupancy_le_i32_hex':raw.hex(),'first_global_clock':row['server']['movement']['global_clock']}
 row['world_frame']=key
 if nav_identity is None:
  api=m.u32(handle,0x14088E30);vt=m.u32(handle,api)
  world=int(row['server']['world'],16);table=m.u32(handle,world+0x2564)
  actors=[]
  for eid in (1,2,3):
   obj=m.u32(handle,table+eid*4)
   if not obj or m.u32(handle,obj+4)!=eid:raise RuntimeError('registered native occupancy actor identity mismatch')
   n=m.u32(handle,obj+0x178)
   if n>9:raise RuntimeError('registered footprint capacity mismatch')
   actors.append({'entity_id':eid,'vtable':hex(m.u32(handle,obj)),'footprint':list(map(list,struct.iter_unpack('<2i',m.read(handle,m.u32(handle,obj+0x174),n*8))))})
  nav_identity={'navigation_object':hex(nav),'width':width,'height':height,'occupancy_pointer':hex(grid),'world_api_object':hex(api),'world_api_vtable':hex(vt),'world_api_table_hex':m.read(handle,vt,0x80).hex(),'world_api_object_hex':m.read(handle,api,0x100).hex(),'actors':actors}
 row['navigation_collision_mode']=m.u32(handle,nav+0x4C)
 return row
q.capture=capture
# Preserve accepted commands that acquire a multi-cell route during the held
# click. The cursor-world/foreground/entity/destination gates are unchanged.
source=__import__('inspect').getsource(q.send_world)
source=source.replace(" if post['server']['movement']['path_count']!=1 or post['server']['movement']['path_cells']!=[list(target)]:raise RuntimeError('native path is not one direct segment to the requested cell')", " if not post['server']['route']['initialized'] or not post['server']['route']['cells']:raise RuntimeError('accepted command has no initialized native route')")
exec(compile(source,str(OUT/'observe.py')+':route-acceptance','exec'),q.__dict__)
if __name__=='__main__':
 (OUT/'input-before.json').write_text(json.dumps(q.m.snapshot(),indent=2),encoding='utf-8')
 try:code=q.base.main()
 finally:
  (OUT/'world-frames.json').write_text(json.dumps({'identity':nav_identity,'frames':world_frames},indent=2),encoding='utf-8')
 path=OUT/'runtime-observation.json';doc=json.loads(path.read_text(encoding='utf-8'))
 doc.update(schema='zlato2.route-replanning.v1',iteration=757,run_id=OUT.name,method='Read-only complete native route fields, registered actor footprints and occupancy patch during baseline/retarget/forward/return. No debugger, patches or injected calls.')
 doc.pop('material_difference_from_582',None)
 if 'instrumentation_source' in doc:doc['instrumentation_source']['patched_byte_policy']='No process writes or instrumentation.'
 path.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
 raise SystemExit(code)
