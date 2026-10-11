from __future__ import annotations
import concurrent.futures, ctypes as C, importlib.util, json, struct, sys, threading, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).parent;sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('slot1base',ROOT/'runs/iteration671-slot1move/slot1move.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
base.OUT=OUT
original_snapshot=base.input_roots_snapshot
def snapshot():
 from automation.disposable import digest
 import hashlib,os
 roots=base.immutable_input_roots();signatures={}
 for key,root in roots.items():
  paths=[]
  for folder,dirs,files in os.walk(root,followlinks=False):
   for name in dirs+files:
    p=Path(folder)/name
    if getattr(p.lstat(),'st_file_attributes',0)&0x400:raise RuntimeError(f'unexpected reparse point: {p}')
   paths.extend(Path(folder)/name for name in files)
  print('FINGERPRINT',key,len(paths),flush=True)
  with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
   hashes=dict(zip((p.relative_to(root).as_posix() for p in paths),pool.map(digest,paths)))
  h=hashlib.sha256()
  for relative,value in sorted(hashes.items(),key=lambda item:item[0].casefold()):
   h.update(relative.encode('utf-8','surrogatepass')+b'\0'+value.encode('ascii')+b'\n')
  signatures[key]={'file_count':len(hashes),'sha256':h.hexdigest()}
  print('FINGERPRINT_COMPLETE',key,signatures[key],flush=True)
 return {'paths':{key:str(path.resolve()) for key,path in roots.items()},'signatures':signatures}
base.input_roots_snapshot=snapshot
original_click=base.menu._move_and_click
samples=[];stop=threading.Event();errors=[]
def read(handle,address,n):
 b=C.create_string_buffer(n);got=C.c_size_t()
 if not base.k.ReadProcessMemory(handle,C.c_void_p(address),b,n,C.byref(got)) or got.value!=n:raise OSError(C.get_last_error(),f'read {address:#x}: {got.value}/{n}')
 return b.raw
def u32(handle,address):return struct.unpack('<I',read(handle,address,4))[0]
def capture(handle,phase):
 owner=u32(handle,0x12110F28);data=read(handle,owner+0x3D8,0x60)
 get=lambda off:struct.unpack_from('<I',data,off-0x3D8)[0]
 table=get(0x3D8);cap=get(0x3E0);party=get(0x3E8);partycap=get(0x3F0);selection=get(0x434)
 if cap>4096 or partycap>64:raise RuntimeError('native table bound outside declared observation scope')
 bitmap=u32(handle,get(0x3DC));bits=read(handle,bitmap,(cap+7)//8);ptrs=struct.unpack('<'+'I'*cap,read(handle,table,cap*4))
 selected=None
 if selection!=0xFFFFFFFF and selection<partycap:
  pb=u32(handle,get(0x3EC))
  if read(handle,pb+selection//8,1)[0]&(1<<(selection%8)):selected=u32(handle,party+selection*0x10C+0x108)
 entities=[]
 for index,p in enumerate(ptrs):
  if not(bits[index//8]&(1<<(index%8))) or not p:continue
  raw=read(handle,p,0x44);words=struct.unpack('<17I',raw)
  if words[5]&0x3E!=2:continue
  if words[1]!=index or words[0]!=0x12125B28:raise RuntimeError('registered person identity mismatch')
  grid=struct.unpack('<ii',read(handle,p+0x3C0,8));res=u32(handle,p+0xA5C)
  entities.append({'id':index,'object':hex(p),'resource_key':words[2],'resource':read(handle,res+8,260).split(b'\0')[0].decode('cp1251'),'flags':words[5],'position':list(struct.unpack_from('<ii',raw,0x18)),'grid':list(grid),'direction':words[8],'action':words[9],'name':read(handle,p+0x44,260).split(b'\0')[0].decode('cp1251')})
 view=struct.unpack('<4i',read(handle,0x12111360+0x9590,16));viewport=struct.unpack('<4i',read(handle,0x12111360+0x95BC,16))
 return {'t':time.perf_counter(),'phase':phase,'owner':hex(owner),'selected_party_slot':selection,'selected_entity_id':selected,'pending_command':list(struct.unpack('<4i',read(handle,owner+0x424,16))),'cursor_world':list(struct.unpack('<2i',read(handle,owner+0x588,8))),'camera_fields_9590':list(view),'viewport_95bc':list(viewport),'entities':entities}
def click(hwnd,x,y,**kw):
 if (x,y)!=(512,300):return original_click(hwnd,x,y,**kw)
 rows=[r for r in base.process_rows() if r['name'].lower()=='goldenland.exe' and base.norm(r.get('executable_path') or '')==base.norm(str(base.WORK/'game/GoldenLand.exe'))]
 if len(rows)!=1:raise RuntimeError('ambiguous owned process for read-only observation')
 handle=base.k.OpenProcess(0x410,False,rows[0]['pid'])
 if not handle:raise OSError(C.get_last_error(),'read-only OpenProcess')
 phase=['no-command'];thread=None
 try:
  samples.append(capture(handle,phase[0]));(OUT/'samples.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
  def poll():
   try:
    while not stop.is_set():samples.append(capture(handle,phase[0]));time.sleep(.1)
   except Exception as exc:errors.append(repr(exc));stop.set()
  thread=threading.Thread(target=poll,daemon=True);thread.start();time.sleep(4)
  if errors:raise RuntimeError(errors)
  base.capture_frame(hwnd,OUT/'screenshots/before-command.png')
  # Parent must inspect this screenshot before the ground input.
  ready=OUT/'before-command.ready';ready.write_text('ready',encoding='utf-8')
  print('BEFORE_COMMAND_READY',flush=True)
  deadline=time.monotonic()+120
  while not(OUT/'allow-ground-input').exists():
   if time.monotonic()>deadline:raise RuntimeError('visual ground gate not authorized before timeout')
   time.sleep(.2)
  phase[0]='ground-command';gesture=original_click(hwnd,x,y,**kw);phase[0]='after-command';time.sleep(12)
  if errors:raise RuntimeError(errors)
  return gesture
 finally:
  stop.set()
  if thread:thread.join(5)
  base.k.CloseHandle(handle)
  (OUT/'samples.json').write_text(json.dumps({'samples':samples,'errors':errors,'instrumentation':'ReadProcessMemory only; no debugger or process writes'},ensure_ascii=False,indent=2),encoding='utf-8')
base.menu._move_and_click=click
if __name__=='__main__':
 (OUT/'input-before.json').write_text(json.dumps(snapshot(),indent=2),encoding='utf-8')
 raise SystemExit(base.main())
