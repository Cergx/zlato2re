import ctypes as C, ctypes.wintypes as W, json, os, struct, sys, time, threading
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def configured_path(key):
    return subprocess.check_output(
        ["python", "-m", "automation.host_paths", "--get", key],
        cwd=ROOT, text=True,
    ).strip()
k=C.WinDLL('kernel32',use_last_error=True)
DEBUG_PROCESS=1; DBG_CONTINUE=0x10002; CREATE_PROCESS=3; EXIT_PROCESS=5; LOAD_DLL=6
class SI(C.Structure):
    _fields_=[('cb',W.DWORD),('reserved',W.LPWSTR),('desktop',W.LPWSTR),('title',W.LPWSTR),('x',W.DWORD),('y',W.DWORD),('xsize',W.DWORD),('ysize',W.DWORD),('xcount',W.DWORD),('ycount',W.DWORD),('fill',W.DWORD),('flags',W.DWORD),('show',W.WORD),('reserved2',W.WORD),('reserved_ptr',C.POINTER(W.BYTE)),('stdin',W.HANDLE),('stdout',W.HANDLE),('stderr',W.HANDLE)]
class PI(C.Structure):
    _fields_=[('process',W.HANDLE),('thread',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
class EV(C.Structure):
    _fields_=[('code',W.DWORD),('pid',W.DWORD),('tid',W.DWORD),('pad',C.c_ubyte*4),('u',C.c_ubyte*160)]
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]; k.CreateProcessW.restype=W.BOOL
k.WaitForDebugEvent.argtypes=[C.POINTER(EV),W.DWORD]; k.WaitForDebugEvent.restype=W.BOOL
k.ContinueDebugEvent.argtypes=[W.DWORD,W.DWORD,W.DWORD]
k.GetFinalPathNameByHandleW.argtypes=[W.HANDLE,W.LPWSTR,W.DWORD,W.DWORD]; k.GetFinalPathNameByHandleW.restype=W.DWORD
k.CloseHandle.argtypes=[W.HANDLE]
def handle_path(h):
    if not h: return None
    b=C.create_unicode_buffer(1024); n=k.GetFinalPathNameByHandleW(h,b,len(b),0)
    return b.value[:n] if n else None
u=C.WinDLL('user32',use_last_error=True)
WNDENUM=C.WINFUNCTYPE(C.c_bool,C.c_void_p,C.c_void_p)
u.EnumWindows.argtypes=[WNDENUM,C.c_void_p]; u.GetWindowTextLengthW.argtypes=[C.c_void_p]; u.GetWindowTextW.argtypes=[C.c_void_p,C.c_wchar_p,C.c_int]
u.GetWindowRect.argtypes=[C.c_void_p,C.c_void_p]; u.SetForegroundWindow.argtypes=[C.c_void_p]; u.SetCursorPos.argtypes=[C.c_int,C.c_int]; u.mouse_event.argtypes=[C.c_uint,C.c_uint,C.c_uint,C.c_uint,C.c_void_p]
class RECT(C.Structure): _fields_=[('l',C.c_long),('t',C.c_long),('r',C.c_long),('b',C.c_long)]
def click_profile():
    time.sleep(3); found=[]
    def cb(hwnd,_):
        n=u.GetWindowTextLengthW(hwnd); b=C.create_unicode_buffer(n+1); u.GetWindowTextW(hwnd,b,n+1)
        if 'DxWnd' in b.value or 'dxwnd' in b.value: found.append(hwnd); return False
        return True
    u.EnumWindows(WNDENUM(cb),0)
    if not found: return
    r=RECT(); u.GetWindowRect(found[0],C.byref(r)); x,y=r.l+120,r.t+55; u.SetForegroundWindow(found[0]); u.SetCursorPos(x,y); u.mouse_event(2,0,0,0,None); u.mouse_event(4,0,0,0,None); time.sleep(.15); u.mouse_event(2,0,0,0,None); u.mouse_event(4,0,0,0,None)
def main():
    exe=configured_path('runtime_dxwnd_executable'); cwd=configured_path('runtime_dxwnd_work'); cmd='"'+exe+'"'; seconds=float(sys.argv[1]) if len(sys.argv)>1 else 60
    si=SI(); si.cb=C.sizeof(si); pi=PI(); assert k.CreateProcessW(exe,C.create_unicode_buffer(cmd),None,None,False,DEBUG_PROCESS,None,cwd,C.byref(si),C.byref(pi)),C.get_last_error()
    events={}; children={}; loads=[]; end=time.time()+seconds; threading.Thread(target=click_profile,daemon=True).start()
    try:
        while time.time()<end:
            ev=EV()
            if not k.WaitForDebugEvent(C.byref(ev),100): continue
            code=int(ev.code); events[str(code)]=events.get(str(code),0)+1; raw=bytes(ev.u); row={'code':code,'pid':int(ev.pid),'tid':int(ev.tid)}
            if code==CREATE_PROCESS:
                image=struct.unpack_from('<Q',raw,24)[0]; children[str(ev.pid)]={'image_base':hex(image),'file':handle_path(C.cast(struct.unpack_from('<Q',raw,0)[0],W.HANDLE)),'raw_prefix':raw[:40].hex()}
            elif code==LOAD_DLL:
                base=struct.unpack_from('<Q',raw,8)[0]; row.update({'base':hex(base),'file':handle_path(C.cast(struct.unpack_from('<Q',raw,0)[0],W.HANDLE)),'raw_prefix':raw[:32].hex()}); loads.append(row)
            elif code==EXIT_PROCESS:
                children.setdefault(str(ev.pid),{})['exit_code']=struct.unpack_from('<I',raw,0)[0]
            k.ContinueDebugEvent(ev.pid,ev.tid,DBG_CONTINUE)
            if code==EXIT_PROCESS and ev.pid==pi.pid: break
    finally:
        k.CloseHandle(pi.thread); k.CloseHandle(pi.process)
    print(json.dumps({'launcher_pid':int(pi.pid),'events':events,'children':children,'loads':loads},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
