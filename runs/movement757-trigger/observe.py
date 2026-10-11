from __future__ import annotations
import ctypes as C, importlib.util, json, struct, sys, threading, time, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
OUT=assert_writable_target(Path(__file__).parent)
spec=importlib.util.spec_from_file_location('route',ROOT/'runs/movement757-route/observe.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.OUT=OUT;q=r.q;q.OUT=OUT;q.command.OUT=OUT;q.m.OUT=OUT;q.base.OUT=OUT
terrain=None;mutation={'cell':[73,79],'registered_value':3,'synthetic_causal_control':True,'restored':False};old_capture=q.capture
host=q.command.load(resolve_host_path('authoritative_zlato2')/'GoldenLand.exe')
def capture(handle,label):
 global terrain
 row=old_capture(handle,label)
 if terrain is None:
  m=q.m;api=m.u32(handle,0x14088E30);vt=m.u32(handle,api)
  if m.u32(handle,vt+0x64)!=0x426234:raise RuntimeError('native world terrain API identity mismatch')
  expected=host.data[host.va2off(0x426234):host.va2off(0x426234)+0x5B]
  if m.read(handle,0x426234,len(expected))!=expected:raise RuntimeError('complete loaded terrain API bytes mismatch')
  width,height=struct.unpack('<2I',m.read(handle,api+0x328,8));table=m.u32(handle,api+0x330)
  if (width,height)!=(r.nav_identity['width'],r.nav_identity['height']):raise RuntimeError('native terrain/occupancy dimension join mismatch')
  columns=struct.unpack('<'+str((width+1)//2)+'I',m.read(handle,table,4*((width+1)//2)))
  blocked=[]
  for x in range(54,80):
   col=m.read(handle,columns[x//2],0x28*((height+1)//2))
   for y in range(64,90):
    flags=struct.unpack_from('<I',col,(y//2)*0x28)[0]
    if flags&(0x100<<((x&1)+2*(y&1))):blocked.append([x,y])
  terrain={'bounds':[54,64,80,90],'dimensions':[width,height],'blocked_cells':blocked,'mask':256,'host_api':'0x426234','complete_loaded_host_api_match':True}
 return row
q.capture=capture

def gesture(hwnd,x,y,**kw):
 if (x,y)!=(512,300):return q.command.gesture(hwnd,x,y,**kw)
 base=q.base;m=q.m
 rows=[p for p in base.process_rows() if p['name'].casefold()=='goldenland.exe' and base.norm(p.get('executable_path') or '')==base.norm(str(base.WORK/'game/GoldenLand.exe'))]
 if len(rows)!=1:raise RuntimeError('ambiguous owned native control target')
 pid=rows[0]['pid'];handle=base.k.OpenProcess(0x438,False,pid)
 if not handle:raise OSError(C.get_last_error(),'OpenProcess scoped read/write control')
 address=None;original=None;thread=None
 def write_exact(data):
  owned=[p for p in base.process_rows() if p['pid']==pid and base.norm(p.get('executable_path') or '')==base.norm(str(base.WORK/'game/GoldenLand.exe'))]
  if len(owned)!=1:raise RuntimeError('native control ownership lost before write')
  count=C.c_size_t();buffer=C.create_string_buffer(data)
  if not base.k.WriteProcessMemory(handle,C.c_void_p(address),buffer,len(data),C.byref(count)) or count.value!=len(data):raise OSError(C.get_last_error(),'scoped occupancy write')
  if m.read(handle,address,len(data))!=data:raise RuntimeError('scoped occupancy write readback mismatch')
 def save():
  (OUT/'occupancy-control.json').write_text(json.dumps(mutation,indent=2),encoding='utf-8')
 try:
  baseline=q.record(handle,'baseline')
  if baseline['server']['position']!=[882,733] or baseline['server']['movement']['action']!=0:raise RuntimeError('proven initial ID1 scenario missing')
  def poll():
   try:
    while not q.stop.is_set():q.record(handle);time.sleep(.006)
   except Exception as exc:q.errors.append(repr(exc));q.stop.set()
  thread=threading.Thread(target=poll,daemon=True);thread.start()
  base.capture_frame(hwnd,OUT/'screenshots/before-command.png');(OUT/'before-command.ready').write_text('ready',encoding='utf-8');print('BEFORE_COMMAND_READY',flush=True)
  deadline=time.monotonic()+120
  while not(OUT/'allow-ground-input').exists():
   if time.monotonic()>deadline or q.errors:raise RuntimeError('bounded visual control gate did not approve')
   time.sleep(.1)
  fresh=q.record(handle,'clear-control')
  if fresh['server']['position']!=[882,733]:raise RuntimeError('ID1 changed before occupancy control')
  nav=r.nav_identity;address=int(nav['occupancy_pointer'],16)+4*(nav['width']*79+73);original=m.read(handle,address,4)
  if original!=b'\xff'*4:raise RuntimeError('refusing to overwrite a naturally occupied control cell')
  mutation.update(address=hex(address),original_hex=original.hex(),installed_hex=struct.pack('<i',3).hex(),before=fresh)
  write_exact(struct.pack('<i',3));mutation['installed_readback_exact']=True;save();q.record(handle,'installed-control')
  first=q.send_world(handle,hwnd,(69,78),'route-forward')
  arrival=q.settled(handle,'route-arrival');base.capture_frame(hwnd,OUT/'screenshots/route-arrival.png')
  mutation['arrival']=arrival;mutation['before_restore_hex']=m.read(handle,address,4).hex()
  write_exact(original);mutation['restored']=True;mutation['restore_readback_hex']=m.read(handle,address,4).hex();save()
  q.send_world(handle,hwnd,(73,81),'clear-return');returned=q.settled(handle,'clear-return-arrival')
  q.send_world(handle,hwnd,(69,78),'clear-forward');direct=q.settled(handle,'clear-forward-arrival');base.capture_frame(hwnd,OUT/'screenshots/clear-forward-arrival.png')
  (OUT/'arrivals.json').write_text(json.dumps({'route':arrival,'clear_return':returned,'clear_forward':direct},indent=2),encoding='utf-8')
  if q.errors:raise RuntimeError(q.errors)
  return {'kind':'native-occupancy-causal-control','command_count':len(q.events),'synthetic_world_control':True,'restored':mutation['restored']}
 finally:
  q.stop.set()
  if thread:thread.join(5)
  if thread and thread.is_alive():q.errors.append('sampler thread did not stop')
  try:
   if original is not None and not mutation['restored']:
    write_exact(original);mutation['restored']=True;mutation['restore_readback_hex']=m.read(handle,address,4).hex()
  except Exception as exc:mutation['restore_error']=repr(exc);q.errors.append('occupancy restoration failed: '+repr(exc))
  save();base.k.CloseHandle(handle)
  (OUT/'samples.json').write_text(json.dumps({'samples':q.samples,'errors':q.errors,'instrumentation':'One four-byte occupancy-cell field perturbation; exact restoration; no debugger or code patch'},indent=2),encoding='utf-8')
q.base.menu._move_and_click=gesture
if __name__=='__main__':
 (OUT/'input-before.json').write_text(json.dumps(q.m.snapshot(),indent=2),encoding='utf-8')
 code=q.base.main()
 (OUT/'world-frames.json').write_text(json.dumps({'identity':r.nav_identity,'terrain':terrain,'frames':r.world_frames},indent=2),encoding='utf-8')
 path=OUT/'runtime-observation.json';doc=json.loads(path.read_text(encoding='utf-8'));doc.update(schema='zlato2.route-causal-control.v1',iteration=757,run_id=OUT.name,method='One registered-ID3 occupancy field control; native ground input and computed route; cleared return/forward discriminator. No code/debugger instrumentation.')
 doc.pop('material_difference_from_582',None)
 doc['instrumentation_source']['patched_byte_policy']='One four-byte world-occupancy field only; no code patch or debugger.'
 doc['cleanup']['occupancy_control']=mutation
 doc['cleanup']['ok']=bool(doc['cleanup']['ok'] and mutation['restored'] and mutation.get('restore_readback_hex')==mutation.get('original_hex') and not mutation.get('restore_error'))
 path.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
 raise SystemExit(code if doc['cleanup']['ok'] else 1)
