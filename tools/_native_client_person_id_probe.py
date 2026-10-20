r"""Bounded INT3 probe for the CLIENT's person-id resolution (RE-C029 r3).

WHAT IT CAPTURES
----------------
The one value the RE-C029 r2 interval left open: the PERSON-ID STRING that the
host engine service returns for an actor, immediately before the client's
appearance resolver consumes it.

The probe site is the client's resolver call:

    0x1207F021  lea  eax, [esp]        ; the id buffer
    0x1207F024  push 0x104             ; size
    0x1207F02B  push eax              ; buffer
    0x1207F02C  push esi              ; the selected candidate
    0x1207F02D  call [edx + 0x28]      ; HOST SERVICE -> writes the id string
    0x1207F030  lea  edx, [esp]        ; edx = the buffer
    0x1207F033  push edx              ; the id string argument
    0x1207F034  mov  ecx, edi
    0x1207F036  call 0x1207D894        ; <-- PROBE SITE (RVA 0x7F036)

On an INT3 hit at the probe site the id string is ALREADY in the buffer, and the
buffer pointer is the top of the stack, so one dword read at [ESP] plus one
0x104-byte read yields the id.

WHY THE ADDRESS IS SAFE TO PATCH
---------------------------------
* Client.dll's DllCharacteristics is 0x0000: DYNAMIC_BASE is CLEAR, so the
  client loads at its preferred base 0x12000000 and a fixed-VA patch is valid
  (the same convention the retained tools/_native_weather_breakpoint_probe.py
  already uses against this client).
* The site is inside .text and its bytes are `e8 59 e8 ff ff` = `call
  0x1207D894`, so the INT3 replaces a real call instruction and the hit is the
  moment the resolver is about to run.
* `edi` (the person object) is read at the hit, plus its cached candidate index
  at +0x43C and its key-table pointer at +0x3F4, so a hit can be attributed.

THE POSITIVE CONTROL (this is what makes a hit meaningful)
-----------------------------------------------------------
The probe is NOT self-validating: a hit only means "some actor resolved an id".
The control is that the SAME probe must also report the level's independently
known person ids - the six natives recovered from the save's L1_3 `BT_ENTS`
chunk (L0.P741_priest1, L1_2.P382_Weaponary_Leader, L1_3.P1_Kotar,
L0.P744_oficer1, L1.P618_Svet_1Zav, L1_2.P134_Svetlograd_Guardian). A run that
reports none of them did not exercise the site, whatever else it produced; an id
outside that set is a CANDIDATE party id, not a party id until the control
passes.

Usage:
    python tools/_native_client_person_id_probe.py <seconds> [--drive] [--out FILE]
"""
import ctypes as C, ctypes.wintypes as W, json, os, struct, sys, time, traceback

k = C.WinDLL('kernel32', use_last_error=True)
u = C.WinDLL('user32', use_last_error=True)

PROCESS_ALL_ACCESS = 0x1F0FFF
DEBUG_EVENT_CODE = 1
EXC_BREAK = 0x80000003
EXC_SINGLE = 0x80000004
TARGETS = [0x1207F036]
KNOWN_CONTROL_IDS = [
    'l0.p741_priest1', 'l1_2.p382_weaponary_leader', 'l1_3.p1_kotar',
    'l0.p744_oficer1', 'l1.p618_svet_1zav', 'l1_2.p134_svetlograd_guardian',
]


class EV(C.Structure):
    _fields_ = [('code', W.DWORD), ('pid', W.DWORD), ('tid', W.DWORD),
                ('pad', C.c_ubyte * 4), ('u', C.c_ubyte * 160)]


