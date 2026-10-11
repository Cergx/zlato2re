from __future__ import annotations
import ctypes as C,ctypes.wintypes as W,importlib.util,json,struct,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
OUT=assert_writable_target(Path(__file__).parent)
sys.argv=[sys.argv[0],str(OUT)]
spec=importlib.util.spec_from_file_location('repeat_command',ROOT/'runs/movement-slot1-command/observe.py')
command=importlib.util.module_from_spec(spec);spec.loader.exec_module(command)
m=command.m;base=m.base
original_capture=m.capture
samples=[];events=[];stop=threading.Event();errors=[];phase='baseline'
allowed=frozenset(map(tuple,json.loads((ROOT/'evidence/scenarios/slot1-rl5-movement.json').read_text(encoding='utf-8'))['movement']['supported_target_cells']))

def capture(handle,label):
 row=original_capture(handle,label)
 if row['server']['vtable'].lower()!='0x1408e4a8' or row['server']['entity_id']!=1:raise RuntimeError('controlled actor identity drift')
 actor=int(row['server']['actor'],16);blob=m.read(handle,actor,0x650)
 u=lambda off:struct.unpack_from('<I',blob,off)[0]
 f=lambda off:list(struct.unpack_from('<2f',blob,off))
 p=lambda off:list(struct.unpack_from('<2i',blob,off))
 count=u(0x550)
 if count>111:raise RuntimeError('native path exceeds declared fixed array')
 profile=u(0x16C)
 row['server']['position']=p(0x18)
 row['server']['movement']={'action':u(0x168),'animation':u(0x5F4),'heading':u(0x28),'frame':u(0x20),'tick_ms':u(0x55C),'tick_clock':u(0x630),'global_clock':m.u32(handle,0x14088E1C),'next_float':f(0x4FC),'velocity':f(0x584),'current_cell':p(0x604),'destination':p(0x60C),'segment_stop_world':p(0x620),'previous_float':f(0x628),'path_count':count,'path_remaining':u(0x554),'path_cells':[p(0x17C+8*i) for i in range(count)],'profile_xy_step':list(struct.unpack('<2f',m.read(handle,profile+8,8))) if profile else None,'turn_sign':u(0x4EC),'turn_target':u(0x4F0),'turn_complete':u(0x63C)}
 return row

def record(handle,label=None):
 row=capture(handle,label or phase);samples.append(row);return row

