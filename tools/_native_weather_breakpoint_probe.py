import ctypes as C, ctypes.wintypes as W, sys, time, struct, json, threading, os, traceback
k=C.WinDLL('kernel32', use_last_error=True); u=C.WinDLL('user32', use_last_error=True)
PROCESS_ALL_ACCESS=0x1F0FFF; DEBUG_EVENT_CODE=1; EXC_BREAK=0x80000003; EXC_SINGLE=0x80000004
TARGETS=[0x1200224B,0x1200226C,0x12002270,0x12002640,0x12002358,0x120C5DB0,0x120C5DDA,0x120C5E10,0x120C5E20,0x120C5E33,0x120C5E46,0x12032023,0x12032056,0x120CA070,0x41D504,0x418600,0x426794,0x120318A4,0x12031FAC]
class EV(C.Structure):
    _fields_=[('code',W.DWORD),('pid',W.DWORD),('tid',W.DWORD),('pad',C.c_ubyte*4),('u',C.c_ubyte*160)]
k.DebugActiveProcess.argtypes=[W.DWORD]; k.DebugActiveProcess.restype=W.BOOL
k.DebugActiveProcessStop.argtypes=[W.DWORD]; k.DebugActiveProcessStop.restype=W.BOOL
k.DebugSetProcessKillOnExit.argtypes=[W.BOOL]
k.WaitForDebugEvent.argtypes=[C.POINTER(EV),W.DWORD]; k.WaitForDebugEvent.restype=W.BOOL
k.ContinueDebugEvent.argtypes=[W.DWORD,W.DWORD,W.DWORD]; k.ContinueDebugEvent.restype=W.BOOL
k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD]; k.OpenProcess.restype=W.HANDLE
k.QueryFullProcessImageNameW.argtypes=[W.HANDLE,W.DWORD,C.POINTER(W.WCHAR),C.POINTER(W.DWORD)]; k.QueryFullProcessImageNameW.restype=W.BOOL
k.OpenThread.argtypes=[W.DWORD,W.BOOL,W.DWORD]; k.OpenThread.restype=W.HANDLE
k.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
k.WriteProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
k.FlushInstructionCache.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t]; k.FlushInstructionCache.restype=W.BOOL
k.VirtualProtectEx.argtypes=[W.HANDLE,C.c_void_p,C.c_size_t,W.DWORD,C.POINTER(W.DWORD)]
k.Wow64GetThreadContext.argtypes=[W.HANDLE,C.c_void_p]; k.Wow64GetThreadContext.restype=W.BOOL
k.Wow64SetThreadContext.argtypes=[W.HANDLE,C.c_void_p]; k.Wow64SetThreadContext.restype=W.BOOL
u.EnumWindows.argtypes=[C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM),W.LPARAM]
u.GetWindowTextLengthW.argtypes=[W.HWND]; u.GetWindowTextW.argtypes=[W.HWND,C.POINTER(W.WCHAR),C.c_int]
u.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)]
u.PostMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM]
u.PostMessageW.restype=W.BOOL
u.SetForegroundWindow.argtypes=[W.HWND]; u.SetForegroundWindow.restype=W.BOOL
u.GetForegroundWindow.restype=W.HWND
u.ClientToScreen.argtypes=[W.HWND,C.POINTER(W.POINT)]; u.ClientToScreen.restype=W.BOOL
u.SetCursorPos.argtypes=[W.INT,W.INT]; u.SetCursorPos.restype=W.BOOL
WM_LBUTTONDOWN=0x0201; WM_LBUTTONUP=0x0202; MK_LBUTTON=0x0001

def post_click(hwnd,x,y):
    lp=(y << 16) | (x & 0xffff)
    assert u.PostMessageW(hwnd,WM_LBUTTONDOWN,MK_LBUTTON,lp)
    assert u.PostMessageW(hwnd,WM_LBUTTONUP,0,lp)
def process_image(pid):
    ph=k.OpenProcess(0x1000|0x0010,False,pid)
    if not ph: return ''
    try:
        n=W.DWORD(32768); b=C.create_unicode_buffer(n.value)
        return b.value if k.QueryFullProcessImageNameW(ph,0,b,C.byref(n)) else ''
    finally: k.CloseHandle(ph)