k.DebugActiveProcess.argtypes = [W.DWORD]; k.DebugActiveProcess.restype = W.BOOL
k.DebugActiveProcessStop.argtypes = [W.DWORD]; k.DebugActiveProcessStop.restype = W.BOOL
k.DebugSetProcessKillOnExit.argtypes = [W.BOOL]
k.WaitForDebugEvent.argtypes = [C.POINTER(EV), W.DWORD]; k.WaitForDebugEvent.restype = W.BOOL
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]; k.ContinueDebugEvent.restype = W.BOOL
k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenProcess.restype = W.HANDLE
k.QueryFullProcessImageNameW.argtypes = [W.HANDLE, W.DWORD, C.POINTER(W.WCHAR), C.POINTER(W.DWORD)]
k.QueryFullProcessImageNameW.restype = W.BOOL
k.OpenThread.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenThread.restype = W.HANDLE
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.WriteProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
k.FlushInstructionCache.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t]; k.FlushInstructionCache.restype = W.BOOL
k.VirtualProtectEx.argtypes = [W.HANDLE, C.c_void_p, C.c_size_t, W.DWORD, C.POINTER(W.DWORD)]
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64GetThreadContext.restype = W.BOOL
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64SetThreadContext.restype = W.BOOL
u.EnumWindows.argtypes = [C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM), W.LPARAM]
u.GetWindowTextLengthW.argtypes = [W.HWND]; u.GetWindowTextW.argtypes = [W.HWND, C.POINTER(W.WCHAR), C.c_int]
u.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]; u.PostMessageW.restype = W.BOOL
u.SetForegroundWindow.argtypes = [W.HWND]; u.SetForegroundWindow.restype = W.BOOL
u.GetForegroundWindow.restype = W.HWND
u.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]; u.ClientToScreen.restype = W.BOOL
u.SetCursorPos.argtypes = [C.c_int, C.c_int]; u.SetCursorPos.restype = W.BOOL
u.mouse_event.argtypes = [W.DWORD, W.DWORD, W.DWORD, W.DWORD, C.c_void_p]
WM_LBUTTONDOWN = 0x0201; WM_LBUTTONUP = 0x0202; MK_LBUTTON = 0x0001


def post_click(hwnd, x, y):
    lp = (y << 16) | (x & 0xffff)
    assert u.PostMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, lp)
    assert u.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)


def process_image(pid):
    ph = k.OpenProcess(0x1000 | 0x0010, False, pid)
    if not ph:
        return ''
    try:
        n = W.DWORD(32768); b = C.create_unicode_buffer(n.value)
        return b.value if k.QueryFullProcessImageNameW(ph, 0, b, C.byref(n)) else ''
    finally:
        k.CloseHandle(ph)


def find_window():
    out = []

    def cb(hwnd, _):
        n = u.GetWindowTextLengthW(hwnd); b = C.create_unicode_buffer(n + 1)
        u.GetWindowTextW(hwnd, b, n + 1)
        if b.value.startswith('GoldenLand'):
            pid = W.DWORD(); u.GetWindowThreadProcessId(hwnd, C.byref(pid))
            image = process_image(pid.value)
            if os.path.basename(image).lower() == 'goldenland.exe':
                out.append((int(hwnd), pid.value, b.value, image))
        return True

    u.EnumWindows(C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(cb), 0)
    return out[0] if out else None


def mem_read(ph, addr, n):
    b = C.create_string_buffer(n); got = C.c_size_t()
    assert k.ReadProcessMemory(ph, addr, b, n, C.byref(got))
    return bytes(b.raw[:got.value])


def mem_write(ph, addr, data):
    b = C.create_string_buffer(data); got = C.c_size_t()
    assert k.WriteProcessMemory(ph, addr, b, len(data), C.byref(got)) and got.value == len(data)
    return got.value


def patch_code(ph, addr, data):
    old = W.DWORD(); assert k.VirtualProtectEx(ph, addr, len(data), 0x40, C.byref(old))
    try:
        assert mem_write(ph, addr, data) == len(data)
        assert k.FlushInstructionCache(ph, C.c_void_p(addr), len(data))
    finally:
        assert k.VirtualProtectEx(ph, addr, len(data), old.value, C.byref(W.DWORD()))


