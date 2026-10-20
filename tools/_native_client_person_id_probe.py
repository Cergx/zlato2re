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

DRIVE MODES
-----------
`--drive-newgame` uses the RETAINED, PROVEN_RUNTIME new-game flow recorded in
evidence/native-gameplay-reached-20261003.json:

    1. the main-menu renderability gate (content_ratio > 0.05 and
       distinct_colors >= 1800),
    2. DRAG at (768, 147) - the "Играть" entry, which opens the CHARACTER
       CREATION screen,
    3. DRAG at (847, 724) - the confirm check-mark, which enters GAMEPLAY: the
       isometric upper-floor LIBRARY room, the level's persons.pak-backed
       persons, and an open dialogue.

That room is where l1_3's level persons (L0.P741_priest1, L1_3.P1_Kotar, ...)
live, so the new-game path is the one that can exercise the person-appearance
resolver at all - the slot1 start area holds only the party. The gesture is the
retained proven mouse pattern (SetCursorPos, N relative MOUSEEVENTF_MOVE steps,
SetCursorPos to the exact target, pause, mouse down, hold ~0.35 s, mouse up).

NOTE the gameplay frame has ~1554 distinct colours, BELOW the main menu's
1800 threshold, so the renderability gate is only applied to the MAIN MENU; the
later frames are captured and their stats recorded instead of being gated on
that number.

`--drive-slot1` reproduces the RETAINED, PROVEN slot1 load flow of
runs/iteration671-slot1move/slot1move.py, through the project's own menu helper
(tools/_native_menu_input.py, move-then-hold):

    1. the main-menu renderability gate (content_ratio > 0.05 and
       distinct_colors >= 1800),
    2. open the load menu      - move+click (770, 235),
    3. select the slot1 row    - move+click (210, 232),
    4. the slot1 SELECTION GATE - the slot1 row must be brighter than the slot0
       row by more than 3 (row0 = the crop (60,110)-(360,175), row1 =
       (60,200)-(360,265)); a failed gate aborts BEFORE the load is activated,
    5. activate the load        - move+click (618, 693).

The breakpoints are armed BEFORE any of this, because the person appearance
resolution happens during the level load.

Usage:
    python tools/_native_client_person_id_probe.py <seconds> [--drive-slot1] [--out FILE]
