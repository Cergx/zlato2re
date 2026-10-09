import ctypes as C, ctypes.wintypes as W, struct, sys, time, threading, json, hashlib
k=C.WinDLL('kernel32',use_last_error=True); u=C.WinDLL('user32',use_last_error=True)
ALL=0x1F0FFF; EXC=1; BREAK=0x80000003; WX86_BREAK=0x4000001F; BREAKS=(BREAK,WX86_BREAK); SINGLE=0x80000004; WX86_SINGLE=0x4000001E; SINGLE_BREAKS=(SINGLE,WX86_SINGLE); CONT=0x10002; NOT_HANDLED=0x80010001
if '--deferred-action' in sys.argv: TARGETS=(0x40FC78,0x120CA210,0x40FC7E,0x40FC82)
elif '--type7-action' in sys.argv: TARGETS=(0x12045970,0x120459c5,0x120451cc)
elif '--type7-dispatch' in sys.argv: TARGETS=(0x1203f052,0x1203f096,0x120451cc,0x12045970,0x120459c5,0x12021580)
elif '--cursor-type7' in sys.argv: TARGETS=(0x40AD7C,0x40ADD5,0x40ADD8,0x40ADDD,0x40ADDF,0x40ADE5,0x40AE04,0x40AE0A,0x40AE12,0x40AE18,0x120451cc)
elif '--door-dispatch' in sys.argv or '--door-candidates' in sys.argv: TARGETS=(0x1202e1fc,)
elif '--door-postguard' in sys.argv: TARGETS=(0x1202e214,)
elif '--geometry' in sys.argv: TARGETS=(0x120391f0,0x12039244)
elif '--host-provider' in sys.argv: TARGETS=(0x42c098,0x42bd34,0x42c024,0x42be71,0x42c08a,0x42c492)
elif '--provider-consume' in sys.argv: TARGETS=(0x12037a59,0x12037a66,0x12037a6c)
elif '--record-consume' in sys.argv: TARGETS=(0x120371d4,0x120373e2,0x12037724,0x12037a59,0x12037a66,0x12037a6c)
elif '--cursor-only' in sys.argv: TARGETS=(0x40AD7C,0x40ADD5,0x40ADD8,0x40ADDD,0x40ADDF,0x40AE04,0x40AE0A,0x40AE12,0x40AE18)
elif '--single-server' in sys.argv: TARGETS=(0x140312c0,)
elif '--single-client' in sys.argv: TARGETS=(0x120C6130,)
elif '--server-client' in sys.argv: TARGETS=(0x140312c0,0x120C6130)
else: TARGETS=(0x40AD7C,0x40ADD5,0x40ADD8,0x40ADDD,0x40ADDF,0x40AE04,0x40AE0A,0x40AE12,0x40AE18,0x40B004,0x40B057,0x41D828,0x418600,0x426794,0x120C6130,0x140245eb,0x140315f4,0x1405c83c,0x12037b5f,0x12037b85,0x12037d14,0x140312c0,0x4272cf,0x42763d,0x427667,0x427ED4,0x427EFB)
class EV(C.Structure): _fields_=[('code',W.DWORD),('pid',W.DWORD),('tid',W.DWORD),('pad',C.c_ubyte*4),('u',C.c_ubyte*160)]
k.DebugActiveProcess.argtypes=[W.DWORD]; k.DebugActiveProcessStop.argtypes=[W.DWORD]; k.WaitForDebugEvent.argtypes=[C.POINTER(EV),W.DWORD]; k.WaitForDebugEvent.restype=W.BOOL
k.ContinueDebugEvent.argtypes=[W.DWORD,W.DWORD,W.DWORD]; k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD]; k.OpenProcess.restype=W.HANDLE
k.OpenThread.argtypes=[W.DWORD,W.BOOL,W.DWORD]; k.Wow64GetThreadContext.argtypes=[W.HANDLE,C.c_void_p]; k.Wow64SetThreadContext.argtypes=[W.HANDLE,C.c_void_p]
k.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]; k.WriteProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
k.VirtualProtectEx.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t,W.DWORD,C.POINTER(W.DWORD)]; k.FlushInstructionCache.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t]
u.EnumWindows.argtypes=[C.WINFUNCTYPE(C.c_bool,W.HWND,W.LPARAM),W.LPARAM]; u.GetWindowTextLengthW.argtypes=[W.HWND]; u.GetWindowTextW.argtypes=[W.HWND,C.POINTER(W.WCHAR),C.c_int]; u.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)]
k.QueryFullProcessImageNameW.argtypes=[W.HANDLE,W.DWORD,C.POINTER(W.WCHAR),C.POINTER(W.DWORD)]
u.SetForegroundWindow.argtypes=[W.HWND]; u.GetForegroundWindow.restype=W.HWND
u.ClientToScreen.argtypes=[W.HWND,C.POINTER(W.POINT)]; u.SetCursorPos.argtypes=[W.INT,W.INT]
class MI(C.Structure): _fields_=[('dx',W.LONG),('dy',W.LONG),('mouseData',W.DWORD),('dwFlags',W.DWORD),('time',W.DWORD),('extra',C.POINTER(W.ULONG))]
class IN(C.Structure): _fields_=[('type',W.DWORD),('mi',MI)]
u.SendInput.argtypes=[W.UINT,C.POINTER(IN),C.c_int]; u.SendInput.restype=W.UINT
def read(ph,a,n):
 b=C.create_string_buffer(n); got=C.c_size_t(); return bytes(b.raw[:got.value]) if k.ReadProcessMemory(ph,a,b,n,C.byref(got)) else b''
