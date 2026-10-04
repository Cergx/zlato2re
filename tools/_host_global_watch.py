"""Which code writes Server.dll's host global 0x14088E28?

WOW64 hardware write-watchpoint debugger: debugs the 32-bit GoldenLand from
x64 Python, arms DR0 on 0x14088E28 as soon as Server.dll is actually mapped
(verified by reading its 'MZ' at the fixed base 0x14000000), and reports EVERY
watchpoint hit with the writer's EIP and owning module.

Usage: python tools/_host_global_watch.py <exe> <cwd> <seconds> [max_hits]
Disposable tree only. Read-only w.r.t. the game; terminates only the process it
created, and only via the handle it holds (ownership verified by construction).
"""
import os
import ctypes as C
import ctypes.wintypes as W
import struct
import sys
import time

ps = C.WinDLL('psapi', use_last_error=True)
k = C.WinDLL('kernel32', use_last_error=True)

DEBUG_ONLY_THIS_PROCESS = 0x00000002
DEBUG_EVENT = 1
CREATE_PROCESS = 3
CREATE_THREAD = 2
EXC_CODES = (0x80000004, 0x4000001E, 0x80000003, 0x4000001F)
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
LOAD_DLL = 6

SERVER_BASE = 0x14000000
WATCH = int(os.environ.get("HOST_WATCH", "0x14088E28"), 16)
CODE_WATCH = os.environ.get("CODE_WATCH") == "1"
CTX_DEBUG_REGISTERS = 0x00010010
CTX_CONTROL = 0x00010001
CTX_INTEGER = 0x00010002
OFF_EIP = 184
OFF_ESP = 196          # WOW64 CONTEXT.Esp          # WOW64 CONTEXT.Eip
OFF_DR0 = 4            # CONTEXT.DebugRegs.Dr0
OFF_DR6 = 20
OFF_DR7 = 24


class STARTUPINFOW(C.Structure):
    _fields_ = [('cb', W.DWORD), ('reserved', W.LPWSTR), ('desktop', W.LPWSTR), ('title', W.LPWSTR),
                ('x', W.DWORD), ('y', W.DWORD), ('xsize', W.DWORD), ('ysize', W.DWORD),
                ('xcount', W.DWORD), ('ycount', W.DWORD), ('fill', W.DWORD), ('flags', W.DWORD),
                ('show', W.WORD), ('reserved2', W.WORD), ('reserved_ptr', C.POINTER(W.BYTE)),
                ('stdin', W.HANDLE), ('stdout', W.HANDLE), ('stderr', W.HANDLE)]


class PROCESS_INFORMATION(C.Structure):
    _fields_ = [('process', W.HANDLE), ('thread', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]


class EV(C.Structure):
    _fields_ = [('code', W.DWORD), ('pid', W.DWORD), ('tid', W.DWORD), ('pad', C.c_ubyte * 4),
                ('u', C.c_ubyte * 160)]


k.CreateProcessW.argtypes = [W.LPCWSTR, W.LPCWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD,
                             C.c_void_p, W.LPCWSTR, C.POINTER(STARTUPINFOW), C.POINTER(PROCESS_INFORMATION)]
k.CreateProcessW.restype = W.BOOL
k.WaitForDebugEvent.argtypes = [C.POINTER(EV), W.DWORD]
k.WaitForDebugEvent.restype = W.BOOL
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.OpenThread.argtypes = [W.DWORD, W.BOOL, W.DWORD]
k.OpenThread.restype = W.HANDLE
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.Wow64GetThreadContext.restype = W.BOOL
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]
k.Wow64SetThreadContext.restype = W.BOOL
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.ReadProcessMemory.restype = W.BOOL
k.DebugSetProcessKillOnExit.argtypes = [W.BOOL]
k.TerminateProcess.argtypes = [W.HANDLE, W.UINT]
ps.EnumProcessModulesEx.argtypes = [W.HANDLE, C.POINTER(C.c_void_p), W.DWORD, C.POINTER(W.DWORD), W.DWORD]
ps.EnumProcessModulesEx.restype = W.BOOL
ps.GetModuleFileNameExW.argtypes = [W.HANDLE, C.c_void_p, C.POINTER(W.WCHAR), W.DWORD]
ps.GetModuleFileNameExW.restype = W.DWORD
k.CloseHandle.argtypes = [W.HANDLE]


def set_watch(tid):
    th = k.OpenThread(0x1FFFFF, False, tid)
    if not th:
        return False
    try:
        ctx = C.create_string_buffer(716)
        struct.pack_into('<I', ctx, 0, CTX_DEBUG_REGISTERS)
        if not k.Wow64GetThreadContext(th, ctx):
            return False
        struct.pack_into('<I', ctx, OFF_DR0, WATCH)
        struct.pack_into('<I', ctx, OFF_DR6, 0)
        # DR7: execute needs RW=00/LEN=00 AND the global-enable bit G0 (bit 29) set.
        struct.pack_into('<I', ctx, OFF_DR7, 0x20000001 if CODE_WATCH else 0xDDDD0005)
        return bool(k.Wow64SetThreadContext(th, ctx))
    finally:
        k.CloseHandle(th)


def get_esp(tid):
    th = k.OpenThread(0x1FFFFF, False, tid)
    if not th:
        return None
    try:
        ctx = C.create_string_buffer(716)
        struct.pack_into('<I', ctx, 0, CTX_CONTROL | CTX_INTEGER)
        if not k.Wow64GetThreadContext(th, ctx):
            return None
        return struct.unpack_from('<I', ctx, OFF_ESP)[0]
    finally:
        k.CloseHandle(th)