def send_world(handle,hwnd,target,label,require_moving=False):
 global phase
 if target not in allowed:raise RuntimeError('input target outside retained corridor')
 from automation.render_capture import _MOUSEINPUT
 user=command.user
 user.GetCursorPos.argtypes=[C.POINTER(W.POINT)];user.GetCursorPos.restype=W.BOOL
 def owned():
  if int(user.GetForegroundWindow() or 0)!=hwnd:raise RuntimeError('owned foreground lost before command input')
 def motion(dx,dy):
  owned();item=base.menu._INPUT();item.type=0;item.mi=_MOUSEINPUT(dx,dy,0,1,0,0)
  if user.SendInput(1,C.pointer(item),C.sizeof(item))!=1:raise RuntimeError('relative mouse motion not inserted')
 def button(down):
  if down:owned()
  item=base.menu._INPUT();item.type=0;item.mi=_MOUSEINPUT(0,0,0,2 if down else 4,0,0)
  if user.SendInput(1,C.pointer(item),C.sizeof(item))!=1:raise RuntimeError('mouse button event not inserted')
 phase=label+'-positioning';before=record(handle)
 for attempt in range(8):
  row=record(handle);camera=row['camera_fields_9590'][:2];view=row['viewport_95bc'][:2]
  client=(target[0]*12+6-camera[0]+view[0],target[1]*9+4-camera[1]+view[1])
  if not(10<=client[0]<1000 and 20<=client[1]<620):raise RuntimeError('corridor command outside safe world viewport')
  end=W.POINT(*client)
  if not user.ClientToScreen(hwnd,C.byref(end)):raise OSError(C.get_last_error(),'ClientToScreen')
  current=W.POINT()
  if not user.GetCursorPos(C.byref(current)):raise OSError(C.get_last_error(),'GetCursorPos')
  for i in range(6):motion(round((end.x-current.x)/6),round((end.y-current.y)/6));time.sleep(.02)
  owned()
  if not user.SetCursorPos(end.x,end.y):raise OSError(C.get_last_error(),'SetCursorPos')
  motion(1,0);user.SetCursorPos(end.x,end.y);time.sleep(.06)
  pre=record(handle)
  if tuple(v//s for v,s in zip(pre['cursor_world'],(12,9)))==target:break
 else:raise RuntimeError('native cursor-world target gate did not converge')
 if require_moving and pre['server']['movement']['action']!=4:raise RuntimeError('mid-command window missed before mouse-down')
 phase=label+'-down';pre=record(handle);button(True)
 try:time.sleep(.35)
 finally:button(False)
 phase=label+'-after';post=record(handle)
 if post['server']['movement']['destination']!=list(target):raise RuntimeError('requested ground destination not accepted; preserve samples and pivot')
 if post['server']['movement']['path_count']!=1 or post['server']['movement']['path_cells']!=[list(target)]:raise RuntimeError('native path is not one direct segment to the requested cell')
 event={'label':label,'target':list(target),'client':list(client),'before':before,'pre_down':pre,'post_up':post,'mouse_down_count':1,'mouse_up_count':1,'relative_steps_per_attempt':6,'hold_seconds':.35,'cursor_world_gate':True}
 events.append(event);(OUT/'commands.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 return event

def settled(handle,label,timeout=10):
 global phase
 phase=label;deadline=time.monotonic()+timeout;stable=0;last=None
 while time.monotonic()<deadline:
  row=record(handle);mv=row['server']['movement'];value=(tuple(mv['previous_float']),mv['action'])
  stable=stable+1 if value==last and mv['action']==0 and mv['velocity']==[0.0,0.0] else 0;last=value
  if stable>=4:return row
  time.sleep(.06)
 raise RuntimeError('bounded native arrival/idle gate did not settle')

def gesture(hwnd,x,y,**kw):
 global phase
 if (x,y)!=(512,300):return command.gesture(hwnd,x,y,**kw)
 rows=[r for r in base.process_rows() if r['name'].casefold()=='goldenland.exe' and base.norm(r.get('executable_path') or '')==base.norm(str(base.WORK/'game/GoldenLand.exe'))]
 if len(rows)!=1:raise RuntimeError('ambiguous owned read-only target')
 handle=base.k.OpenProcess(0x410,False,rows[0]['pid'])
 if not handle:raise OSError(C.get_last_error(),'read-only OpenProcess')
 thread=None
 try:
  baseline=record(handle)
  if baseline['server']['position']!=[882,733] or baseline['server']['movement']['action']!=0:raise RuntimeError('measured initial scenario not present')
  def poll():
   try:
    while not stop.is_set():record(handle);time.sleep(.006)
   except Exception as exc:errors.append(repr(exc));stop.set()
  thread=threading.Thread(target=poll,daemon=True);thread.start();time.sleep(1)
  base.capture_frame(hwnd,OUT/'screenshots/before-command.png')
  (OUT/'before-command.ready').write_text('ready',encoding='utf-8');print('BEFORE_COMMAND_READY',flush=True)
  end=time.monotonic()+120
  while not(OUT/'allow-ground-input').exists():
   if time.monotonic()>end:raise RuntimeError('visual gate timed out without authorization')
   if errors:raise RuntimeError(errors)
   time.sleep(.1)
  first=send_world(handle,hwnd,(57,69),'initial')
  if first['post_up']['server']['movement']['action']!=4 or first['post_up']['server']['movement']['destination']!=[57,69]:raise RuntimeError('initial command positive control failed')
  mid=send_world(handle,hwnd,(73,81),'mid-retarget',require_moving=True)
  arrival=settled(handle,'after-mid-arrival');base.capture_frame(hwnd,OUT/'screenshots/after-mid-arrival.png')
  returned=send_world(handle,hwnd,(69,78),'forward-after-arrival')
  return_arrival=settled(handle,'return-arrival');base.capture_frame(hwnd,OUT/'screenshots/return-arrival.png')
  again=send_world(handle,hwnd,(73,81),'return-after-arrival')
  final=settled(handle,'final-arrival');base.capture_frame(hwnd,OUT/'screenshots/final-arrival.png')
  if errors:raise RuntimeError(errors)
  (OUT/'arrivals.json').write_text(json.dumps({'after_mid':arrival,'after_forward':return_arrival,'after_return':final},ensure_ascii=False,indent=2),encoding='utf-8')
  return {'kind':'repeated-ground-world-input','command_count':len(events),'targets':[e['target'] for e in events],'read_only_observation':True}
 finally:
  stop.set()
  if thread:thread.join(5)
  if thread and thread.is_alive():errors.append('sampler thread did not stop')
  base.k.CloseHandle(handle)
  (OUT/'samples.json').write_text(json.dumps({'samples':samples,'errors':errors,'instrumentation':'ReadProcessMemory only; no debugger, breakpoint or process writes'},ensure_ascii=False,indent=2),encoding='utf-8')

base.menu._move_and_click=gesture
if __name__=='__main__':
 (OUT/'input-before.json').write_text(json.dumps(m.snapshot(),indent=2),encoding='utf-8')
 code=base.main()
 path=OUT/'runtime-observation.json';doc=json.loads(path.read_text(encoding='utf-8'))
 doc.update(schema='zlato2.repeated-movement.v1',iteration=756,run_id=OUT.name,method='ReadProcessMemory only; owned ground inputs with native cursor-world gate; initial, mid-movement retarget, post-arrival return and forward-after-return.')
 doc.pop('material_difference_from_582',None)
 if 'instrumentation_source' in doc:doc['instrumentation_source']['patched_byte_policy']='No debugger, breakpoints, watches or process writes.'
 path.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
 raise SystemExit(code)
