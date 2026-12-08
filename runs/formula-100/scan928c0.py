"""Find 928c0 modifier managers by vtable scan: walk committed regions,
search for the vtable pointer 0x140928C0, verify manager shape (+0x44 array
readable, +0x48 count 0..64, +0x4C readable).

Usage: python runs/formula-100/scan928c0.py <pid>
"""
import ctypes
import struct
import sys
from ctypes import wintypes as T

W = ctypes.windll.kernel32
W.OpenProcess.argtypes = [T.DWORD, T.BOOL, T.DWORD]
W.OpenProcess.restype = T.HANDLE
W.ReadProcessMemory.argtypes = [T.HANDLE, T.LPVOID, T.LPVOID,
                                ctypes.c_size_t,
                                ctypes.POINTER(ctypes.c_size_t)]
W.ReadProcessMemory.restype = T.BOOL
W.CloseHandle.argtypes = [T.HANDLE]


class MI(ctypes.Structure):
    _fields_ = [('BaseAddress', T.LPVOID), ('AllocationBase', T.LPVOID),
                ('AllocationProtect', T.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', T.DWORD), ('Protect', T.DWORD), ('Type', T.DWORD)]


W.VirtualQueryEx.argtypes = [T.HANDLE, T.LPVOID,
                             ctypes.POINTER(MI), ctypes.c_size_t]
W.VirtualQueryEx.restype = ctypes.c_size_t

VTABLE = struct.pack('<I', 0x140928C0)


def rd(ph, addr, n):
    buf = ctypes.create_string_buffer(n)
    m = ctypes.c_size_t()
    if not W.ReadProcessMemory(ph, ctypes.c_void_p(addr), buf, n,
                               ctypes.byref(m)) or m.value != n:
        return None
    return buf.raw


def main():
    pid = int(sys.argv[1])
    ph = W.OpenProcess(0x0410, False, pid)
    addr = 0
    found = []
    regions = 0
    while addr < 0x7FFEFFFF:
        mi = MI()
        if W.VirtualQueryEx(ph, ctypes.c_void_p(addr), ctypes.byref(mi),
                            ctypes.sizeof(mi)) == 0:
            break
        base = mi.BaseAddress or 0
        size = mi.RegionSize
        if mi.State == 0x1000 and not (mi.Protect & 0x101) and size <= 0x2000000:
            regions += 1
            raw = rd(ph, base, size)
            if raw:
                off = 0
                while True:
                    off = raw.find(VTABLE, off)
                    if off < 0:
                        break
                    mgr = base + off
                    # verify shape (dword-aligned only)
                    if mgr % 4 == 0:
                        head = rd(ph, mgr, 0x50)
                        if head:
                            arr = struct.unpack('<I', head[0x44:0x48])[0]
                            cnt = struct.unpack('<i', head[0x48:0x4C])[0]
                            msk = struct.unpack('<I', head[0x4C:0x50])[0]
                            ok = (0 <= cnt <= 64 and rd(ph, arr, 4) is not None
                                  and rd(ph, msk, 4) is not None)
                            found.append((mgr, cnt, ok))
                    off += 4
        addr = (base or addr) + size
        if addr == 0:
            break
    W.CloseHandle(ph)
    print('regions scanned:', regions)
    for mgr, cnt, ok in found:
        print('mgr=0x%08x count=%d shape_ok=%s' % (mgr, cnt, ok))
    print('SCAN_DONE hits=%d' % len(found))


if __name__ == '__main__':
    main()
