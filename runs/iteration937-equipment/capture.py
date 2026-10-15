from pathlib import Path
import sys,ast,json,hashlib,struct,time,ctypes as C,ctypes.wintypes as W
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
from automation.goldenctl import inspect,process_rows
from automation.lifecycle import norm
WORK=resolve_host_path('runtime_work');CLIENT_DLL=WORK/'game/Client.dll';SERVER_DLL=WORK/'game/Server.dll'
SERVER_BASE=0x14000000;SERVER_IMAGE_SIZE=638976;SERVER_SHA256='418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837'
K=C.WinDLL('kernel32',use_last_error=True);U=C.WinDLL('user32',use_last_error=True)
K.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];K.OpenProcess.restype=W.HANDLE
K.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)];K.ReadProcessMemory.restype=W.BOOL
K.CloseHandle.argtypes=[W.HANDLE];U.GetForegroundWindow.restype=W.HWND
source=ROOT/'runs/iteration885-kotar-owner-bracket/observe.py'
names={'read_exact','u32','slots','direct_bitmap_slots','runtime_modules','iteration885_focus_target'}
nodes=[n for n in ast.parse(source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes}==names
SLOT_PROBES=[]
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),globals())

def snapshot(controller,hwnd,label):
 manifest=controller.load();pid=manifest['processes']['goldenland']['pid'];controller.check_process(pid,controller.GAME)
 assert U.GetForegroundWindow()==hwnd
 mods=runtime_modules(pid);h=K.OpenProcess(0x410,False,pid)
 if not h:raise C.WinError(C.get_last_error())
 result={'phase':label,'pid':pid,'modules':mods}
 try:
  owner=u32(h,0x12110f28);pc=u32(h,owner+0x3f0);ps=u32(h,owner+0x434);pt=u32(h,owner+0x3e8);pr=u32(h,owner+0x3ec)
  assert pc<=64 and ps<pc and pr
  pb=u32(h,pr);assert read_exact(h,pb+ps//8,1)[0]&(1<<(ps%8))
  partyid=u32(h,pt+ps*0x10c+0x108)
  world=u32(h,0x14088dc4);entries=slots(h,world,0x2564,0x256c,0x2568,'world')
  matches=[]
  for e in entries:
   raw=read_exact(h,e['pointer'],24);a=struct.unpack('<6I',raw)
   if a[0]==0x1408e4a8 and a[1]==partyid:matches.append((e,a))
  assert len(matches)==1,{'partyid':partyid,'matches':len(matches)}
  e,a=matches[0];actor=e['pointer'];name=read_exact(h,actor+0x4c,0x110).split(b'\0',1)[0].decode('cp1251')
  manager=u32(h,0x14088df8);count=u32(h,manager+0xc);table=u32(h,manager+0x10);assert count<=65536
  ownerpairs=list(struct.iter_unpack('<II',read_exact(h,table,count*8)))
  registry={x['slot']:x['pointer'] for x in direct_bitmap_slots(h,manager,0x18,0x1c,0x20,'item registry')}
  inv=u32(h,0x121109a8);fields={hex(off):u32(h,inv+off) for off in (0x184,0x188,0x18c,0x178,0x17c,0x180,0x1d4)}
  keys={a[3],a[4],fields['0x184'],fields['0x188'],fields['0x18c']};owners={}
  for key in sorted(keys):
   pointers=[p for k,p in ownerpairs if k==key]
   if len(pointers)!=1:owners[str(key)]={'unresolved_pointer_matches':pointers};continue
   items=[]
   for x in direct_bitmap_slots(h,pointers[0],0xc,0x10,0x14,'selected owner'):
    idx=x['pointer'];assert idx in registry
    ptr=registry[idx];raw=read_exact(h,ptr,0xc0);again=read_exact(h,ptr,0xc0);assert raw==again
    items.append({'slot':x['slot'],'index':idx,'pointer':hex(ptr),'kind':struct.unpack_from('<I',raw,8)[0],'reference':struct.unpack_from('<I',raw,0xa8)[0],'amount':struct.unpack_from('<i',raw,0xb0)[0],'flags':struct.unpack_from('<I',raw,0xc)[0],'raw':raw.hex(),'sha256':hashlib.sha256(raw).hexdigest()})
   owners[str(key)]={'pointer':hex(pointers[0]),'items':items}
  result.update(selected_party_slot=ps,selected_party_id=partyid,server_actor_pointer=hex(actor),server_actor_table_slot=e['slot'],server_actor_header=list(a),server_name=name,actor_owner_plus_0c=a[3],actor_owner_plus_10=a[4],inventory_ui_pointer=hex(inv),inventory_ui_fields=fields,owners=owners)
 finally:K.CloseHandle(h)
 out=assert_writable_target(controller.RUN/(label+'.json'));out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 image=controller.driver._grab(hwnd);image.save(assert_writable_target(controller.RUN/'screenshots'/(label+'.png')))
 return result

def capture_inventory(controller,hwnd):
 from PIL import Image,ImageChops,ImageStat
 assert controller.focus(hwnd) and U.GetForegroundWindow()==hwnd
 snapshot(controller,hwnd,'loaded-owners')
 controller.driver._hover(hwnd,35,650,1);time.sleep(.25)
 image=controller.driver._grab(hwnd).convert('RGB')
 reference=Image.open(ROOT/'runs/iteration888-inventory-hover/screenshots/inventory-hud-tooltip-before-click.png').convert('RGB')
 error=ImageStat.Stat(ImageChops.difference(image.crop((0,570,195,630)).convert('L'),reference.crop((0,570,195,630)).convert('L'))).mean[0]
 image.save(assert_writable_target(controller.RUN/'screenshots/inventory-hud.png'))
 assert error<2,{'inventory_HUD_gate_error':error}
 assert U.GetForegroundWindow()==hwnd
 action=controller.driver._move_and_click(hwnd,35,650,hold=.35,steps=6);time.sleep(1)
 first=snapshot(controller,hwnd,'inventory-open');time.sleep(1);control=snapshot(controller,hwnd,'inventory-no-action-control')
 assert first['selected_party_id']==control['selected_party_id'] and first['owners']==control['owners']
 assert_writable_target(controller.RUN/'inventory-control.json').write_text(json.dumps({'status':'CAPTURED_NO_ITEM_ACTIVATION','selected_party_id':first['selected_party_id'],'hud_gate_error':error,'open_input':action,'no_action_owner_equality':True,'eligible_item_candidates':[{'owner':key,**{k:x[k] for k in ('slot','index','kind','reference','amount')}} for key,row in first['owners'].items() for x in row.get('items',[]) if x['kind'] in set(range(18))|{28}],'limits':'Kind-compatible candidates are not admitted equip actions. No item activation or save write.'},indent=2),encoding='utf-8')
