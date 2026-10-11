from __future__ import annotations
import ctypes as C,ctypes.wintypes as W,hashlib,importlib.util,json,struct,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
from tools.pe_map import load
OUT=assert_writable_target(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
OUT.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('movement_fields',ROOT/'runs/movement-slot1-fields/observe.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=OUT;m.base.OUT=OUT
base_capture=m.capture;base_gesture=m.original_click;server_checked=False;stage='baseline'
server_image=load(resolve_host_path('authoritative_zlato2')/'Server.dll');server_sha=hashlib.sha256(server_image.data).hexdigest();pe=struct.unpack_from('<I',server_image.data,0x3C)[0];server_size=struct.unpack_from('<I',server_image.data,pe+24+56)[0]
def capture(handle,phase):
 global server_checked
 if not server_checked:
  rows=[r for r in m.base.process_rows() if r['name'].lower()=='goldenland.exe' and m.base.norm(r.get('executable_path') or '')==m.base.norm(str(m.base.WORK/'game/GoldenLand.exe'))]
  if len(rows)!=1:raise RuntimeError('ambiguous owned game identity')
  proc=next(r for r in m.base.inspect('GoldenLand.exe') if r['pid']==rows[0]['pid']);module=next(r for r in proc['modules'] if r['name'].lower()=='server.dll')
  if m.base.norm(module['path'])!=m.base.norm(str(m.base.WORK/'game/Server.dll')) or int(module['base'],16)!=0x14000000 or module['image_size']!=server_size:raise RuntimeError(f'loaded Server path/base/size mismatch: {module}')
  from automation.disposable import digest
  module['file_sha256']=digest(Path(module['path']))
  if module['file_sha256']!=server_sha:raise RuntimeError('loaded Server file hash mismatch')
  a=0x1405CBF0;expected=server_image.data[server_image.va2off(a):server_image.va2off(a)+32]
  if m.read(handle,a,32)!=expected:raise RuntimeError('loaded Server API byte mismatch')
  (OUT/'server-identity.json').write_text(json.dumps({'module':module,'expected_sha256':server_sha,'api_first32_match':True},indent=2),encoding='utf-8');server_checked=True
 row=base_capture(handle,phase);world=m.u32(handle,0x14088DC4)
 if m.u32(handle,world)!=0x14092EA0:raise RuntimeError('Server world vtable mismatch')
 players=m.u32(handle,world+0x1CF4);player=m.u32(handle,players);entity_id=m.u32(handle,player)
 table=m.u32(handle,world+0x2564);bitmap=m.u32(handle,m.u32(handle,world+0x2568));capacity=m.u32(handle,world+0x256C)
 if capacity>4096 or entity_id>=capacity or not(m.read(handle,bitmap+entity_id//8,1)[0]&(1<<(entity_id%8))):raise RuntimeError('Server controlled entity outside occupied registry')
 actor=m.u32(handle,table+4*entity_id)
 if m.u32(handle,actor+4)!=entity_id or entity_id!=row['selected_entity_id']:raise RuntimeError('Server player/actor/Client selected ID join failed')
 queue=struct.unpack('<132I',m.read(handle,actor+0x2788,0x210));mode=m.u32(handle,0x1407FAFC)
 row['control_stage']=stage;row['server']={'world':hex(world),'player_index':0,'player_record':hex(player),'entity_id':entity_id,'actor':hex(actor),'vtable':hex(m.u32(handle,actor)),'position':list(struct.unpack('<2i',m.read(handle,actor+0x18,8))),'movement_mode':m.u32(handle,mode+0x8C),'queue_read':queue[128],'queue_write':queue[129],'queue_aux':list(queue[130:]),'queue_records':[list(queue[i:i+4]) for i in range(0,128,4)]}
 return row
m.capture=capture
user=C.WinDLL('user32',use_last_error=True);user.GetForegroundWindow.restype=W.HWND;user.ClientToScreen.argtypes=[W.HWND,C.POINTER(W.POINT)];user.ClientToScreen.restype=W.BOOL;user.SetCursorPos.argtypes=[C.c_int,C.c_int];user.SetCursorPos.restype=W.BOOL;user.SendInput.argtypes=[W.UINT,C.c_void_p,C.c_int];user.SendInput.restype=W.UINT
def hover(hwnd,x,y):
 from automation.render_capture import _MOUSEINPUT
 if int(user.GetForegroundWindow() or 0)!=hwnd:raise RuntimeError('hover foreground lost')
 p=W.POINT(x,y)
 if not user.ClientToScreen(hwnd,C.byref(p)) or not user.SetCursorPos(p.x,p.y):raise OSError(C.get_last_error(),'hover coordinate placement')
 event=m.base.menu._INPUT();event.type=0;event.mi=_MOUSEINPUT(1,0,0,0x0001,0,0)
 if user.SendInput(1,C.pointer(event),C.sizeof(event))!=1:raise RuntimeError('hover motion not inserted')
def gesture(hwnd,x,y,**kw):
 global stage
 if (x,y)==(618,693):
  shot=m.base.menu._grab(hwnd).convert('RGB');band=shot.crop((60,200,360,265)).convert('L');hist=band.histogram();dark=sum(hist[:80])/sum(hist)
  gate={'slot1_dark_fraction':dark,'threshold':.03,'passed':dark>=.03};(OUT/'slot1-populated-gate.json').write_text(json.dumps(gate,indent=2),encoding='utf-8')
  if not gate['passed']:raise RuntimeError('slot1 populated-row gate failed; load not sent')
 if (x,y)==(512,300):
  stage='camera-hover-control';hover(hwnd,1008,350);time.sleep(1.2);hover(hwnd,512,300);time.sleep(1.2)
  m.base.capture_frame(hwnd,OUT/'screenshots/camera-control.png');stage='ground-command'
 result=base_gesture(hwnd,x,y,**kw)
 if (x,y)==(512,300):stage='after-command'
 return result
m.original_click=gesture
def owned_focus(hwnd):
 pid=W.DWORD();user.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)];user.GetWindowThreadProcessId.restype=W.DWORD
 target_thread=user.GetWindowThreadProcessId(hwnd,C.byref(pid))
 rows=[r for r in m.base.process_rows() if r['pid']==pid.value and m.base.norm(r.get('executable_path') or '')==m.base.norm(str(m.base.WORK/'game/GoldenLand.exe'))]
 if len(rows)!=1:raise RuntimeError('focus target is not the owned game')
 current=m.base.k.GetCurrentThreadId();user.AttachThreadInput.argtypes=[W.DWORD,W.DWORD,W.BOOL];user.AttachThreadInput.restype=W.BOOL
 for name in ('SetForegroundWindow','BringWindowToTop','SetActiveWindow','SetFocus'):
  getattr(user,name).argtypes=[W.HWND]
 user.ShowWindow.argtypes=[W.HWND,C.c_int];user.ShowWindow(hwnd,9)
 attempts=[]
 for _ in range(5):
  foreground=user.GetForegroundWindow();foreground_thread=user.GetWindowThreadProcessId(foreground,None) if foreground else 0;attached=[]
  try:
   for thread in set((target_thread,foreground_thread)):
    if thread and thread!=current and user.AttachThreadInput(current,thread,True):attached.append(thread)
   user.BringWindowToTop(hwnd);user.SetActiveWindow(hwnd);user.SetForegroundWindow(hwnd);user.SetFocus(hwnd)
  finally:
   for thread in reversed(attached):
    if not user.AttachThreadInput(current,thread,False):raise RuntimeError('focus thread attachment cleanup failed')
  passed=int(user.GetForegroundWindow() or 0)==hwnd;attempts.append({'target_thread':target_thread,'foreground_thread':foreground_thread,'attached_and_detached':attached,'exact_foreground_match':passed})
  if passed:break
  time.sleep(.2)
 (OUT/'focus-gate.json').write_text(json.dumps({'pid':pid.value,'hwnd':hex(hwnd),'method':'owned target plus prior foreground thread attachment, always detached','attempts':attempts,'passed':passed},indent=2),encoding='utf-8')
 return passed
m.base.focus=owned_focus
if __name__=='__main__':
 (OUT/'input-before.json').write_text(json.dumps(m.snapshot(),indent=2),encoding='utf-8')
 code=m.base.main()
 manifest_path=OUT/'runtime-observation.json';manifest=json.loads(manifest_path.read_text(encoding='utf-8'));manifest.update(schema='zlato2.movement-slot1-command.v1',iteration=755,run_id='movement-slot1-command',method='ReadProcessMemory only: Server player[0] -> entity registry -> actor identity and command queue, joined by entity ID to Client; no-command baseline, camera-only hover control, one verified ground gesture.')
 manifest.pop('material_difference_from_582',None)
 if 'instrumentation_source' in manifest:manifest['instrumentation_source']['patched_byte_policy']='No debugger, breakpoints, hardware watches or process writes.'
 manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 raise SystemExit(code)