def read_c_string(ph, addr, limit=0x104):
    raw = mem_read(ph, addr, limit)
    end = raw.find(b'\x00')
    return raw[:end if end >= 0 else limit].decode('cp1251', 'replace')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    drive = '--drive' in sys.argv
    out_path = None
    if '--out' in sys.argv:
        out_path = sys.argv[sys.argv.index('--out') + 1]
    seconds = float(args[0]) if args else 60.0
    deadline = time.time() + seconds
    win = None
    while time.time() < deadline and not win:
        win = find_window(); time.sleep(.05)
    if not win:
        raise SystemExit('GoldenLand window not found (the game must already be running)')
    hwnd, pid, title, image = win
    ph = k.OpenProcess(PROCESS_ALL_ACCESS, False, pid); assert ph
    result = {
        'probe': 'client person-id resolution', 'site': [hex(t) for t in TARGETS],
        'pid': pid, 'hwnd': hex(hwnd), 'window_title': title, 'image': image,
        'known_control_ids': KNOWN_CONTROL_IDS, 'hits': [], 'errors': [],
        'drive': drive, 'cleanup': {},
    }
    assert k.DebugActiveProcess(pid); k.DebugSetProcessKillOnExit(False)
    original = {}; hits = []; pending_rearm = {}; restore_failures = []
    try:
        for addr in TARGETS:
            original[addr] = mem_read(ph, addr, 1)
            patch_code(ph, addr, b'\xCC')
            assert mem_read(ph, addr, 1) == b'\xCC', hex(addr)
        for _ in range(20):
            attach_ev = EV()
            if not k.WaitForDebugEvent(C.byref(attach_ev), 100):
                break
            k.ContinueDebugEvent(attach_ev.pid, attach_ev.tid, 0x00010002)
        while time.time() < deadline:
            ev = EV()
            if not k.WaitForDebugEvent(C.byref(ev), 100):
                continue
            raw = bytes(ev.u); code = int(ev.code)
            exc_code = struct.unpack_from('<I', raw, 0)[0] if code == 1 else 0
            exc_addr = struct.unpack_from('<I', raw, 12)[0] if code == 1 else 0
            if code == DEBUG_EVENT_CODE and exc_code == EXC_SINGLE and ev.tid in pending_rearm:
                th = k.OpenThread(0x1FFFFF, False, ev.tid)
                ctx = C.create_string_buffer(716)
                struct.pack_into('<I', ctx, 0, 0x1003F); k.Wow64GetThreadContext(th, ctx)
                addr = pending_rearm.pop(ev.tid); patch_code(ph, addr, b'\xCC')
                struct.pack_into('<I', ctx, 192, struct.unpack_from('<I', ctx, 192)[0] & ~0x100)
                assert k.Wow64SetThreadContext(th, ctx); k.CloseHandle(th)
                k.ContinueDebugEvent(ev.pid, ev.tid, 0x00010002); continue
            if code == DEBUG_EVENT_CODE and exc_code == EXC_BREAK and exc_addr in TARGETS:
                th = k.OpenThread(0x1FFFFF, False, ev.tid)
                ctx = C.create_string_buffer(716)
                struct.pack_into('<I', ctx, 0, 0x1003F); k.Wow64GetThreadContext(th, ctx)
                esp, edi = struct.unpack_from('<I', ctx, 196)[0], struct.unpack_from('<I', ctx, 156)[0]
                hit = {'site': hex(exc_addr), 'tid': ev.tid, 'esp': hex(esp),
                       'person': hex(edi), 'time': time.time()}
                try:
                    buf_ptr = struct.unpack('<I', mem_read(ph, esp, 4))[0]
                    hit['id_buffer'] = hex(buf_ptr)
                    hit['person_id'] = read_c_string(ph, buf_ptr)
                except Exception as exc:
                    hit['read_error'] = repr(exc)
                try:
                    hit['candidate_index'] = struct.unpack('<I', mem_read(ph, edi + 0x43C, 4))[0]
                    hit['key_table'] = hex(struct.unpack('<I', mem_read(ph, edi + 0x3F4, 4))[0])
                except Exception as exc:
                    hit['field_error'] = repr(exc)
                hits.append(hit)
                patch_code(ph, exc_addr, original[exc_addr])
                struct.pack_into('<I', ctx, 184, exc_addr)
                struct.pack_into('<I', ctx, 192, struct.unpack_from('<I', ctx, 192)[0] | 0x100)
                pending_rearm[ev.tid] = exc_addr
                assert k.Wow64SetThreadContext(th, ctx); k.CloseHandle(th)
                k.ContinueDebugEvent(ev.pid, ev.tid, 0x00010002); continue
            if code == DEBUG_EVENT_CODE:
                k.ContinueDebugEvent(ev.pid, ev.tid, 0x00010002)
    except Exception:
        result['errors'].append(traceback.format_exc())
    finally:
        for addr, data in original.items():
            try:
                patch_code(ph, addr, data)
                if mem_read(ph, addr, 1) != data:
                    restore_failures.append(hex(addr))
            except Exception as exc:
                restore_failures.append('%s:%r' % (hex(addr), exc))
        k.DebugActiveProcessStop(pid)
        result['cleanup'] = {'int3_restored': not restore_failures,
                              'restore_failures': restore_failures,
                              'debug_detached': True}
    result['hits'] = hits
    ids = [h.get('person_id') for h in hits if h.get('person_id')]
    lowered = [i.lower() for i in ids]
    result['observed_ids'] = ids
    result['control_ids_seen'] = [c for c in KNOWN_CONTROL_IDS if c in lowered]
    result['control_passed'] = bool(result['control_ids_seen'])
    result['unknown_ids'] = sorted({i for i in ids if i.lower() not in KNOWN_CONTROL_IDS})
    if out_path:
        with open(out_path, 'w', encoding='utf-8') as fh:
            json.dump(result, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: v for k, v in result.items() if k != 'hits'}, indent=2, ensure_ascii=False))
    return 0 if not result['errors'] and not restore_failures else 1


if __name__ == '__main__':
    sys.exit(main())