def get_eip(tid):
    th = k.OpenThread(0x1FFFFF, False, tid)
    if not th:
        return None
    try:
        ctx = C.create_string_buffer(716)
        struct.pack_into('<I', ctx, 0, CTX_CONTROL | CTX_INTEGER)
        if not k.Wow64GetThreadContext(th, ctx):
            return None
        return struct.unpack_from('<I', ctx, OFF_EIP)[0]
    finally:
        k.CloseHandle(th)


def read_bytes(ph, addr, n):
    b = C.create_string_buffer(n)
    got = C.c_size_t()
    if k.ReadProcessMemory(ph, C.c_void_p(addr), b, n, C.byref(got)) and got.value == n:
        return bytes(b.raw[:n])
    return b''


def server_mapped(ph):
    return read_bytes(ph, SERVER_BASE, 2) == b'MZ'


def module_owner(ph, addr):
    arr = (C.c_void_p * 256)()
    needed = W.DWORD()
    if not ps.EnumProcessModulesEx(ph, arr, C.sizeof(arr), C.byref(needed), 3):
        return None, None
    best_path, best_base = None, -1
    for i in range(min(needed.value // C.sizeof(C.c_void_p), 256)):
        base = int(arr[i]) & 0xffffffff
        if base <= addr and base > best_base:
            buf = C.create_unicode_buffer(32768)
            ps.GetModuleFileNameExW(ph, arr[i], buf, len(buf))
            best_path, best_base = buf.value, base
    return best_path, (hex(best_base) if best_path else None)


def main():
    exe = sys.argv[1]
    cwd = sys.argv[2]
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
    max_hits = int(sys.argv[4]) if len(sys.argv) > 4 else 8

    si = STARTUPINFOW()
    si.cb = C.sizeof(si)
    pi = PROCESS_INFORMATION()
    k.DebugSetProcessKillOnExit(True)
    cmd = C.create_unicode_buffer('"' + exe + '"')
    if not k.CreateProcessW(exe, cmd, None, None, False, DEBUG_ONLY_THIS_PROCESS,
                            None, cwd, C.byref(si), C.byref(pi)):
        print('CREATE FAILED err=%d' % C.get_last_error())
        return 2
    print('started pid=%d' % pi.pid)

    end = time.time() + seconds
    threads = set()
    armed = False
    watch_at_arm = None
    hits = []
    events = {}
    dll_bases = []
    try:
        while time.time() < end and len(hits) < max_hits:
            ev = EV()
            if not k.WaitForDebugEvent(C.byref(ev), 100):
                continue
            code = int(ev.code)
            events[str(code)] = events.get(str(code), 0) + 1
            raw = bytes(ev.u)

            if code == CREATE_PROCESS:
                threads.add(int(ev.tid))
            elif code == CREATE_THREAD:
                threads.add(int(ev.tid))

            if code == LOAD_DLL:
                dll_bases.append(struct.unpack_from('<Q', raw, 8)[0])
                if not armed and server_mapped(pi.process):
                    ok = sum(1 for t in threads if set_watch(t))
                    armed = True
                    watch_at_arm = read_bytes(pi.process, WATCH, 4).hex(' ')
                    print('ARMED on %#x across %d/%d threads; value at arm = %s'
                          % (WATCH, ok, len(threads), watch_at_arm))

            if code == DEBUG_EVENT and armed:
                ex = struct.unpack_from('<I', raw, 0)[0]
                if ex in EXC_CODES:
                    eip = get_eip(ev.tid)
                    if eip:
                        path, base = module_owner(pi.process, eip)
                        ret = None
                        arg1 = arg2 = None
                        if CODE_WATCH:
                            esp = get_esp(ev.tid)
                            if esp:
                                rb = read_bytes(pi.process, esp, 16)
                                if len(rb) == 16:
                                    ret = int.from_bytes(rb[0:4], 'little')
                                    arg1 = int.from_bytes(rb[4:8], 'little')
                                    arg2 = int.from_bytes(rb[8:12], 'little')
                        rec = {'n': len(hits) + 1, 'tid': int(ev.tid), 'eip': hex(eip),
                               'caller_ret': hex(ret) if ret else None,
                               'arg1_esp4': hex(arg1) if arg1 else None,
                               'arg2_esp8': hex(arg2) if arg2 else None,
                               'a1_0': read_bytes(pi.process, arg1, 8).hex(' ') if arg1 else None,
                               'a1_plus4': read_bytes(pi.process, arg1 + 4, 4).hex(' ') if arg1 else None,
                               'a2_0': read_bytes(pi.process, arg2, 8).hex(' ') if arg2 else None,
                               'module': path, 'module_base': base,
                               'bytes_at_eip': read_bytes(pi.process, eip, 8).hex(' '),
                               'E20': read_bytes(pi.process, 0x14088E20, 4).hex(' '),
                               'E28': read_bytes(pi.process, 0x14088E28, 4).hex(' '),
                               'E2C': read_bytes(pi.process, 0x14088E2C, 4).hex(' ')}
                        hits.append(rec)
                        print('HIT %s' % rec)
            k.ContinueDebugEvent(pi.pid, ev.tid, DBG_CONTINUE)
    finally:
        print('---')
        print('events=%s dlls=%d armed=%s' % (events, len(dll_bases), armed))
        print('watch value AT ARM TIME : %s' % watch_at_arm)
        if not hits:
            print('RESULT: NO watchpoint hit on %#x' % WATCH)
        else:
            print('RESULT: %d hit(s); first writer below' % len(hits))
            for h in hits:
                print('  EIP=%-12s module=%s' % (h['eip'], h['module']))
        k.TerminateProcess(pi.process, 0)
        k.CloseHandle(pi.process)
        if pi.thread:
            k.CloseHandle(pi.thread)
    return 0 if hits else 1


if __name__ == '__main__':
    sys.exit(main())