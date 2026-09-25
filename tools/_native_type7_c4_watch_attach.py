import ctypes as C, ctypes.wintypes as W, json, struct, sys, time

k = C.WinDLL('kernel32', use_last_error=True)
ALL = 0x1F0FFF
EXC = 1
BREAKS = (0x80000003, 0x4000001F)
SINGLES = (0x80000004, 0x4000001E)
CONT = 0x10002
NOT_HANDLED = 0x80010001
CONSTRUCTOR = 0x1204540C

class EV(C.Structure):
    _fields_ = [('code', W.DWORD), ('pid', W.DWORD), ('tid', W.DWORD), ('pad', C.c_ubyte * 4), ('u', C.c_ubyte * 160)]
class THREADENTRY32(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('cntUsage', W.DWORD), ('tid', W.DWORD), ('ownerPid', W.DWORD), ('basePri', W.LONG), ('deltaPri', W.LONG), ('flags', W.DWORD)]

k.DebugActiveProcess.argtypes = [W.DWORD]; k.DebugActiveProcess.restype = W.BOOL
k.DebugActiveProcessStop.argtypes = [W.DWORD]; k.DebugActiveProcessStop.restype = W.BOOL
k.WaitForDebugEvent.argtypes = [C.POINTER(EV), W.DWORD]; k.WaitForDebugEvent.restype = W.BOOL
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenProcess.restype = W.HANDLE
k.OpenThread.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenThread.restype = W.HANDLE
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64GetThreadContext.restype = W.BOOL
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64SetThreadContext.restype = W.BOOL
k.DebugSetProcessKillOnExit.argtypes=[W.BOOL]; k.DebugSetProcessKillOnExit.restype=W.BOOL
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]; k.ReadProcessMemory.restype = W.BOOL
k.WriteProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]; k.WriteProcessMemory.restype = W.BOOL
k.VirtualProtectEx.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t, W.DWORD, C.POINTER(W.DWORD)]
k.FlushInstructionCache.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t]
k.CloseHandle.argtypes = [W.HANDLE]
k.CreateToolhelp32Snapshot.argtypes = [W.DWORD, W.DWORD]; k.CreateToolhelp32Snapshot.restype = W.HANDLE
k.Thread32First.argtypes = [W.HANDLE, C.POINTER(THREADENTRY32)]; k.Thread32First.restype = W.BOOL
k.Thread32Next.argtypes = [W.HANDLE, C.POINTER(THREADENTRY32)]; k.Thread32Next.restype = W.BOOL


def read(ph, address, size):
    buf, got = C.create_string_buffer(size), C.c_size_t()
    return bytes(buf.raw[:got.value]) if k.ReadProcessMemory(ph, C.c_void_p(address), buf, size, C.byref(got)) else b''

def patch(ph, address, data):
    old = W.DWORD()
    if not k.VirtualProtectEx(ph, C.c_void_p(address), len(data), 0x40, C.byref(old)):
        raise OSError(C.get_last_error())
    buf, got = C.create_string_buffer(data), C.c_size_t()
    try:
        assert k.WriteProcessMemory(ph, C.c_void_p(address), buf, len(data), C.byref(got)) and got.value == len(data)
        k.FlushInstructionCache(ph, C.c_void_p(address), len(data))
    finally:
        k.VirtualProtectEx(ph, C.c_void_p(address), len(data), old.value, C.byref(W.DWORD()))

def threads(pid):
    snap = k.CreateToolhelp32Snapshot(0x00000004, 0)
    if snap in (0, -1): return []
    out, item = [], THREADENTRY32(); item.dwSize = C.sizeof(item)
    try:
        ok = k.Thread32First(snap, C.byref(item))
        while ok:
            if item.ownerPid == pid: out.append(int(item.tid))
            ok = k.Thread32Next(snap, C.byref(item))
    finally:
        k.CloseHandle(snap)
    return out

def context(tid, flags=0x1003F):
    th = k.OpenThread(ALL, False, tid)
    if not th: return None, None
    buf = C.create_string_buffer(716); struct.pack_into('<I', buf, 0, flags)
    ok = bool(k.Wow64GetThreadContext(th, buf))
    return th, buf if ok else None

def debug_context(tid):
    return context(tid, 0x10010)

def clear_watch(tid):
    th,ctx=debug_context(tid)
    if not ctx: return False
    try:
        struct.pack_into('<I',ctx,20,0)
        return bool(k.Wow64SetThreadContext(th,ctx))
    finally:
        k.CloseHandle(th)

def arm_watch(tid, address, status):
    th, ctx = debug_context(tid)
    if not ctx: status.append({'tid': tid, 'ok': False}); return False
    try:
        struct.pack_into('<I', ctx, 4, address)
        struct.pack_into('<I', ctx, 20, 0)
        struct.pack_into('<I', ctx, 24, 0xD0001)  # DR0, local write, 4-byte length
        ok = bool(k.Wow64SetThreadContext(th, ctx))
        status.append({'tid': tid, 'ok': ok, 'address': hex(address)})
        return ok
    finally:
        k.CloseHandle(th)