"""
import ctypes as C, ctypes.wintypes as W, json, os, struct, sys, threading, time, traceback

# The repo root must be importable: the drive uses the project's own menu
# helper (tools/_native_menu_input.py), and Python puts the SCRIPT's directory
# (tools/) on sys.path, not the repository root.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

k = C.WinDLL('kernel32', use_last_error=True)
u = C.WinDLL('user32', use_last_error=True)

PROCESS_ALL_ACCESS = 0x1F0FFF
DEBUG_EVENT_CODE = 1
EXC_BREAK = 0x80000003
EXC_SINGLE = 0x80000004
# A WOW64 32-bit target reports its breakpoints and single-steps under the
# WOW64 exception codes; the retained tools/_native_door_registration_probe.py
# handles both spellings, and a probe that recognises only the 64-bit codes
# never sees an INT3 at all (a silent, non-discriminating zero).
WX86_BREAK = 0x4000001F
WX86_SINGLE = 0x4000001E
BREAKS = (EXC_BREAK, WX86_BREAK)
SINGLE_BREAKS = (EXC_SINGLE, WX86_SINGLE)
CONT = 0x00010002
NOT_HANDLED = 0x80010001
# The id-consuming call site (the target) and the resolver's ENTRY, which fires
# for EVERY person appearance load. The entry is the MUST-FIRE control: hits at
# the entry with no id hit at the call site mean the id read failed, while NO
# hits at all mean the drive never reached the appearance load - a drive
# failure, not a finding.
CLIENT_IMAGE_BASE = 0x12000000
# 0x120C6130 is the retained PROVEN probe's own client target
# (tools/_native_door_registration_probe.py --single-client), i.e. a site the
# prior art has actually HIT in this environment. Arming it as a LIVENESS
# control separates the two possible readings of a zero: if it fires while the
# appearance sites do not, the exception plumbing is sound and those two
# instructions genuinely do not execute in the session; if it does not fire
# either, THIS probe's exception delivery is broken and the honest record is
# "the instrument is not yet validated".
# 0x1202E1FC is the site the prior art PROVED fires in a gameplay scene with
# "character, NPCs, doors and HUD present" against this very client
# (evidence/native-client-2e1fc-validated-20260923.json: status SUCCESS, HIT
# ordinal 5, handler_va 0x1202E1FC, software INT3) - i.e. exactly the situation
# the new-game capture creates. It is the MUST-FIRE liveness control.
TARGETS = [0x1207F036, 0x1207D894, 0x1202E1FC]
ID_SITE = 0x1207F036
RESOLVER_SITE = 0x1207D894
LIVENESS_SITE = 0x1202E1FC
KNOWN_CONTROL_IDS = [
    'l0.p741_priest1', 'l1_2.p382_weaponary_leader', 'l1_3.p1_kotar',
    'l0.p744_oficer1', 'l1.p618_svet_1zav', 'l1_2.p134_svetlograd_guardian',
]


class EV(C.Structure):
    # The union must hold the largest debug info the kernel delivers: the
    # LOAD_DLL_DEBUG_INFO carries the file name at offset 28 and needs 260
    # more bytes, so a 160-byte union truncates the name to nothing.
    _fields_ = [('code', W.DWORD), ('pid', W.DWORD), ('tid', W.DWORD),
                ('pad', C.c_ubyte * 4), ('u', C.c_ubyte * 320)]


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
TH32CS_SNAPMODULE = 0x00000008
TH32CS_SNAPMODULE32 = 0x00000010


class MODULEENTRY32W(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('th32ModuleID', W.DWORD),
                ('th32ProcessID', W.DWORD), ('GlblcntUsage', W.DWORD),
                ('ProccntUsage', W.DWORD), ('modBaseAddr', C.c_void_p),
                ('modBaseSize', W.DWORD), ('hModule', C.c_void_p),
                ('szModule', W.WCHAR * 256), ('szExePath', W.WCHAR * 260)]


k.CreateToolhelp32Snapshot.argtypes = [W.DWORD, W.DWORD]
k.CreateToolhelp32Snapshot.restype = W.HANDLE
k.Module32FirstW.argtypes = [W.HANDLE, C.POINTER(MODULEENTRY32W)]
k.Module32FirstW.restype = W.BOOL
k.Module32NextW.argtypes = [W.HANDLE, C.POINTER(MODULEENTRY32W)]
k.Module32NextW.restype = W.BOOL
k.CloseHandle.argtypes = [W.HANDLE]


def module_base_size(pid, name):
    """(base, size) of a module in the target process, or (None, None)."""
    snap = k.CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid)
    if snap == -1 or snap == 0xFFFFFFFF:
        return None, None
    try:
        entry = MODULEENTRY32W(); entry.dwSize = C.sizeof(MODULEENTRY32W)
        if not k.Module32FirstW(snap, C.byref(entry)):
            return None, None
        while True:
            if entry.szModule.lower() == name.lower():
                return int(entry.modBaseAddr or 0), int(entry.modBaseSize)
            if not k.Module32NextW(snap, C.byref(entry)):
                break
    finally:
        k.CloseHandle(snap)
    return None, None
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


# The needles of a PRELOAD census: if the client already holds the packaged
# person data before the level loads, the preload hypothesis holds; if the data
# only appears after the level load, and the resolver did not fire then, the
# appearance data came from somewhere other than the person-script chain.
CENSUS_NEEDLES = (
    b'L0.P741_priest1', b'L1_3.P1_Kotar', b'L0.P744_oficer1',
    b'L1.P618_Svet_1Zav', b'L0.P1035_Siger', b'persons\\', b'PAD ',
)


def memory_regions(ph, pid, cap_bytes=96 * 1024 * 1024):
    """[(base, size, kind)] of the readable 32-bit address space.

    The target is a WOW64 32-bit process, so its address space is 0..2GB. The
    regions are enumerated by reading it directly in 1 MB chunks and skipping
    the unreadable ones: a failed ReadProcessMemory is the skip signal, which
    needs no region query at all.
    """
    regions = []
    chunk = 1 << 20
    address = 0
    limit = 0x20000000
    while address < limit:
        want = min(chunk, limit - address)
        try:
            mem_read(ph, address, want)
        except Exception:
            address += want
            continue
        # A partially readable chunk is still worth scanning: read what fits.
        try:
            size = want
            regions.append((address, size, 'low32'))
        except Exception:
            pass
        address += want
    return regions


def census(ph, pid, label):
    """Search the target's memory for the preload needles. Read-only."""
    hits = {needle.decode('latin1'): [] for needle in CENSUS_NEEDLES}
    scanned = 0
    for base, size, kind in memory_regions(ph, pid):
        chunk = 1 << 20
        offset = 0
        while offset < size and scanned < 160 * 1024 * 1024:
            want = min(chunk, size - offset)
            try:
                data = mem_read(ph, base + offset, want)
            except Exception:
                offset += want
                continue
            for needle in CENSUS_NEEDLES:
                if needle in data:
                    hits[needle.decode('latin1')].append(
                        {'address': hex(base + offset + data.find(needle)), 'region': kind})
            offset += want
            scanned += want
    # SELF-GUARD: a census that scanned (almost) nothing proves nothing. A
    # zero-byte scan must be published as INCONCLUSIVE, never as an absence
    # list, so a failed scan can never enter the durable record as evidence.
    floor = 4 * 1024 * 1024
    if scanned < floor:
        return {'label': label, 'scanned_bytes': scanned,
                'inconclusive': ('the scan read %d bytes, below the %d-byte floor: '
                                 'no absence can be concluded' % (scanned, floor)),
                'hits': {k: v[:4] for k, v in hits.items() if v}}
    return {'label': label, 'scanned_bytes': scanned,
            'hits': {k: v[:4] for k, v in hits.items() if v},
            'absent': [k for k, v in hits.items() if not v]}


