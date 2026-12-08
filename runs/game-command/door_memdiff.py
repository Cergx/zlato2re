import sys, ctypes, struct
from ctypes import wintypes as T
W = ctypes.windll.kernel32
W.OpenProcess.argtypes = [T.DWORD, T.BOOL, T.DWORD]; W.OpenProcess.restype = T.HANDLE
W.VirtualQueryEx.argtypes = [T.HANDLE, T.LPCVOID, ctypes.c_void_p, ctypes.c_size_t]
W.VirtualQueryEx.restype = ctypes.c_size_t
W.ReadProcessMemory.argtypes = [T.HANDLE, T.LPCVOID, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
W.ReadProcessMemory.restype = T.BOOL
W.CloseHandle.argtypes = [T.HANDLE]
pid = int(sys.argv[1]); out = sys.argv[2]
MEM_COMMIT, PAGE_NOACCESS, PAGE_GUARD = 0x1000, 0x01, 0x100
class MBI(ctypes.Structure): _fields_ = [('BaseAddress',ctypes.c_void_p),('AllocationBase',ctypes.c_void_p),('AllocationProtect',ctypes.c_ulong),('RegionSize',ctypes.c_size_t),('State',ctypes.c_ulong),('Protect',ctypes.c_ulong),('Type',ctypes.c_ulong)]
h = W.OpenProcess(0x0410, False, pid)
addr, nreg, nbytes = 0, 0, 0
with open(out, 'wb') as f:
    while addr < 0x80000000:
        mbi = MBI()
        if W.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)) == 0: break
        regs = mbi.RegionSize
        base = mbi.BaseAddress if isinstance(mbi.BaseAddress,int) else (mbi.BaseAddress or 0)
        if regs == 0: break
        if mbi.State == MEM_COMMIT and not (mbi.Protect & (PAGE_NOACCESS|PAGE_GUARD)):
            buf = ctypes.create_string_buffer(regs); got = ctypes.c_size_t(0)
            if W.ReadProcessMemory(h, ctypes.c_void_p(base), buf, regs, ctypes.byref(got)) and got.value:
                f.write(struct.pack('<QI', base, got.value)); f.write(buf.raw[:got.value])
                nreg += 1; nbytes += got.value
        addr = (base + regs) & 0xFFFFFFFF
        if addr == 0: break
W.CloseHandle(h)
print('regions:', nreg, 'bytes:', nbytes)
