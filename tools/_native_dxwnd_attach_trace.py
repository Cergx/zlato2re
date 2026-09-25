import ctypes as C, ctypes.wintypes as W, json, struct, sys, time
k=C.WinDLL('kernel32',use_last_error=True)
DBG_CONTINUE=0x10002; EXIT_PROCESS=5; CREATE_PROCESS=3; LOAD_DLL=6; EXC=1
class EV(C.Structure): _fields_=[('code',W.DWORD),('pid',W.DWORD),('tid',W.DWORD),('pad',C.c_ubyte*4),('u',C.c_ubyte*160)]
k.DebugActiveProcess.argtypes=[W.DWORD]; k.DebugActiveProcess.restype=W.BOOL
k.DebugActiveProcessStop.argtypes=[W.DWORD]; k.WaitForDebugEvent.argtypes=[C.POINTER(EV),W.DWORD]; k.WaitForDebugEvent.restype=W.BOOL
k.ContinueDebugEvent.argtypes=[W.DWORD,W.DWORD,W.DWORD]
k.GetFinalPathNameByHandleW.argtypes=[W.HANDLE,W.LPWSTR,W.DWORD,W.DWORD]; k.GetFinalPathNameByHandleW.restype=W.DWORD
def handle_path(value):
    if not value: return None
    b=C.create_unicode_buffer(1024); n=k.GetFinalPathNameByHandleW(C.cast(value,W.HANDLE),b,len(b),0)
    return b.value[:n] if n else None
def main():
    pid=int(sys.argv[1]); seconds=float(sys.argv[2]) if len(sys.argv)>2 else 30
    assert k.DebugActiveProcess(pid), C.get_last_error(); events={}; pids=set(); processes={}; loads=[]; exceptions={}; end=time.time()+seconds
    try:
        while time.time()<end:
            ev=EV()
            if not k.WaitForDebugEvent(C.byref(ev),100): continue
            code=int(ev.code); event_pid=int(ev.pid); pids.add(event_pid); raw=bytes(ev.u); events[str(code)]=events.get(str(code),0)+1
            if code==CREATE_PROCESS:
                processes[str(event_pid)]={'image_base':hex(struct.unpack_from('<Q',raw,24)[0]),'file':handle_path(struct.unpack_from('<Q',raw,0)[0]),'raw_prefix':raw[:40].hex()}
            elif code==LOAD_DLL:
                loads.append({'pid':event_pid,'base':hex(struct.unpack_from('<Q',raw,8)[0]),'file':handle_path(struct.unpack_from('<Q',raw,0)[0]),'raw_prefix':raw[:32].hex()})
            elif code==EXC:
                ex=hex(struct.unpack_from('<I',raw,0)[0]); exceptions[ex]=exceptions.get(ex,0)+1
            k.ContinueDebugEvent(ev.pid,ev.tid,DBG_CONTINUE)
            if code==EXIT_PROCESS and ev.pid==pid: break
    finally:
        k.DebugActiveProcessStop(pid)
    print(json.dumps({'attached_pid':pid,'debugged_pids':sorted(pids),'processes':processes,'events':events,'loads':loads,'exceptions':exceptions},indent=2))
if __name__=='__main__': main()