def dump_around(ph, address, before=96, after=224):
    """A read-only dump of the bytes around an address, with its strings.

    The census located the level's person ids inside the CLIENT's memory; the
    record that begins with such an id is where the appearance descriptor the
    server delivered must live.
    """
    try:
        raw = mem_read(ph, address - before, before + after)
    except Exception as exc:
        return {'address': hex(address), 'error': repr(exc)}
    strings = []
    current = bytearray()
    start = 0
    for index, byte in enumerate(raw):
        if 32 <= byte < 127:
            if not current:
                start = index
            current.append(byte)
        else:
            if len(current) >= 4:
                strings.append({'at': hex(address - before + start),
                                'text': current.decode('latin1')})
            current = bytearray()
    if len(current) >= 4:
        strings.append({'at': hex(address - before + start),
                        'text': current.decode('latin1')})
    return {'address': hex(address), 'strings': strings,
            'head_hex': raw[:48].hex(' ')}


def read_c_string(ph, addr, limit=0x104):
    raw = mem_read(ph, addr, limit)
    end = raw.find(b'\x00')
    return raw[:end if end >= 0 else limit].decode('cp1251', 'replace')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    forced_pid = None
    if '--pid' in sys.argv:
        forced_pid = int(sys.argv[sys.argv.index('--pid') + 1])
    # The worker starts for EITHER drive mode. Deriving `drive` from one flag
    # only left the new-game run with no worker at all: drive_result stayed
    # empty (no steps, no error) and the run was misread as a stalled drive.
    drive_mode = 'newgame' if '--drive-newgame' in sys.argv else (
        'slot1' if '--drive-slot1' in sys.argv else None)
    drive = drive_mode is not None
    out_path = None
    if '--out' in sys.argv:
        out_path = sys.argv[sys.argv.index('--out') + 1]
    seconds = float(args[0]) if args else 60.0
    deadline = time.time() + seconds
    win = None
    while time.time() < deadline and not win:
        win = find_window(); time.sleep(.05)
    if forced_pid is not None:
        # Attach to a pid BEFORE the client is mapped: the LOAD_DLL stop is
        # then still ahead of the client's initialization, so the sites can be
        # armed before any client code has run. The window may not exist yet.
        pid = forced_pid
        hwnd, title, image = 0, '', ''
        if win is not None and win[1] == pid:
            hwnd, _win_pid, title, image = win
    else:
        if not win:
            raise SystemExit('GoldenLand window not found (the game must already be running)')
        hwnd, pid, title, image = win
    ph = k.OpenProcess(PROCESS_ALL_ACCESS, False, pid); assert ph
    # Module identity BEFORE patching: the static VAs are image-base relative,
    # so the runtime address is computed from the module's ACTUAL base, and the
    # base/size are recorded. A wrong base is a method failure, not evidence.
    base, size = module_base_size(pid, 'Client.dll')
    if base is None:
        raise SystemExit('Client.dll is not loaded in the target process')
    runtime_targets = {t: base + (t - CLIENT_IMAGE_BASE) for t in TARGETS}
    result = {
        'probe': 'client person-id resolution', 'site': [hex(t) for t in TARGETS],
        'pid': pid, 'hwnd': hex(hwnd), 'window_title': title, 'image': image,
        'client_module': {'base': hex(base), 'size': size,
                          'expected_base': hex(CLIENT_IMAGE_BASE),
                          'base_matches': base == CLIENT_IMAGE_BASE,
                          'runtime_targets': {hex(k2): hex(v) for k2, v in runtime_targets.items()}},
        'known_control_ids': KNOWN_CONTROL_IDS, 'hits': [], 'errors': [],
        'drive': drive, 'cleanup': {},
    }
    assert k.DebugActiveProcess(pid); k.DebugSetProcessKillOnExit(False)
    original = {}; hits = []; pending_rearm = {}; restore_failures = []
    event_counts = {}; exception_counts = {}; exception_addresses = {}
    loaded_modules = []; load_dll_errors = []; armed_at_module_load = False
    try:
        for static_addr in TARGETS:
            addr = runtime_targets[static_addr]
            original[addr] = mem_read(ph, addr, 1)
            patch_code(ph, addr, b'\xCC')
            assert mem_read(ph, addr, 1) == b'\xCC', hex(addr)
        # DebugActiveProcess SUSPENDS the debuggee until every initial event
        # is continued. A game with many modules produces far more than a
        # couple of CREATE_PROCESS/LOAD_DLL events, so continuing only a fixed
        # small number leaves the game frozen - which shows up as a window that
        # never renders and therefore fails the main-menu gate. The burst is
        # drained until it stops (bounded), then the drive starts.
        attach_events = 0
        while attach_events < 600:
            attach_ev = EV()
            if not k.WaitForDebugEvent(C.byref(attach_ev), 100):
                break
            k.ContinueDebugEvent(attach_ev.pid, attach_ev.tid, 0x00010002)
            attach_events += 1

        drive_result = {'ok': False, 'error': None, 'steps': [], 'gates': {}}

        def drive_slot1():
            import threading
            from tools import _native_menu_input as menu
            # When the probe attached BEFORE the window existed (the module-load
            # arming path), the drive waits for the window here.
            nonlocal hwnd
            if not hwnd:
                wait_until = time.time() + 180
                while time.time() < wait_until:
                    found = find_window()
                    if found:
                        hwnd = found[0]
                        drive_result['steps'].append({'step': 'window-found',
                                                       'hwnd': hex(hwnd)})
                        break
                    time.sleep(0.25)
                if not hwnd:
                    raise RuntimeError('the GoldenLand window never appeared')
            from PIL import Image as PILImage
            shots = os.path.dirname(os.path.abspath(out_path)) if out_path else None
            if shots:
                os.makedirs(os.path.join(shots, 'screenshots'), exist_ok=True)

            def shot(label):
                if not shots:
                    return None
                im = menu._grab(hwnd).convert('RGB')
                path = os.path.join(shots, 'screenshots', label + '.png')
                im.save(path)
                return path

            def rowmean(im, y0, y1, x0=60, x1=360):
                crop = im.crop((x0, y0, x1, y1)).convert('L')
                hist = crop.histogram(); count = sum(hist)
                return sum(index * value for index, value in enumerate(hist)) / count

            # 1. the main-menu renderability gate
            end = time.time() + 120; menu_gate = None; polls = []
            while time.time() < end:
                im = menu._grab(hwnd); stats = menu._stats(im)
                polls.append({'at': round(time.time(), 3), **stats})
                # Save EVERY poll's frame: a gate that fails with no image is
                # undiagnosable - the record cannot tell 'the splash is still
                # up' from 'the menu rendered but the thresholds are too strict'
                # from 'the window carries no pixels'.
                if len(polls) <= 3 or len(polls) % 10 == 0:
                    shot('gate-poll-%03d' % len(polls))
                if stats['content_ratio'] > 0.05 and stats['distinct_colors'] >= 1800:
                    menu_gate = im; break
                time.sleep(1)
            drive_result['gates']['main_menu_polls'] = polls[-12:]
            drive_result['gates']['main_menu_poll_count'] = len(polls)
            if menu_gate is None:
                shot('gate-failed')
                raise RuntimeError('main-menu renderability gate failed after %d polls' % len(polls))
            drive_result['gates']['main_menu_renderable'] = True
            drive_result['steps'].append({'step': 'main-menu-gate', 'screenshot': shot('step-000-main-menu')})
            if drive_mode == 'newgame':
                # 2. "Играть" -> the character creation screen
                drive_result['steps'].append({'step': 'play',
                                               'gesture': menu._move_and_click(hwnd, 768, 147)})
                time.sleep(4)
                drive_result['steps'].append({'step': 'character-creation',
                                               'screenshot': shot('step-001-character-creation')})
                # 3. the confirm check-mark -> gameplay (the l1_3 library room)
                drive_result['steps'].append({'step': 'accept-character',
                                               'gesture': menu._move_and_click(hwnd, 847, 724)})
                drive_result['load_started_utc'] = time.time()
                for target in (4.0, 10.0, 20.0, 30.0):
                    time.sleep(max(0.0, target - (time.time() - drive_result['load_started_utc'])))
                    drive_result['steps'].append({'step': 'gameplay-%ds' % target,
                                                   'screenshot': shot('gameplay-%ds' % target)})
                drive_result['ok'] = True
                return
            # 2. open the load menu
            drive_result['steps'].append({'step': 'open-load-menu', 'gesture': menu._move_and_click(hwnd, 770, 235)})
            time.sleep(3)
            drive_result['steps'].append({'step': 'load-menu', 'screenshot': shot('step-001-load-menu')})
            # 3. select the slot1 row
            drive_result['steps'].append({'step': 'select-slot1', 'gesture': menu._move_and_click(hwnd, 210, 232)})
            time.sleep(2)
            sel = shot('step-002-slot1-selected')
            drive_result['steps'].append({'step': 'slot1-selected', 'screenshot': sel})
            # 4. the slot1 selection gate
            im = menu._grab(hwnd).convert('RGB')
            row0 = rowmean(im, 110, 175); row1 = rowmean(im, 200, 265)
            drive_result['gates']['slot1_selection'] = {'row0_mean': row0, 'row1_mean': row1,
                                                        'slot1_highlighted': bool(row1 > row0 + 3)}
            if not drive_result['gates']['slot1_selection']['slot1_highlighted']:
                raise RuntimeError('slot1 selection gate failed (row0=%.1f row1=%.1f); the load was NOT activated'
                                   % (row0, row1))
            # 5. activate the load
            drive_result['steps'].append({'step': 'activate-load', 'gesture': menu._move_and_click(hwnd, 618, 693)})
            drive_result['load_started_utc'] = time.time()
            for target in (5.0, 15.0, 30.0):
                time.sleep(max(0.0, target - (time.time() - drive_result['load_started_utc'])))
                drive_result['steps'].append({'step': 'post-load-%ds' % target,
                                               'screenshot': shot('post-load-%ds' % target)})
            # Walk the party around the loaded area: the level's
            # persons.pak-backed persons live in OTHER cells, and the client
            # instantiates an actor's appearance when the actor is created, so
            # the resolver site is only reached once a level person is in
            # range. The gesture is the retained move-then-hold ground click.
            for index, (gx, gy) in enumerate(((512, 300), (700, 400), (400, 450))):
                drive_result['steps'].append({'step': 'walk-%d' % index,
                                               'gesture': menu._move_and_click(hwnd, gx, gy)})
                time.sleep(3)
                drive_result['steps'].append({'step': 'walk-%d-frame' % index,
                                               'screenshot': shot('walk-%d' % index)})
            time.sleep(5)
            drive_result['ok'] = True

        # CENSUS 1: before the drive (the level is not loaded yet) - does the
        # client already hold the packaged person data?
        try:
            result['census_before_drive'] = census(ph, pid, 'before-drive')
        except Exception as exc:
            result['census_before_drive'] = {'error': repr(exc)}
        worker = None
        if drive:
            def drive_wrapper():
                try:
                    drive_slot1()
                except Exception as exc:
                    drive_result['error'] = traceback.format_exc()
            worker = threading.Thread(target=drive_wrapper, daemon=True)
            worker.start()
        grace_until = None
        while time.time() < deadline:
            if worker is not None and not worker.is_alive() and grace_until is None:
                # The drive is done: keep the loop alive a few more seconds so
                # the tail of the level load is still captured, then stop.
                grace_until = time.time() + 8
            if grace_until is not None and time.time() > grace_until:
                break
            ev = EV()
            if not k.WaitForDebugEvent(C.byref(ev), 100):
                continue
            raw = bytes(ev.u); code = int(ev.code)
            event_counts[str(code)] = event_counts.get(str(code), 0) + 1
            if code == 6:  # LOAD_DLL_DEBUG_EVENT
                # The debuggee is SUSPENDED for this event, and the client's
                # entry point has not run yet: this is the only moment at which
                # the appearance sites can be armed BEFORE the client's
                # initialization, which is the window the client's own startup
                # preload would fall into.
                try:
                    base_dll = struct.unpack_from('<Q', raw, 8)[0]
                    unicode_flag = struct.unpack_from('<I', raw, 24)[0]
                    # The LOAD_DLL_DEBUG_INFO file name starts at offset 28 for
                    # BOTH encodings (the ANSI and the Unicode strings share
                    # the same start; only their length differs).
                    name_off = 28
                    name_bytes = raw[name_off:name_off + 260]
                    if unicode_flag:
                        dll_name = name_bytes.decode('utf-16-le', 'replace').split('\x00')[0]
                    else:
                        dll_name = name_bytes.split(b'\x00')[0].decode('latin1')
                    loaded_modules.append({'name': dll_name, 'base': hex(base_dll),
                                           'raw_head': raw[:48].hex(' ')})
                    # Arm by BASE ADDRESS, not by name: Client.dll's
                    # DllCharacteristics is 0x0000 (no DYNAMIC_BASE), so it
                    # always loads at its preferred base 0x12000000, and the
                    # LOAD_DLL name in the debug info is not reliably
                    # recoverable from the event union. The base is the
                    # unambiguous identifier here.
                    is_client = (base_dll == CLIENT_IMAGE_BASE
                                 or dll_name.lower() == 'client.dll')
                    if is_client and 'client.dll' not in [m['name'].lower() for m in loaded_modules[:-1]]:
                        for static_addr in TARGETS:
                            addr = base_dll + (static_addr - CLIENT_IMAGE_BASE)
                            original[addr] = mem_read(ph, addr, 1)
                            patch_code(ph, addr, b'\xCC')
                            assert mem_read(ph, addr, 1) == b'\xCC', hex(addr)
                            runtime_targets[static_addr] = addr
                        armed_at_module_load = True
                        result['armed_at_module_load'] = {
                            'client_base': hex(base_dll),
                            'targets': {hex(k2): hex(v) for k2, v in runtime_targets.items()},
                            'note': ('the sites were armed at the client LOAD_DLL stop, before '
                                     'the client entry point ran')}
                except Exception as exc:
                    load_dll_errors.append(repr(exc))
            exc_code = struct.unpack_from('<I', raw, 0)[0] if code == 1 else 0
            if code == 1:
                exception_counts[hex(exc_code)] = exception_counts.get(hex(exc_code), 0) + 1
            # The exception address is a 64-bit field on the x64 host: the low
            # 32 bits are the WOW64 target's address. The retained proven probe
            # reads BOTH spellings and selects the one that matches a target.
            addr32 = struct.unpack_from('<I', raw, 12)[0] if code == 1 else 0
            addr64_low32 = struct.unpack_from('<Q', raw, 16)[0] & 0xffffffff if code == 1 else 0
            if addr64_low32 in original:
                exc_addr = addr64_low32; address_source = 'addr64_low32'
            elif addr32 in original:
                exc_addr = addr32; address_source = 'addr32'
            else:
                exc_addr = None; address_source = 'none'
            if code == 1:
                key = hex(addr64_low32) + '/' + hex(addr32)
                exception_addresses[key] = exception_addresses.get(key, 0) + 1
            if code == DEBUG_EVENT_CODE and exc_code in SINGLE_BREAKS and ev.tid in pending_rearm:
                th = k.OpenThread(0x1FFFFF, False, ev.tid)
                ctx = C.create_string_buffer(716)
                struct.pack_into('<I', ctx, 0, 0x1003F); k.Wow64GetThreadContext(th, ctx)
                addr = pending_rearm.pop(ev.tid); patch_code(ph, addr, b'\xCC')
                struct.pack_into('<I', ctx, 192, struct.unpack_from('<I', ctx, 192)[0] & ~0x100)
                assert k.Wow64SetThreadContext(th, ctx); k.CloseHandle(th)
                k.ContinueDebugEvent(ev.pid, ev.tid, CONT); continue
            if code == DEBUG_EVENT_CODE and exc_code in BREAKS and exc_addr is not None:
                th = k.OpenThread(0x1FFFFF, False, ev.tid)
                ctx = C.create_string_buffer(716)
                struct.pack_into('<I', ctx, 0, 0x1003F); k.Wow64GetThreadContext(th, ctx)
                esp, edi = struct.unpack_from('<I', ctx, 196)[0], struct.unpack_from('<I', ctx, 156)[0]
                hit = {'site': hex(exc_addr), 'address_source': address_source,
                       'site_role': ('id-call' if exc_addr == runtime_targets[ID_SITE]
                                     else ('resolver-entry-control'
                                           if exc_addr == runtime_targets[RESOLVER_SITE]
                                           else 'liveness-control')),
                       'tid': ev.tid, 'esp': hex(esp),
                       'person': hex(edi), 'time': time.time()}
                if exc_addr != runtime_targets[ID_SITE]:
                    # The resolver entry: the id argument is at [ESP+4] (the
                    # caller's pushed pointer), not at [ESP].
                    try:
                        arg = struct.unpack('<I', mem_read(ph, esp + 4, 4))[0]
                        hit['id_argument'] = read_c_string(ph, arg)
                    except Exception as exc:
                        hit['read_error'] = repr(exc)
                else:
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
                k.ContinueDebugEvent(ev.pid, ev.tid, CONT); continue
            # EVERY debug event must be continued, not only the exception ones:
            # a CREATE_THREAD / LOAD_DLL / CREATE_PROCESS event that is left
            # uncontinued leaves the debuggee SUSPENDED, which shows up as a
            # window that never renders. The probe attaches while the game is
            # still starting up, so its startup events arrive in this loop.
            # A non-breakpoint exception is passed through to the debuggee
            # (DBG_EXCEPTION_NOT_HANDLED); continuing it as handled would change
            # the game's own SEH control flow.
            k.ContinueDebugEvent(ev.pid, ev.tid,
                                 NOT_HANDLED if (code == DEBUG_EVENT_CODE
                                                  and exc_code not in BREAKS
                                                  and exc_code not in SINGLE_BREAKS)
                                 else CONT)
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
    # CENSUS 2: after the drive (the level IS loaded) - what appeared?
    try:
        result['census_after_drive'] = census(ph, pid, 'after-drive')
    except Exception as exc:
        result['census_after_drive'] = {'error': repr(exc)}
    # RECORD READ: dump the client memory around the census hits, so the
    # delivered id's own record (and the appearance descriptor in it) can be
    # read. Read-only.
    try:
        after_census = result.get('census_after_drive') or {}
        targets = []
        for needle, entries in (after_census.get('hits') or {}).items():
            for entry in entries:
                try:
                    targets.append((needle, int(entry['address'], 16)))
                except Exception:
                    pass
        result['record_dumps'] = [{'needle': needle, **dump_around(ph, address)}
                                   for needle, address in targets[:12]]
    except Exception as exc:
        result['record_dumps'] = {'error': repr(exc)}
    result['drive_result'] = drive_result
    result['debug_event_counts'] = event_counts
    result['loaded_modules'] = loaded_modules[:40]
    result['load_dll_errors'] = load_dll_errors[:8]
    result['armed_at_module_load'] = armed_at_module_load
    result['debug_exception_counts'] = exception_counts
    result['debug_exception_addresses'] = dict(
        sorted(exception_addresses.items(), key=lambda kv: -kv[1])[:12])
    result['hits'] = hits
    ids = [h.get('person_id') for h in hits if h.get('person_id')]
    lowered = [i.lower() for i in ids]
    result['observed_ids'] = ids
    resolver_hits = [h for h in hits if h.get('site_role') == 'resolver-entry-control']
    id_hits = [h for h in hits if h.get('site_role') == 'id-call']
    result['resolver_entry_hits'] = len(resolver_hits)
    result['id_call_hits'] = len(id_hits)
    result['site_reached'] = bool(resolver_hits)
    result['read_zero_interpretation'] = (
        'no hits at all: the DRIVE did not reach the appearance load (a drive '
        'failure, not a finding)' if not hits else
        ('resolver-entry fired but no id hit: the id read failed' if resolver_hits and not id_hits
         else 'both sites fired'))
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