def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit():
        raise SystemExit('usage: python _native_type7_c4_watch_attach.py PID [seconds] [--no-watch]')
    pid, seconds = int(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].replace('.', '', 1).isdigit() else 60.0
    control = '--no-watch' in sys.argv
    ph = k.OpenProcess(ALL, False, pid)
    if not ph or not k.DebugActiveProcess(pid): raise SystemExit(f'attach failed: {C.get_last_error()}')
    k.DebugSetProcessKillOnExit(False)
    original = read(ph, CONSTRUCTOR, 1); hits=[]; status=[]; pending={}; return_breaks={}; receiver=None; watch_address=None; armed_threads=set(); exception_counts={}; end=time.time()+seconds
    try:
        if not control: patch(ph, CONSTRUCTOR, b'\xcc')
        while time.time() < end:
            ev=EV()
            if not k.WaitForDebugEvent(C.byref(ev),100): continue
            raw=bytes(ev.u); code=int(ev.code); ex=struct.unpack_from('<I',raw,0)[0] if code==EXC else 0
            if code == EXC: exception_counts[hex(ex)] = exception_counts.get(hex(ex), 0) + 1
            if code == EXC and ex in SINGLES and watch_address:
                th,ctx=context(ev.tid)
                dr6=struct.unpack_from('<I',ctx,20)[0] if ctx else 0
                if dr6 & 1:
                    eip=struct.unpack_from('<I',ctx,184)[0]; esp=struct.unpack_from('<I',ctx,196)[0]
                    hits.append({'kind':'c4_write','tid':int(ev.tid),'eip_after':hex(eip),'receiver':hex(receiver),'watch_address':hex(watch_address),'dr6':hex(dr6),'stack':read(ph,esp,32).hex(),'near_eip':read(ph,eip-8,16).hex()})
                    if th: k.CloseHandle(th)
                    clear_watch(ev.tid); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
                if watch_address: arm_watch(int(ev.tid), watch_address, status); armed_threads.add(int(ev.tid))
            if code == EXC and ex in SINGLES and ev.tid in pending:
                kind,target,restore=pending.pop(ev.tid)
                th,ctx=context(ev.tid)
                if ctx:
                    if kind == 'rearm':
                        patch(ph,target,b'\xcc')
                    struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]&~0x100); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th)
                if kind == 'return_complete' and watch_address:
                    for tid in threads(pid):
                        if tid not in armed_threads: arm_watch(tid,watch_address,status); armed_threads.add(tid)
                k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
            if code == EXC and ex in BREAKS:
                addr32=struct.unpack_from('<I',raw,12)[0]; addr64=struct.unpack_from('<Q',raw,16)[0]&0xffffffff
                addr=addr64 if addr64==CONSTRUCTOR or addr64 in return_breaks else addr32
                th,ctx=context(ev.tid)
                if not ctx: k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
                eip=struct.unpack_from('<I',ctx,184)[0]; dr6=struct.unpack_from('<I',ctx,20)[0]; esp=struct.unpack_from('<I',ctx,196)[0]; ecx=struct.unpack_from('<I',ctx,172)[0]
                if dr6 & 1 and watch_address:
                    hits.append({'kind':'c4_write','tid':int(ev.tid),'eip_after':hex(eip),'receiver':hex(receiver),'watch_address':hex(watch_address),'dr6':hex(dr6),'stack':read(ph,esp,32).hex(),'near_eip':read(ph,eip-8,16).hex()})
                    struct.pack_into('<I',ctx,20,0); struct.pack_into('<I',ctx,24,0xD0001); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
                if addr == CONSTRUCTOR:
                    receiver=ecx; watch_address=receiver+0xC4; ret=int.from_bytes(read(ph,esp,4),'little'); patch(ph,CONSTRUCTOR,original)
                    ret_original=read(ph,ret,1); patch(ph,ret,b'\xcc'); return_breaks[ret]=ret_original
                    hits.append({'kind':'type7_constructor','tid':int(ev.tid),'receiver':hex(receiver),'watch_address':hex(watch_address),'return_break':hex(ret)})
                    struct.pack_into('<I',ctx,184,CONSTRUCTOR); pending[ev.tid]=('rearm',CONSTRUCTOR,original)
                elif addr in return_breaks:
                    restore=return_breaks.pop(addr); patch(ph,addr,restore)
                    struct.pack_into('<I',ctx,184,addr); pending[ev.tid]=('return_complete',addr,restore)
                else:
                    k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
                struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]|0x100); k.Wow64SetThreadContext(th,ctx); k.CloseHandle(th); k.ContinueDebugEvent(ev.pid,ev.tid,CONT); continue
            k.ContinueDebugEvent(ev.pid,ev.tid,NOT_HANDLED if code==EXC and ex not in BREAKS+SINGLES else CONT)
        summary={'pid':pid,'control':control,'constructor':hex(CONSTRUCTOR),'receiver':hex(receiver) if receiver else None,'watch_address':hex(watch_address) if watch_address else None,'hits':hits,'watch_status':status,'exception_counts':exception_counts}
    finally:
        restored=True
        try: patch(ph,CONSTRUCTOR,original)
        except Exception: restored=False
        stopped=bool(k.DebugActiveProcessStop(pid))
        k.CloseHandle(ph)
        summary.update({'constructor_byte_restored':restored,'debug_active_process_stop':stopped})
    print(json.dumps(summary,indent=2))

if __name__ == '__main__': main()