def u32(ph,a):
 b=read(ph,a,4); return int.from_bytes(b,'little') if len(b)==4 else None
def write(ph,a,d):
 b=C.create_string_buffer(d); got=C.c_size_t(); assert k.WriteProcessMemory(ph,a,b,len(d),C.byref(got)) and got.value==len(d)
def patch(ph,a,d):
 old=W.DWORD(); assert k.VirtualProtectEx(ph,a,len(d),0x40,C.byref(old)); write(ph,a,d); k.FlushInstructionCache(ph,C.c_void_p(a),len(d)); k.VirtualProtectEx(ph,a,len(d),old.value,C.byref(W.DWORD()))
def windows():
 out=[]
 def cb(h,_):
  n=u.GetWindowTextLengthW(h); b=C.create_unicode_buffer(n+1); u.GetWindowTextW(h,b,n+1)
  if b.value.startswith('GoldenLand'):
   p=W.DWORD(); u.GetWindowThreadProcessId(h,C.byref(p)); out.append((int(h),p.value,b.value))
  return True
 u.EnumWindows(C.WINFUNCTYPE(C.c_bool,W.HWND,W.LPARAM)(cb),0); return out
class ME(C.Structure):
 _fields_=[('dwSize',W.DWORD),('th32ModuleID',W.DWORD),('th32ProcessID',W.DWORD),('GlblcntUsage',W.DWORD),('ProccntUsage',W.DWORD),('modBaseAddr',C.c_void_p),('modBaseSize',W.DWORD),('hModule',C.c_void_p),('szModule',W.WCHAR*256),('szExePath',W.WCHAR*260)]
k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD]; k.CreateToolhelp32Snapshot.restype=W.HANDLE
k.Module32FirstW.argtypes=[W.HANDLE,C.POINTER(ME)]; k.Module32NextW.argtypes=[W.HANDLE,C.POINTER(ME)]
def client_identity(pid, include_host=False):
 snap=k.CreateToolhelp32Snapshot(0x8|0x10,pid); assert snap not in (0,None,C.c_void_p(-1).value)
 try:
  m=ME(); m.dwSize=C.sizeof(m); rows=[]; ok=k.Module32FirstW(snap,C.byref(m))
  while ok:
   rows.append((m.szModule,m.szExePath,int(m.modBaseAddr or 0),int(m.modBaseSize))); ok=k.Module32NextW(snap,C.byref(m))
 finally: k.CloseHandle(snap)
 row=next((r for r in rows if r[0].lower()=='client.dll'),None); assert row, rows
 name,path,base,size=row
 h=hashlib.sha256(open(path,'rb').read()).hexdigest().lower()
 expected='fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16'
 assert h==expected,(path,h,expected)
 result={'module':name,'path':path,'base':hex(base),'size':size,'sha256':h,'rva_base':'0x12000000'}
 if include_host:
  host=next((r for r in rows if r[0].lower()=='goldenland.exe'),None); assert host, rows
  host_name,host_path,host_base,host_size=host
  import pathlib
  sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
  from automation.host_paths import resolve_host_path
  expected_host=resolve_host_path('runtime_game_executable',must_exist=True)
  source_host=resolve_host_path('authoritative_zlato2',must_exist=True)/'GoldenLand.exe'
  host_hash=hashlib.sha256(pathlib.Path(host_path).read_bytes()).hexdigest().lower()
  source_hash=hashlib.sha256(source_host.read_bytes()).hexdigest().lower()
  assert pathlib.Path(host_path).resolve()==expected_host.resolve(),(host_path,str(expected_host))
  assert host_hash==source_hash,(host_hash,source_hash)
  assert host_base==0x400000 and host_size==581632,(hex(host_base),host_size)
  result['host_module']={'name':host_name,'path':host_path,'base':hex(host_base),'size_of_image':host_size,'file_size':source_host.stat().st_size,'sha256':host_hash}
 return result
def physical_hover(h,x,y):
 assert u.SetForegroundWindow(h)
 end=time.time()+2
 while int(u.GetForegroundWindow() or 0)!=h and time.time()<end: time.sleep(.05)
 assert int(u.GetForegroundWindow() or 0)==h
 pt=W.POINT(x,y); assert u.ClientToScreen(h,C.byref(pt)); assert u.SetCursorPos(pt.x,pt.y)
def physical_click(h,x,y):
 physical_hover(h,x,y)
 for flags in (2,4):
  event=IN(0,MI(0,0,0,flags,0,None)); assert u.SendInput(1,C.byref(event),C.sizeof(IN))==1