def find_window():
    out=[]
    def cb(hwnd,_):
        n=u.GetWindowTextLengthW(hwnd); b=C.create_unicode_buffer(n+1); u.GetWindowTextW(hwnd,b,n+1)
        if b.value.startswith('GoldenLand'):
            pid=W.DWORD(); u.GetWindowThreadProcessId(hwnd,C.byref(pid))
            image=process_image(pid.value)
            if os.path.basename(image).lower()=='goldenland.exe':
                out.append((int(hwnd),pid.value,b.value,image))
        return True
    u.EnumWindows(C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)(cb),0)
    return out[0] if out else None

def mem_read(ph,addr,n):
    b=C.create_string_buffer(n); got=C.c_size_t(); assert k.ReadProcessMemory(ph,addr,b,n,C.byref(got)); return bytes(b.raw[:got.value])
def mem_write(ph,addr,data):
    b=C.create_string_buffer(data); got=C.c_size_t(); assert k.WriteProcessMemory(ph,addr,b,len(data),C.byref(got)) and got.value==len(data); return got.value
def patch_code(ph,addr,data):
    old=W.DWORD(); assert k.VirtualProtectEx(ph,addr,len(data),0x40,C.byref(old))
    try:
        assert mem_write(ph,addr,data)==len(data)
        assert k.FlushInstructionCache(ph,C.c_void_p(addr),len(data))
    finally:
        assert k.VirtualProtectEx(ph,addr,len(data),old.value,C.byref(W.DWORD()))

