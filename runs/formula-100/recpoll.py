"""Concurrent rec-table poller: dump the 928c0 modifier manager's rec array
(20B recs [id,value,flags,0,owner]) + count + bitmask every 2s.

Usage: python runs/formula-100/recpoll.py <pid> <esi_mgr> <seconds>
Output: runs/formula-100/recpoll-log.jsonl (one row per poll).
"""
import ctypes
import json
import struct
import sys
import time
from ctypes import wintypes as T

W = ctypes.windll.kernel32
W.OpenProcess.argtypes = [T.DWORD, T.BOOL, T.DWORD]
W.OpenProcess.restype = T.HANDLE
W.ReadProcessMemory.argtypes = [T.HANDLE, T.LPVOID, T.LPVOID,
                                ctypes.c_size_t,
                                ctypes.POINTER(ctypes.c_size_t)]
W.ReadProcessMemory.restype = T.BOOL
W.CloseHandle.argtypes = [T.HANDLE]


def rd(ph, addr, n):
    buf = ctypes.create_string_buffer(n)
    m = ctypes.c_size_t()
    if not W.ReadProcessMemory(ph, ctypes.c_void_p(addr), buf, n,
                               ctypes.byref(m)) or m.value != n:
        return None
    return buf.raw


def main():
    pid, esi, budget = int(sys.argv[1]), int(sys.argv[2], 0), float(sys.argv[3])
    ph = W.OpenProcess(0x0410, False, pid)
    if not ph:
        print('open failed')
        return
    out = open('runs/formula-100/recpoll-log.jsonl', 'w')
    t0 = time.time()
    n = 0
    try:
        while time.time() - t0 < budget:
            n += 1
            arr_raw = rd(ph, esi + 0x44, 4)
            cnt_raw = rd(ph, esi + 0x48, 4)
            msk_raw = rd(ph, esi + 0x4C, 4)
            row = {'n': n, 't': round(time.time() - t0, 1)}
            if arr_raw is None or cnt_raw is None or msk_raw is None:
                row['err'] = 'manager unreadable'
                out.write(json.dumps(row) + '\n')
                print(json.dumps(row), flush=True)
                break
            arr = struct.unpack('<I', arr_raw)[0]
            cnt = struct.unpack('<i', cnt_raw)[0]
            msk = struct.unpack('<I', msk_raw)[0]
            row.update({'arr': arr, 'count': cnt, 'mask_ptr': msk})
            recs_raw = rd(ph, arr, max(cnt, 0) * 20)
            mask_raw = rd(ph, msk, 8)
            if recs_raw is None or mask_raw is None:
                row['err'] = 'array/mask unreadable'
            else:
                recs = []
                for i in range(max(cnt, 0)):
                    id0, v, f, z, o = struct.unpack('<iiiii', recs_raw[i*20:(i+1)*20])
                    recs.append([id0, v, f, z, o])
                row['recs'] = recs
                row['mask'] = mask_raw.hex()
                bits = int.from_bytes(mask_raw[:4], 'little')
                row['active'] = [i for i in range(max(cnt, 0)) if bits & (1 << i)]
            out.write(json.dumps(row) + '\n')
            if n == 1 or n % 10 == 0:
                print(json.dumps({k: row.get(k) for k in ('n', 't', 'count', 'active', 'err')}), flush=True)
            time.sleep(2)
    finally:
        out.close()
        W.CloseHandle(ph)
    print('RECPOLL_DONE n=%d' % n)


if __name__ == '__main__':
    main()