def main():
 end=time.time()+float(sys.argv[1]) if len(sys.argv)>1 else time.time()+45; win=None; requested_pid=next((int(a) for a in sys.argv[2:] if a.isdigit()),0); no_drive='--no-drive' in sys.argv; hover=next((tuple(map(int,a.split('=')[1].split(','))) for a in sys.argv if a.startswith('--hover=')),None); collect_candidates='--door-candidates' in sys.argv; deferred='--deferred-action' in sys.argv
 if requested_pid:
  win=(0,requested_pid,'pid-only')
 else:
  while time.time()<end and not win: win=(windows() or [None])[0]; time.sleep(.1)
 if not win: raise SystemExit('GoldenLand window not found')
 hwnd,pid,title=win
 identity=None; targets=tuple(TARGETS)
 if '--door-dispatch' in sys.argv or '--door-candidates' in sys.argv or '--door-postguard' in sys.argv or '--geometry' in sys.argv or deferred:
  identity=client_identity(pid,include_host=deferred)
  base=int(identity['base'],16)
  if deferred: assert base==0x12000000,identity
  else: targets=tuple(base+(a-0x12000000) for a in targets)
 door_target=targets[0] if ('--door-dispatch' in sys.argv or '--door-candidates' in sys.argv) else None
 geometry_targets=set(targets) if '--geometry' in sys.argv else set()
 module_base=int(identity['base'],16) if identity else None
 expected_caller=module_base+0x2e1c2 if module_base else None
 ph=None; original={}; restore_status=[]
 try:
  ph=k.OpenProcess(ALL,False,pid); assert ph and k.DebugActiveProcess(pid)
  process_path_buf=C.create_unicode_buffer(1024); process_path_len=W.DWORD(1024); assert k.QueryFullProcessImageNameW(ph,0,process_path_buf,C.byref(process_path_len)); process_path=process_path_buf.value
  if deferred:
   from pathlib import Path
   from automation.host_paths import resolve_host_path
   expected_runtime=resolve_host_path('runtime_game_executable',must_exist=True)
   assert Path(process_path).resolve()==expected_runtime.resolve(),(process_path,str(expected_runtime))
  original={a:read(ph,a,1) for a in targets}; assert all(len(v)==1 for v in original.values()),{hex(a):len(v) for a,v in original.items()}; hits=[]; candidate_map={}; pending={}; server_records=[]; client_descriptors=[]; host_provider_samples=[]; event_counts={}; exception_counts={}; exception_addresses={}; raw_target_counts={}; context_failures={}; type7_mode_counts={}; type7_vtable_counts={}; type7_vtable_matches=0; type7_read_failures=0; type7_samples=[]; exception_address_samples=[]; arm_status={}; drive_status={'started':False,'completed':False,'error':None}; stop_reason='timeout'
  expected_prefixes={0x40FC78:bytes.fromhex('ff154cd84600'),0x120CA210:bytes.fromhex('5783ec0c'),0x40FC7E:bytes.fromhex('8b06'),0x40FC82:bytes.fromhex('ff500c')}
  if deferred:
   for a,prefix in expected_prefixes.items(): assert read(ph,a,len(prefix))==prefix,(hex(a),read(ph,a,len(prefix)).hex(),prefix.hex())
  for a in targets:
   patch(ph,a,b'\xcc'); armed=read(ph,a,1); assert armed==b'\xcc',(hex(a),armed.hex()); arm_status[hex(a)]={'original':original[a].hex(),'armed':armed.hex(),'verified':True}
  def drive():
   drive_status['started']=True
   try:
    if hwnd or requested_pid:
     drive_status['startup_wait_seconds']=60
     time.sleep(60)
     fresh=[w for w in windows() if w[1]==pid]
     assert fresh,('GoldenLand window disappeared',pid)
     click_hwnd=fresh[0][0]
     drive_status['drive_window']=hex(click_hwnd)
     if hover:
      drive_status['mode']='hover'
      drive_status['hover_client_point']=list(hover)
      physical_hover(click_hwnd,*hover)
      time.sleep(8)
     else:
      physical_click(click_hwnd,760,145)
      time.sleep(2)
      fresh=[w for w in windows() if w[1]==pid]
      assert fresh,('GoldenLand window disappeared before confirm',pid)
      click_hwnd=fresh[0][0]; drive_status['confirm_window']=hex(click_hwnd)
      physical_click(click_hwnd,855,724)
     drive_status['completed']=True
   except Exception as e:
    drive_status['error']=repr(e)
  if not no_drive: threading.Thread(target=drive,daemon=True).start()
  else: drive_status['mode']='attach-only'
  while time.time()<end:
   ev=EV()
   if not k.WaitForDebugEvent(C.byref(ev),100): continue
   raw=bytes(ev.u); code=int(ev.code); event_counts[str(code)]=event_counts.get(str(code),0)+1; ex=struct.unpack_from('<I',raw,0)[0] if code==EXC else 0; addr32=struct.unpack_from('<I',raw,12)[0] if code==EXC else 0; addr64=struct.unpack_from('<Q',raw,16)[0] & 0xffffffff if code==EXC else 0; address_source='addr64_low32' if addr64 in targets else ('addr32' if addr32 in targets else 'none'); addr=addr64 if address_source=='addr64_low32' else (addr32 if address_source=='addr32' else None)
   if code==EXC:
    exception_counts[hex(ex)]=exception_counts.get(hex(ex),0)+1
    key=hex(addr) if addr is not None else 'unmatched'; exception_addresses[key]=exception_addresses.get(key,0)+1
    if len(exception_address_samples)<16: exception_address_samples.append({'addr32':hex(addr32),'addr64_low32':hex(addr64),'selected':hex(addr) if addr is not None else None,'address_source':address_source})
    if addr is not None: raw_target_counts[hex(addr)]=raw_target_counts.get(hex(addr),0)+1
   if code==EXC and ex in SINGLE_BREAKS and ev.tid in pending:
    th=k.OpenThread(0x1FFFFF,False,ev.tid); ctx=C.create_string_buffer(716); struct.pack_into('<I',ctx,0,0x1003F); k.Wow64GetThreadContext(th,ctx); a=pending.pop(ev.tid)
    if deferred and a==0x40FC82:
     patch(ph,a,original[a]); struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]&~0x100); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); stop_reason='candidate_vcall_stepped'; break
    patch(ph,a,b'\xcc'); struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]&~0x100); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
   if code==EXC and ex in BREAKS and ev.pid==pid and addr is not None and addr in targets:
    th=k.OpenThread(0x1FFFFF,False,ev.tid); ctx=C.create_string_buffer(716); struct.pack_into('<I',ctx,0,0x1003F); got=bool(k.Wow64GetThreadContext(th,ctx))
    if not got:
     context_failures[hex(addr)]=context_failures.get(hex(addr),0)+1
     k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
    esp,ebp,edi,esi,ebx,ecx,eax=struct.unpack_from('<IIIIIII',ctx,196)[0],struct.unpack_from('<I',ctx,180)[0],struct.unpack_from('<I',ctx,156)[0],struct.unpack_from('<I',ctx,160)[0],struct.unpack_from('<I',ctx,164)[0],struct.unpack_from('<I',ctx,172)[0],struct.unpack_from('<I',ctx,176)[0]
    entry={'ordinal':len(hits)+1,'event_pid':ev.pid,'target':hex(addr),'eip':hex(addr),'client_rva':hex(addr-module_base) if module_base and addr>=module_base else None,'module':'Client.dll' if module_base and addr>=module_base else ('GoldenLand.exe' if deferred else None),'esp':hex(esp),'ebp':hex(ebp),'edi':hex(edi),'esi':hex(esi),'ebx':hex(ebx),'ecx':hex(ecx),'eax':hex(eax),'tid':ev.tid,'time':time.time(),'context_valid':got,'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x24,4)]}
    if deferred:
     entry['deferred_action_trace']=True
     if addr in (0x40FC78,0x40FC7E,0x40FC82):
      vptr=u32(ph,esi) if esi else None
      entry.update({'host_receiver':hex(esi),'receiver_vptr':hex(vptr) if vptr is not None else None})
      if addr==0x40FC78:
       entry.update({'client_api_callback_target':hex(u32(ph,0x46D84C)) if u32(ph,0x46D84C) is not None else None,'client_context_api_slot':hex(u32(ph,0x46D858)) if u32(ph,0x46D858) is not None else None,'callback_argument':hex(u32(ph,esp)) if u32(ph,esp) is not None else None})
      elif addr==0x40FC7E:
       entry.update({'post_callback_return_address':hex(u32(ph,esp)) if u32(ph,esp) is not None else None,'receiver_vptr_slot_0c':hex(u32(ph,vptr+0xc)) if vptr is not None and u32(ph,vptr+0xc) is not None else None})
      else:
       target=u32(ph,eax+0xc) if eax else None
       entry.update({'post_callback_virtual_call_vptr':hex(eax),'post_callback_virtual_call_target':hex(target) if target is not None else None})
     elif addr==0x120CA210:
      context=u32(ph,0x12110F28); context_vptr=u32(ph,context) if context else None
      entry.update({'client_context_global':'0x12110f28','client_context':hex(context) if context is not None else None,'client_context_vptr':hex(context_vptr) if context_vptr is not None else None,'host_context_api_slot':hex(u32(ph,0x46D858)) if u32(ph,0x46D858) is not None else None,'callback_return_address':hex(u32(ph,esp)) if u32(ph,esp) is not None else None,'callback_argument':hex(u32(ph,esp+4)) if u32(ph,esp+4) is not None else None,'queue_fields':{hex(o):hex(u32(ph,context+o)) if context and u32(ph,context+o) is not None else None for o in (0x424,0x428,0x42c,0x430)}})
    elif addr in (0x42c098,0x42bd34,0x42c024,0x42be71,0x42c08a,0x42c492):
     provider=ecx if addr in (0x42c098,0x42bd34,0x42c024) else int.from_bytes(read(ph,0x46c1e8,4),'little')
     entry.update({'host_provider_trace':True,'provider_object':hex(provider),'provider_vptr':hex(int.from_bytes(read(ph,provider,4),'little')) if provider else None,'provider_plus4':hex(int.from_bytes(read(ph,provider+4,4),'little')) if provider else None,'provider_plus8':hex(int.from_bytes(read(ph,provider+8,4),'little')) if provider else None,'provider_plus18':hex(int.from_bytes(read(ph,provider+0x18,4),'little')) if provider else None,'provider_plus50':hex(int.from_bytes(read(ph,provider+0x50,4),'little')) if provider else None,'global_46c1e8':hex(int.from_bytes(read(ph,0x46c1e8,4),'little')),'context_plus98':hex(int.from_bytes(read(ph,0x46c298,4),'little')),'stack_args':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in (4,8)] if addr in (0x42bd34,0x42c024) else [],'post_call_state':addr in (0x42be71,0x42c08a)})
     host_provider_samples.append(entry.copy())
    elif addr in (0x120371d4,0x120373e2,0x12037724,0x12037a59,0x12037a66,0x12037a6c):
     client=ecx if addr==0x120371d4 else (ebx if addr in (0x12037a59,0x12037a66,0x12037a6c) else (edi if addr==0x120373e2 else ebp))
     provider=int.from_bytes(read(ph,client+0xa5c,4),'little') if client else 0
     index=int.from_bytes(read(ph,client+0x24,4),'little') if client else 0
     inferred_record=int.from_bytes(read(ph,provider+0x190+index*4,4),'little') if provider and index<0x10000 else 0
     direct_record=int.from_bytes(read(ph,client+0x2b4,4),'little') if client else 0
     record=eax if addr in (0x12037a66,0x12037a6c) else direct_record
     entry.update({'client_record_consume':True,'client_object':hex(client),'provider_container':hex(provider),'selection_index':hex(index),'selected_record':hex(record),'selected_record_eax':hex(eax) if addr in (0x12037a66,0x12037a6c) else None,'provider_selected_record':hex(inferred_record) if inferred_record else None,'direct_client_record':hex(direct_record) if direct_record else None,'record_pointer_match':(inferred_record==direct_record) if inferred_record and direct_record else None,'record_fields_u16':{hex(o):hex(int.from_bytes(read(ph,record+o,2),'little')) for o in (0x02,0x04,0x06,0x10,0x12,0x18,0x1a,0x1c,0x1e)} if record else {},'record_fields_u32':{hex(o):hex(int.from_bytes(read(ph,record+o,4),'little')) for o in (0x00,0x14,0x24,0x28)} if record else {},'record_raw_20':read(ph,record+0x20,4).hex() if record else None,'record_table_primary':hex(int.from_bytes(read(ph,record+0x14,4),'little')) if record else None,'record_table_secondary':hex(int.from_bytes(read(ph,record+0x20,4),'little')) if record else None,'provider_container_fields':{hex(o):hex(int.from_bytes(read(ph,provider+o,4),'little')) for o in (0x190,0x220,0x244)} if provider else {}})
    elif addr==0x120C6130:
     desc=int.from_bytes(read(ph,esp+4,4),'little'); rawdesc=read(ph,desc,0x108); vals=[int.from_bytes(rawdesc[o:o+4],'little') for o in range(0,0x3c,4)] if len(rawdesc)>=0x3c else []
     entry.update({'descriptor':hex(desc),'descriptor_dwords':[hex(v) for v in vals],'ef_door':bool(len(vals)>4 and vals[4]&0x3e==0x20)})
     if entry['ef_door']: client_descriptors.append({'pointer':desc,'bytes':rawdesc,'length':len(rawdesc),'sha256':__import__('hashlib').sha256(rawdesc).hexdigest() if len(rawdesc)==0x108 else None})
    elif addr==0x140315f4:
     entry.update({'server_doors_handler':True,'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x20,4)]})
    elif addr==0x1405c83c:
     entry.update({'server_door_factory':True,'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x20,4)]})
    elif addr==0x1203e6e4:
     packet=int.from_bytes(read(ph,esp+4,4),'little'); entry.update({'gui_event_processor':True,'packet':hex(packet),'packet_bytes':read(ph,packet,0x14).hex() if packet else ''})
    elif addr in (0x1203e739,0x1203e78d,0x1203e7b0):
     obj=eax; entry.update({'gui_resolved_object':hex(obj),'gui_object_c0':hex(int.from_bytes(read(ph,obj+0xc0,4),'little')) if obj else None,'gui_object_c4':hex(int.from_bytes(read(ph,obj+0xc4,4),'little')) if obj else None})
    elif addr==0x1203f8a1:
     entry.update({'gui_update_to_processor':True,'client_object':hex(ecx),'processor_arg':hex(int.from_bytes(read(ph,esp+4,4),'little'))})
    elif addr==0x1203fbd4:
     entry.update({'gui_object_lookup':True,'lookup_key':hex(int.from_bytes(read(ph,esp+4,4),'little'))})
    elif addr==0x140245eb:
     ebp=struct.unpack_from('<I',ctx,180)[0]; obj=int.from_bytes(read(ph,ebp-0x14,4),'little'); payload=read(ph,obj+0x48,0x108)
     entry.update({'server_object':hex(obj),'server_payload_pointer':hex(obj+0x48),'server_payload_length':len(payload),'server_payload_sha256':__import__('hashlib').sha256(payload).hexdigest() if len(payload)==0x108 else None})
     server_records.append({'pointer':obj+0x48,'bytes':payload,'length':len(payload),'sha256':__import__('hashlib').sha256(payload).hexdigest() if len(payload)==0x108 else None})
    elif addr==0x140312c0:
     tok=int.from_bytes(read(ph,esp+4,4),'little'); rawtok=read(ph,tok,0x80)
     entry.update({'section_dispatch':True,'section_token_pointer':hex(tok),'section_token_bytes':rawtok.hex(),'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x20,4)]})
    elif addr==0x4272cf:
     entry.update({'level_loader_key_push':True,'loader_entry_scope':'address_only'})
    elif addr==0x42763d:
     entry.update({'level_loader_record_iteration':True,'loader_locals':{'ebp_minus_4':hex(int.from_bytes(read(ph,ebp-4,4),'little')),'ebp_minus_8':hex(int.from_bytes(read(ph,ebp-8,4),'little')),'ebp_minus_c':hex(int.from_bytes(read(ph,ebp-0xc,4),'little'))}})
    elif addr==0x12021580:
     entry.update({'type7_post_gate_action':True,'action_return':hex(int.from_bytes(read(ph,esp,4),'little')),'action_child':hex(ecx),'action_args':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x14,4)]})
    elif addr==0x120459c5:
     entry.update({'mode53_action_callsite':True,'receiver':hex(ebx),'receiver_mode':hex(int.from_bytes(read(ph,ebx+0xa8,4),'little')),'receiver_child_d8':hex(int.from_bytes(read(ph,ebx+0xd8,4),'little')),'action_args':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x14,4)]})
    elif addr==0x12045970:
     entry.update({'mode53_entry':True,'receiver':hex(ecx),'receiver_vptr':hex(int.from_bytes(read(ph,ecx,4),'little')),'receiver_selector_a0':hex(int.from_bytes(read(ph,ecx+0xa0,4),'little')),'receiver_mode_a8':hex(int.from_bytes(read(ph,ecx+0xa8,4),'little')),'receiver_child_d8':hex(int.from_bytes(read(ph,ecx+0xd8,4),'little')),'receiver_fields':{hex(o):hex(int.from_bytes(read(ph,ecx+o,4),'little')) for o in (0x1c,0x20,0xb0,0xb4,0xc4,0xd8)}})
    elif addr in (0x1203f052,0x1203f096):
     entry.update({'type7_caller':True,'caller_receiver':hex(ecx),'caller_vptr':hex(int.from_bytes(read(ph,ecx,4),'little')),'caller_selector_a0':hex(int.from_bytes(read(ph,ecx+0xa0,4),'little')),'caller_mode_a8':hex(int.from_bytes(read(ph,ecx+0xa8,4),'little')),'caller_child_c4':hex(int.from_bytes(read(ph,ecx+0xc4,4),'little')),'caller_stack_return':hex(int.from_bytes(read(ph,esp,4),'little'))})
    elif addr==0x120451CC:
     vptr_raw=read(ph,ecx,4); selector_raw=read(ph,ecx+0xa0,4); mode_raw=read(ph,ecx+0xa8,4)
     if len(vptr_raw)!=4 or len(selector_raw)!=4 or len(mode_raw)!=4:
      type7_read_failures+=1
     else:
      vptr=int.from_bytes(vptr_raw,'little'); selector=int.from_bytes(selector_raw,'little'); mode=int.from_bytes(mode_raw,'little')
      type7_vtable_counts[hex(vptr)]=type7_vtable_counts.get(hex(vptr),0)+1
      type7_mode_counts[hex(mode)]=type7_mode_counts.get(hex(mode),0)+1
      if vptr==0x12126AE0:
       type7_vtable_matches+=1
       if len(type7_samples)<32: type7_samples.append({'receiver':hex(ecx),'vptr':hex(vptr),'type7_vtable_match':True,'+0xa0':hex(selector),'+0xa8':hex(mode),'+0xc4':hex(int.from_bytes(read(ph,ecx+0xc4,4),'little')),'coords':{'x':hex(int.from_bytes(read(ph,ecx+0x1c,4),'little')),'y':hex(int.from_bytes(read(ph,ecx+0x20,4),'little'))}})
     entry.update({'client_type7_dispatch':True,'receiver_vptr':hex(int.from_bytes(vptr_raw,'little')) if len(vptr_raw)==4 else None,'type7_vtable_match':len(vptr_raw)==4 and int.from_bytes(vptr_raw,'little')==0x12126AE0,'receiver_fields':{hex(o):hex(int.from_bytes(read(ph,ecx+o,4),'little')) for o in (0x1c,0x20,0xa0,0xa8,0xb0,0xb4,0xc4)},'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x20,4)]})
    elif addr==0x12047A6C:
     entry.update({'client_rectangle_test':True,'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x28,4)]})
    elif door_target is not None and addr==door_target:
     ebp_at_entry=ebp
     embedded_bytes=read(ph,esp+4,4)
     embedded=int.from_bytes(embedded_bytes,'little') if len(embedded_bytes)==4 else 0
     embedded_readable=len(embedded_bytes)==4
     drawable=embedded-0x3bc if embedded_readable and embedded>=0x3bc else 0
     try:
      raw_kind_bytes=read(ph,drawable+0x14,4) if drawable else b''
      raw_kind=int.from_bytes(raw_kind_bytes,'little') if len(raw_kind_bytes)==4 else None
      drawable_readable=len(raw_kind_bytes)==4
     except:
      raw_kind=None; drawable_readable=False
     entry.update({'door_dispatch_entry':True,'ebp_at_entry':hex(ebp_at_entry),'embedded_record':hex(embedded),'embedded_record_readable':embedded_readable,'derived_drawable':hex(drawable),'derived_drawable_readable':drawable_readable,'raw_kind':hex(raw_kind) if raw_kind is not None else None,'masked_kind':hex(raw_kind&0x3e) if raw_kind is not None else None,'kind20_candidate':bool(embedded_readable and drawable_readable and raw_kind is not None and (raw_kind&0x3e)==0x20),'flags_3bc':hex(int.from_bytes(read(ph,embedded,4),'little')) if embedded_readable else None,'field_3c8':hex(int.from_bytes(read(ph,embedded+0xc,4),'little')) if embedded_readable else None,'caller_return':hex(int.from_bytes(read(ph,esp,4),'little')),'caller_rva':hex(int.from_bytes(read(ph,esp,4),'little')-module_base) if module_base else None,'dispatch_stack_args':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x14,4)]})
     entry.update({'field_3cc':hex(int.from_bytes(read(ph,embedded+0x10,4),'little')) if embedded_readable else None,'field_3d0':hex(int.from_bytes(read(ph,embedded+0x14,4),'little')) if embedded_readable else None})
    elif addr in geometry_targets:
     obj=ecx
     entry.update({'geometry_method':hex(addr),'caller_return':hex(int.from_bytes(read(ph,esp,4),'little')),'object':hex(obj),'object_vptr':hex(int.from_bytes(read(ph,obj,4),'little')) if obj else None,'object_fields':{hex(o):hex(int.from_bytes(read(ph,obj+o,4),'little')) for o in (0x184,0x188,0x18c,0x190,0x1a4,0x1a8)} if obj else {},'stack_args':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x14,4)]})
    elif addr==0x40AE04:
     ptr=int.from_bytes(read(ph,esp,4),'little')
     entry.update({'cursor_api_callsite':'GetCursorPos_pre','point_pointer':hex(ptr),'point_before':read(ph,ptr,8).hex() if ptr else ''})
    elif addr==0x40AE12:
     hwnd_arg=int.from_bytes(read(ph,esp,4),'little'); ptr=int.from_bytes(read(ph,esp+4,4),'little')
     entry.update({'cursor_api_callsite':'ScreenToClient_pre','hwnd_arg':hex(hwnd_arg),'point_pointer':hex(ptr),'point_screen_pre_convert':read(ph,ptr,8).hex() if ptr else ''})
    elif addr==0x40AE18:
     entry.update({'cursor_api_post_screen_to_client':True,'point_after_convert':read(ph,ebx+0xf94,8).hex() if ebx else ''})
    elif addr==0x40AD7C:
     entry.update({'input_poll_entry':True,'edi_field_f64':hex(int.from_bytes(read(ph,ebx+0xf64,4),'little')) if ebx else None,'cursor_fields_f94_f98_f5c_f60':read(ph,ebx+0xf94,0x10).hex() if ebx else ''})
    elif addr==0x40ADD8:
     entry.update({'input_poll_result_store_pre':True,'device_result_eax':hex(eax),'global_454804_before_store':hex(int.from_bytes(read(ph,0x454804,4),'little'))})
    elif addr==0x40ADDD:
     entry.update({'input_poll_result_stored':True,'device_result_eax':hex(eax),'global_454804_after_store':hex(int.from_bytes(read(ph,0x454804,4),'little'))})
    elif addr in (0x40ADD5,0x40ADDF,0x40ADE5):
     entry.update({'input_gate_branch':True,'global_454804':hex(int.from_bytes(read(ph,0x454804,4),'little')),'ebx_fields':read(ph,ebx+0xf58,0xa0).hex() if ebx else ''})
    elif addr in (0x40B004,0x40B057):
     entry.update({'cursor_coordinate_branch':True,'stack_dwords':[hex(int.from_bytes(read(ph,esp+o,4),'little')) for o in range(4,0x30,4)]})
    elif addr==0x427667:
     rec=ebp-0x664
     entry.update({'level_loader_record_copy':True,'record_source':hex(rec),'record_source_bytes':read(ph,rec,0x20).hex(),'destination_region_base_candidate':hex(ecx+0x24154),'record_stride':'0x630','index_state_candidates':{'ebp_minus_4':hex(int.from_bytes(read(ph,ebp-4,4),'little')),'ebp_minus_8':hex(int.from_bytes(read(ph,ebp-8,4),'little')),'ebp_minus_c':hex(int.from_bytes(read(ph,ebp-0xc,4),'little'))}})
    elif '--door-postguard' in sys.argv and addr==targets[0]:
     entry.update({'door_postguard':True,'postguard_rva':'0x2e214','caller_return':hex(int.from_bytes(read(ph,esp,4),'little')),'embedded_record_from_caller':hex(int.from_bytes(read(ph,esp+8,4),'little'))})
    else: entry.update({'door_index':int.from_bytes(read(ph,esp+4,4),'little'),'door_index_raw':read(ph,esp+4,4).hex()})
    if collect_candidates and door_target is not None and addr==door_target and entry.get('kind20_candidate'):
     key=entry['derived_drawable']; item=candidate_map.get(key)
     if item is None: item=entry.copy(); item['hit_count']=0; item['caller_returns']=[]; item['state_changes']=[]; item['last_sample']=None; candidate_map[key]=item
     item['hit_count']+=1
     if entry.get('caller_return') not in item['caller_returns']: item['caller_returns'].append(entry.get('caller_return'))
     sample={'time':entry['time'],'field_3bc':entry.get('flags_3bc'),'field_3c8':entry.get('field_3c8'),'field_3cc':entry.get('field_3cc'),'field_3d0':entry.get('field_3d0'),'raw_kind':entry.get('raw_kind'),'masked_kind':entry.get('masked_kind')}
     previous=item['last_sample']
     state_key=('field_3bc','field_3c8','field_3cc','field_3d0')
     if previous is None or tuple(sample.get(k) for k in state_key) != tuple(previous.get(k) for k in state_key): item['state_changes'].append(sample)
     item['last_sample']=sample
     if len(candidate_map)>=20:
      struct.pack_into('<I',ctx,184,addr); k.Wow64SetThreadContext(th,ctx); patch(ph,addr,original[addr]); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); print(json.dumps({'stop_on_unique_candidates':20,'process_path':process_path,'client_module':identity,'targets':[hex(a) for a in targets],'arm_status':arm_status,'window':hex(hwnd),'pid':pid,'title':title,'unique_candidates':list(candidate_map.values()),'drive_status':drive_status},indent=2)); return
    if deferred:
     if not any(item['target']==entry['target'] for item in hits): hits.append(entry)
    elif not collect_candidates: hits.append(entry)
    elif entry.get('kind20_candidate') and entry['derived_drawable'] not in {x.get('derived_drawable') for x in hits}: hits.append(entry)
    if not collect_candidates and door_target is not None and addr==door_target and int.from_bytes(read(ph,esp,4),'little')==expected_caller and entry.get('kind20_candidate'):
     struct.pack_into('<I',ctx,184,addr); k.Wow64SetThreadContext(th,ctx); patch(ph,addr,original[addr]); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); print(json.dumps({'stop_on_target':hex(addr),'process_path':process_path,'client_module':identity,'targets':[hex(a) for a in targets],'arm_status':arm_status,'expected_caller':hex(expected_caller),'window':hex(hwnd),'pid':pid,'title':title,'entry':entry,'drive_status':drive_status,'exception_address_samples':exception_address_samples},indent=2)); return
    if addr==0x427667:
     restored=struct.pack_into('<I',ctx,184,addr) is None and bool(k.Wow64SetThreadContext(th,ctx)); k.CloseHandle(th); patch(ph,addr,original[addr]); print(json.dumps({'stop_on_target':hex(addr),'context_set':restored,'window':hex(hwnd),'pid':pid,'title':title,'entry':entry,'drive_status':drive_status,'exception_address_samples':exception_address_samples},indent=2)); return
    patch(ph,addr,original[addr]); struct.pack_into('<I',ctx,184,addr); pending[ev.tid]=addr; struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]|0x100); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
   k.ContinueDebugEvent(ev.pid,ev.tid,NOT_HANDLED if code==EXC and ex not in BREAKS and ex not in SINGLE_BREAKS else CONT)
  matches=[{'server_pointer':hex(r['pointer']),'client_pointer':hex(c['pointer']),'server_length':r['length'],'client_length':c['length'],'server_sha256':r['sha256'],'client_sha256':c['sha256'],'byte_equal':r['length']==0x108 and c['length']==0x108 and r['bytes']==c['bytes']} for r in server_records for c in client_descriptors]
  print(json.dumps({'window':hex(hwnd),'pid':pid,'title':title,'process_path':process_path,'client_module':identity,'targets':[hex(a) for a in targets],'arm_status':arm_status,'drive_status':drive_status,'event_counts':event_counts,'exception_counts':exception_counts,'exception_addresses':exception_addresses,'raw_target_counts':raw_target_counts,'context_failures':context_failures,'type7_vtable_counts':type7_vtable_counts,'type7_vtable_matches':type7_vtable_matches,'type7_mode_counts':type7_mode_counts,'type7_read_failures':type7_read_failures,'type7_samples':type7_samples,'host_provider_samples':host_provider_samples,'exception_address_samples':exception_address_samples,'hits':hits,'unique_candidates':list(candidate_map.values()),'server_client_matches':matches,'stop_reason':stop_reason},indent=2))
 finally:
  for a,d in original.items():
   try:
    patch(ph,a,d); restored=read(ph,a,len(d)); restore_status.append({'target':hex(a),'original':d.hex(),'restored':restored.hex(),'matches':restored==d})
   except Exception as e:
    restore_status.append({'target':hex(a),'original':d.hex(),'error':repr(e),'matches':False})
  try: k.DebugActiveProcessStop(pid)
  except: pass
  print(json.dumps({'cleanup':True,'restore_status':restore_status,'process_path':locals().get('process_path'),'pid':pid},indent=2))
  if ph: k.CloseHandle(ph)
if __name__=='__main__': main()