def main():
    deadline=time.time()+float(sys.argv[1]) if len(sys.argv)>1 else time.time()+20
    win=None
    while time.time()<deadline and not win: win=find_window(); time.sleep(.05)
    if not win: raise SystemExit('GoldenLand window not found')
    hwnd,pid,title,image=win; ph=k.OpenProcess(PROCESS_ALL_ACCESS,False,pid); assert ph
    assert k.DebugActiveProcess(pid); k.DebugSetProcessKillOnExit(False)
    original={}; hits=[]; pending_rearm={}; restore_failures=[]; focus=[]
    try:
        for addr in TARGETS:
            original[addr]=mem_read(ph,addr,1)
            patch_code(ph,addr,b'\xCC')
            assert mem_read(ph,addr,1)==b'\xCC', hex(addr)
        # Reproduce the verified native flow: main-menu Load, then selected Quick-save confirm.
        def physical_click(x,y):
            before=u.GetForegroundWindow(); u.SetForegroundWindow(hwnd)
            deadline_fg=time.time()+2
            while u.GetForegroundWindow()!=hwnd and time.time()<deadline_fg:
                u.SetForegroundWindow(hwnd); time.sleep(.05)
            ready=int(u.GetForegroundWindow() or 0)
            entry={'before':hex(int(before or 0)),'ready':hex(ready),'target':hex(hwnd),'mode':'physical'}
            if ready==hwnd:
                pt=W.POINT(x,y); assert u.ClientToScreen(hwnd,C.byref(pt)); assert u.SetCursorPos(pt.x,pt.y)
                u.mouse_event(0x0002,0,0,0,0); u.mouse_event(0x0004,0,0,0,0)
            else:
                entry['mode']='postmessage'; post_click(hwnd,x,y)
            time.sleep(.4)
            entry['after']=hex(int(u.GetForegroundWindow() or 0)); focus.append(entry)
        def drive_verified_flow():
            assert u.SetForegroundWindow(hwnd)
            deadline_fg=time.time()+2
            while u.GetForegroundWindow()!=hwnd and time.time()<deadline_fg: time.sleep(.05)
            assert u.GetForegroundWindow()==hwnd
            physical_click(503,56)
            time.sleep(1.0)
            physical_click(626,728)
        # DebugActiveProcess suspends the debuggee until initial attach events are continued.
        for _ in range(20):
            attach_ev=EV()
            if not k.WaitForDebugEvent(C.byref(attach_ev),100): break
            k.ContinueDebugEvent(attach_ev.pid,attach_ev.tid,0x00010002)
        drive_result={'ok':False,'error':None}
        def drive_wrapper():
            try:
                drive_verified_flow(); drive_result['ok']=True
            except Exception as exc:
                drive_result['error']=traceback.format_exc()
        worker=threading.Thread(target=drive_wrapper)
        worker.start()
        while time.time()<deadline:
            ev=EV()
            if not k.WaitForDebugEvent(C.byref(ev),100): continue
            raw=bytes(ev.u); code=int(ev.code); exc_code=struct.unpack_from('<I',raw,0)[0] if code==1 else 0; exc_addr=struct.unpack_from('<I',raw,12)[0] if code==1 else 0
            if code==DEBUG_EVENT_CODE and exc_code==EXC_SINGLE and ev.tid in pending_rearm:
                th=k.OpenThread(0x1FFFFF,False,ev.tid); ctx=C.create_string_buffer(716); struct.pack_into('<I',ctx,0,0x1003F); k.Wow64GetThreadContext(th,ctx)
                addr=pending_rearm.pop(ev.tid); patch_code(ph,addr,b'\xCC')
                struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0] & ~0x100)
                assert k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,0x00010002); continue
            if code==DEBUG_EVENT_CODE and exc_code==EXC_BREAK and exc_addr in TARGETS:
                th=k.OpenThread(0x1FFFFF,False,ev.tid); ctx=C.create_string_buffer(716); struct.pack_into('<I',ctx,0,0x1003F); k.Wow64GetThreadContext(th,ctx)
                eip,edi,ecx,esp=struct.unpack_from('<I',ctx,184)[0],struct.unpack_from('<I',ctx,156)[0],struct.unpack_from('<I',ctx,172)[0],struct.unpack_from('<I',ctx,196)[0]
                event_mask=None; engine_mode=None; state_arg=None; gate_value=None; object_ptr=None; expected_object=None; gate_before=None
                if exc_addr==0x120C5DB0:
                    event_mask=struct.unpack('<I',mem_read(ph,esp+4,4))[0]
                    engine_mode=struct.unpack('<I',mem_read(ph,0x12110954+0x10,4))[0]
                if exc_addr in (0x120318A4,0x12031FAC):
                    state_arg=struct.unpack('<I',mem_read(ph,esp+4,4))[0]
                if exc_addr in (0x1200224B,0x1200226C,0x12002270):
                    object_ptr=edi
                    expected_object=struct.unpack('<I',mem_read(ph,0x12106B98,4))[0]
                    if object_ptr==expected_object:
                        gate_before=struct.unpack('<I',mem_read(ph,object_ptr+0x8C,4))[0]
                if exc_addr==0x1200224B:
                    gate_value=struct.unpack('<I',mem_read(ph,esp+0x14,4))[0]
                hits.append({'target':hex(exc_addr),'pid':pid,'tid':ev.tid,'eip':hex(eip),'edi':hex(edi),'ecx':hex(ecx),'esp':hex(esp),'event_mask':event_mask,'engine_mode':engine_mode,'state_arg':state_arg,'gate_value':gate_value,'object_ptr':object_ptr,'expected_object':expected_object,'gate_before':gate_before,'time':time.time()})
                patch_code(ph,exc_addr,original[exc_addr])
                struct.pack_into('<I',ctx,184,exc_addr)
                struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0] | 0x100)
                pending_rearm[ev.tid]=exc_addr
                assert k.Wow64SetThreadContext(th,ctx)
                k.CloseHandle(th)
                k.ContinueDebugEvent(ev.pid,ev.tid,0x00010002)
                continue
            k.ContinueDebugEvent(ev.pid,ev.tid,0x00010002)
        worker.join(timeout=2)
        print(json.dumps({'pointer_size':C.sizeof(C.c_void_p),'debug_event_size':C.sizeof(EV),'window':hex(hwnd),'pid':pid,'title':title,'image':image,'hits':hits,'input':drive_result,'focus':focus},indent=2))
    finally:
        for addr,data in original.items():
            try:
                patch_code(ph,addr,data)
                assert mem_read(ph,addr,1)==data
            except Exception as exc:
                restore_failures.append(f'{hex(addr)}: {exc!r}')
        try: k.DebugActiveProcessStop(pid)
        except Exception as exc: restore_failures.append(f'DebugActiveProcessStop: {exc!r}')
        k.CloseHandle(ph)
        if restore_failures: raise RuntimeError('cleanup failed: ' + '; '.join(restore_failures))
if __name__=='__main__': main()
