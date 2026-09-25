import ctypes as C, ctypes.wintypes as W, struct, time, collections, json, sys
k=C.WinDLL('kernel32',use_last_error=True); p=C.WinDLL('psapi',use_last_error=True); u=C.WinDLL('user32',use_last_error=True)
PID=int(sys.argv[1]) if len(sys.argv)>1 else 0
if not PID:
    u.EnumWindows.argtypes=[C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM),W.LPARAM]
    u.GetWindowTextLengthW.argtypes=[W.HWND]; u.GetWindowTextW.argtypes=[W.HWND,C.POINTER(W.WCHAR),C.c_int]
    u.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)]
    found=[]
    def cb(hwnd,_):
        n=u.GetWindowTextLengthW(hwnd); b=C.create_unicode_buffer(n+1); u.GetWindowTextW(hwnd,b,n+1); pid=W.DWORD(); u.GetWindowThreadProcessId(hwnd,C.byref(pid))
        if 'GoldenLand' in b.value: found.append((pid.value,b.value))
        return True
    u.EnumWindows(C.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)(cb),0)
    if not found: raise SystemExit('GoldenLand window not found')
    PID,title=found[0]; print(json.dumps({'window_pid':PID,'window_title':title}))
TH32=C.c_void_p(-1).value
class T(C.Structure):
    _fields_=[('size',W.DWORD),('usage',W.DWORD),('tid',W.DWORD),('pid',W.DWORD),('base',C.c_long),('flags',W.DWORD),('pad',W.DWORD)]
k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD]; k.CreateToolhelp32Snapshot.restype=W.HANDLE
k.Thread32First.argtypes=[W.HANDLE,C.POINTER(T)]; k.Thread32Next.argtypes=[W.HANDLE,C.POINTER(T)]
k.OpenThread.argtypes=[W.DWORD,W.BOOL,W.DWORD]; k.OpenThread.restype=W.HANDLE
k.Wow64SuspendThread.argtypes=[W.HANDLE]; k.Wow64SuspendThread.restype=W.DWORD
k.Wow64GetThreadContext.argtypes=[W.HANDLE,C.c_void_p]; k.Wow64GetThreadContext.restype=W.BOOL
k.ResumeThread.argtypes=[W.HANDLE]; k.CloseHandle.argtypes=[W.HANDLE]
mods=[]
ph=k.OpenProcess(0x410,False,PID); arr=(C.c_void_p*1024)(); needed=W.DWORD()
p.EnumProcessModulesEx.argtypes=[W.HANDLE,C.POINTER(C.c_void_p),W.DWORD,C.POINTER(W.DWORD),W.DWORD]; p.EnumProcessModulesEx.restype=W.BOOL
p.GetModuleFileNameExW.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(W.WCHAR),W.DWORD]
if ph and p.EnumProcessModulesEx(ph,arr,C.sizeof(arr),C.byref(needed),3):
    for i in range(needed.value//C.sizeof(C.c_void_p)):
        b=C.create_unicode_buffer(260); p.GetModuleFileNameExW(ph,arr[i],b,260); mods.append({'base':hex(int(arr[i]) & 0xffffffff),'path':b.value})
if ph: k.CloseHandle(ph)
print(json.dumps({'modules':mods}))
threads=[]; h=k.CreateToolhelp32Snapshot(4,0); x=T(); x.size=C.sizeof(T)
if h and k.Thread32First(h,C.byref(x)):
    while True:
        if x.pid==PID: threads.append(x.tid)
        if not k.Thread32Next(h,C.byref(x)): break
k.CloseHandle(h)
counts=collections.Counter(); end=time.time()+float(sys.argv[2] if len(sys.argv)>2 else 3)
while time.time()<end:
    for tid in threads:
        th=k.OpenThread(0x1fffff,False,tid)
        if not th: continue
        try:
            if k.Wow64SuspendThread(th)==0xffffffff: continue
            buf=C.create_string_buffer(716); struct.pack_into('<I',buf,0,0x1003f)
            if k.Wow64GetThreadContext(th,buf): counts[struct.unpack_from('<I',buf,184)[0]]+=1
        finally: k.ResumeThread(th); k.CloseHandle(th)
print(json.dumps({'pid':PID,'threads':threads,'samples':sum(counts.values()),'eip':[{ 'address':hex(a),'count':n} for a,n in counts.most_common(30)]},indent=2))
