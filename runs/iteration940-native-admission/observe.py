from pathlib import Path
import sys,os,ast,json,ctypes as C,ctypes.wintypes as W,struct,time,hashlib,importlib.util
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from automation.goldenctl import inspect,process_rows
from automation.lifecycle import norm
PROJECT=resolve_host_path('project_root');RUN=assert_writable_target(PROJECT/'runs/iteration940-native-admission')
assert not (RUN/'manifest.json').exists() and not (RUN/'observation.json').exists()
for part in ('screenshots','diagnostics'):assert_writable_target(RUN/part).mkdir(exist_ok=True)
os.environ['ZLATO2RE_RUN_DIR']=str(RUN)
spec=importlib.util.spec_from_file_location('native940controller',PROJECT/'runs/20261009T141408.749362Z-input-object-7c9a13f2/controller.py');controller=importlib.util.module_from_spec(spec);spec.loader.exec_module(controller)
WORK=resolve_host_path('runtime_work');GAME=WORK/'game/GoldenLand.exe';CLIENT_DLL=WORK/'game/Client.dll';SERVER_DLL=WORK/'game/Server.dll'
SERVER_SHA256='418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837';SERVER_BASE=0x14000000;SERVER_IMAGE_SIZE=638976;SERVER_WORLD_GLOBAL=0x14088dc4;SERVER_TYPE2_VTABLE=0x1408e4a8;CLIENT_OWNER_GLOBAL=0x12110f28;CLIENT_TYPE2_VTABLE=0x12125b28
K=C.WinDLL('kernel32',use_last_error=True);U=C.WinDLL('user32',use_last_error=True);U.GetForegroundWindow.restype=W.HWND
K.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];K.OpenProcess.restype=W.HANDLE
K.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)];K.ReadProcessMemory.restype=W.BOOL
K.CloseHandle.argtypes=[W.HANDLE];K.CloseHandle.restype=W.BOOL
source=PROJECT/'runs/iteration901-client-interaction/prepared-observer.py';selected={'read_exact','u32','slots','runtime_modules','memory_snapshot'}
ns=[n for n in ast.parse(source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name in selected];assert {n.name for n in ns}==selected
exec(compile(ast.Module(body=ns,type_ignores=[]),str(source),'exec'),globals())
obs={'iteration':940,'status':'PREPARED','method':'Server exact-name->numeric Client ID->current hit pointer; one fresh same-session identity-gated target click after one null-hit ground reveal. Not prior pixel-only admission.','memory_access':'ReadProcessMemory only; no debugger/writes','gates':[],'snapshots':[],'inputs':[],'scan':[],'reused_observer_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
def save():assert_writable_target(RUN/'observation.json').write_text(json.dumps(obs,ensure_ascii=False,indent=2),encoding='utf-8')
def foreground():
 m=controller.load();hwnd=int(controller.current_window(m)['hwnd'])
 if not controller.focus(hwnd) or U.GetForegroundWindow()!=hwnd:raise RuntimeError('owned foreground gate failed')
 return hwnd
def frame(hwnd,label):
 if U.GetForegroundWindow()!=hwnd:raise RuntimeError('foreground lost before screenshot')
 p=assert_writable_target(RUN/'screenshots'/f'{label}.png');controller.driver._grab(hwnd).save(p);return p
def snapshot(hwnd,label,point=None):
 p=frame(hwnd,label);s=memory_snapshot(point,p);h=K.OpenProcess(0x410,False,s['pid'])
 if not h:raise C.WinError(C.get_last_error())
 try:
  for records in s['server_type2_actor_records_by_key'].values():
   for r in records:
    ptr=int(r['pointer'],16);r['exact_name_cp1251']=read_exact(h,ptr+0x4c,260).split(b'\0',1)[0].decode('cp1251')
    r['action_plus168_raw']=u32(h,ptr+0x168)
 finally:K.CloseHandle(h)
 s['phase']=label;s['screenshot_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();obs['snapshots'].append(s);save();return s
controller.STEPS=[('menu','load_menu',770,235),('load_menu','slot0_selected',210,130),('slot0_selected','loaded_candidate',618,693)]
controller.STAGE_GATES.update({'load_menu':{'min_colors':1800,'min_content':.70,'reference':None},'slot0_selected':{'min_colors':1800,'min_content':.70,'reference':None},'loaded_candidate':{'min_colors':1000,'min_content':.40,'reference':None}})
def approve(stage):
 m=controller.load();assert m['last_stage']==stage and m['screenshots'][-1]['gate']=='PASS'
 m['stage_visually_confirmed']=True;m['visual_confirmation']={'stage':stage,'method':'positive/negative content gates plus exact row selection'};controller.save(m)
def score(path,ref,maximum):
 value=controller.gray_mad(controller.Image.open(path),ref);obs['gates'].append({'frame':str(path.relative_to(PROJECT)),'reference':str(ref.relative_to(PROJECT)),'gray_mad':value,'maximum':maximum});save()
 if value is None or value>maximum:raise RuntimeError('screenshot content gate failed')
try:
 save();controller.start();approve('menu');controller.step(1)
 m=controller.load();score(PROJECT/m['steps'][-1]['post_screenshot'],PROJECT/'runs/iteration789-slot5-load-02/screenshots/step-001-load_menu.png',20);approve('load_menu')
 controller.step(2);m=controller.load();image=controller.Image.open(PROJECT/m['steps'][-1]['post_screenshot']).convert('RGB')
 def border(y):return sum(g>r*1.15 and g>b*1.1 and g>80 for r,g,b in (image.getpixel((x,y)) for x in range(60,367)))
 assert border(170)>250 and border(610)<50
 assert sum(max(p)<80 for p in image.crop((60,99,367,177)).getdata())>100
 approve('slot0_selected');controller.step(3);hwnd=foreground();time.sleep(5)
 initial=snapshot(hwnd,'loaded');score(PROJECT/initial['screenshot'],PROJECT/'runs/20261010T001549.949008Z-iter566-slot0-load/screenshots/04-post_load_repeat.png',12)
 targets=[r for rs in initial['server_type2_actor_records_by_key'].values() for r in rs if r['exact_name_cp1251']=='L1.P618_Svet_1Zav']
 assert len(targets)==1,targets
 target=targets[0];key=target['actor_key'];clients=[r for r in initial['client_entities'] if r['entity_id']==key];assert len(clients)==1
 ptr=int(clients[0]['pointer'],16);obs['target']={'server':target,'client':clients[0]};save()
 # One known clear-floor reveal, admitted only after the current native hit is null.
 controller.driver._hover(hwnd,485,435,seconds=.15);floor=snapshot(hwnd,'floor-gate',(485,435));assert floor['owner_hit_target_plus_0x418']=='0x0'
 obs['inputs'].append({'kind':'ground-reveal','record':controller.driver._move_and_click(hwnd,485,435)});save();time.sleep(6)
 revealed=snapshot(hwnd,'revealed');score(PROJECT/revealed['screenshot'],PROJECT/'runs/iteration795-quest-native-03/screenshots/after-ground-pan.png',20)
 # Bounded room scan uses native hit association, not actor-color or stale-point inference.
 h=K.OpenProcess(0x410,False,initial['pid']);assert h
 owner=int(initial['owner_pointer'],16);point=None;deadline=time.monotonic()+45
 try:
  for y in range(540,669,8):
   for x in range(320,457,8):
    if time.monotonic()>deadline:break
    if U.GetForegroundWindow()!=hwnd:raise RuntimeError('foreground lost during scan')
    controller.driver._hover(hwnd,x,y,seconds=.05);hit=u32(h,owner+0x418)
    obs['scan'].append({'point':[x,y],'hit_pointer':hex(hit)})
    if hit==ptr:point=(x,y);break
   if point or time.monotonic()>deadline:break
 finally:K.CloseHandle(h)
 save()
 if point is None:
  obs['status']='NO_ASSOCIATED_P618_HIT_NO_TARGET_CLICK'
 else:
  before=snapshot(hwnd,'target-preclick',point)
  assert before['hit_target_client_entity_ids']==[key] and before['owner_hit_target_plus_0x418']==hex(ptr)
  current=before['server_type2_actor_records_by_key'][str(key)];assert len(current)==1 and current[0]['pointer']==target['pointer'] and current[0]['exact_name_cp1251']=='L1.P618_Svet_1Zav'
  assert U.GetForegroundWindow()==hwnd
  record=controller.driver._move_and_click(hwnd,*point,hold=.35,steps=6);obs['inputs'].append({'kind':'P618-identity-gated-single-click','point':list(point),'record':record});save()
  time.sleep(4);snapshot(hwnd,'target-postclick-4s',point);time.sleep(8);snapshot(hwnd,'target-postclick-12s',point)
  obs['status']='IDENTITY_GATED_TARGET_CLICK_CAPTURED'
except BaseException as e:
 obs['status']='FAILED';obs['error']=repr(e)
finally:
 save()
 if (RUN/'manifest.json').exists():
  try:controller.cleanup()
  except BaseException as e:obs['cleanup_error']=repr(e)
 obs['remaining_processes']=[r for r in process_rows() if r['name'].casefold() in ('goldenland.exe','dxwnd.exe')];save()
print(json.dumps({k:obs.get(k) for k in ('status','error','cleanup_error','remaining_processes')},indent=2))
if obs['status']=='FAILED' or obs['remaining_processes'] or obs.get('cleanup_error'):raise SystemExit(1)
