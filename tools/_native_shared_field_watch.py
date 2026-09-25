import ctypes as C, ctypes.wintypes as W, json, struct, sys, time
ps = C.WinDLL('psapi', use_last_error=True)

k = C.WinDLL('kernel32', use_last_error=True)
DEBUG_ONLY_THIS_PROCESS = 0x00000002
DEBUG_EVENT = 1
CREATE_PROCESS = 3
CREATE_THREAD = 2
EXC_SINGLE = 0x80000004
EXC_SINGLE_CODES = (0x80000004, 0x4000001E)
EXC_BREAK_CODES = (0x80000003, 0x4000001F)
EXC_DEBUG_CODES = EXC_SINGLE_CODES + EXC_BREAK_CODES
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
WATCHES = (0x0046D858, 0x0046D85C, 0x0046D860, 0x0046D864)
EXEC_TARGET = 0x14012CC0

class STARTUPINFOW(C.Structure):
    _fields_ = [('cb', W.DWORD), ('reserved', W.LPWSTR), ('desktop', W.LPWSTR), ('title', W.LPWSTR), ('x', W.DWORD), ('y', W.DWORD), ('xsize', W.DWORD), ('ysize', W.DWORD), ('xcount', W.DWORD), ('ycount', W.DWORD), ('fill', W.DWORD), ('flags', W.DWORD), ('show', W.WORD), ('reserved2', W.WORD), ('reserved_ptr', C.POINTER(W.BYTE)), ('stdin', W.HANDLE), ('stdout', W.HANDLE), ('stderr', W.HANDLE)]
class PROCESS_INFORMATION(C.Structure):
    _fields_ = [('process', W.HANDLE), ('thread', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
class EV(C.Structure):
    _fields_ = [('code', W.DWORD), ('pid', W.DWORD), ('tid', W.DWORD), ('pad', C.c_ubyte * 4), ('u', C.c_ubyte * 160)]

k.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR, C.POINTER(STARTUPINFOW), C.POINTER(PROCESS_INFORMATION)]
k.CreateProcessW.restype = W.BOOL
k.WaitForDebugEvent.argtypes = [C.POINTER(EV), W.DWORD]; k.WaitForDebugEvent.restype = W.BOOL
k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
k.OpenThread.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenThread.restype = W.HANDLE
k.Wow64GetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64GetThreadContext.restype = W.BOOL
k.Wow64SetThreadContext.argtypes = [W.HANDLE, C.c_void_p]; k.Wow64SetThreadContext.restype = W.BOOL
k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]; k.ReadProcessMemory.restype = W.BOOL
k.DebugSetProcessKillOnExit.argtypes = [W.BOOL]
ps.EnumProcessModulesEx.argtypes = [W.HANDLE, C.POINTER(C.c_void_p), W.DWORD, C.POINTER(W.DWORD), W.DWORD]
ps.EnumProcessModulesEx.restype = W.BOOL
ps.GetModuleFileNameExW.argtypes = [W.HANDLE, C.c_void_p, C.POINTER(W.WCHAR), W.DWORD]
ps.GetModuleFileNameExW.restype = W.DWORD
k.CloseHandle.argtypes = [W.HANDLE]
k.DebugSetProcessKillOnExit.argtypes = [W.BOOL]

def set_watch(tid, status):
    th = k.OpenThread(0x1FFFFF, False, tid)
    if not th:
        status.append({'tid': int(tid), 'ok': False, 'stage': 'OpenThread', 'error': int(C.get_last_error())}); return False
    try:
        ctx = C.create_string_buffer(716); struct.pack_into('<I', ctx, 0, 0x10010)
        if not k.Wow64GetThreadContext(th, ctx):
            status.append({'tid': int(tid), 'ok': False, 'stage': 'GetContext', 'error': int(C.get_last_error())}); return False
        for index, address in enumerate(WATCHES):
            struct.pack_into('<I', ctx, 4 + index * 4, address)
        struct.pack_into('<I', ctx, 20, 0)
        struct.pack_into('<I', ctx, 24, 0xDDDD0055)
        ok = bool(k.Wow64SetThreadContext(th, ctx))
        status.append({'tid': int(tid), 'ok': ok, 'stage': 'SetContext', 'error': int(C.get_last_error()) if not ok else 0})
        return ok
    finally:
        k.CloseHandle(th)

def read_bytes(ph, addr, n):
    b = C.create_string_buffer(n); got = C.c_size_t()
    return bytes(b.raw[:got.value]).hex() if k.ReadProcessMemory(ph, C.c_void_p(addr), b, n, C.byref(got)) else ''
def read_exact(ph, addr, n):
    b = C.create_string_buffer(n); got = C.c_size_t()
    ok = bool(k.ReadProcessMemory(ph, C.c_void_p(addr), b, n, C.byref(got))) and got.value == n
    return (bytes(b.raw[:got.value]).hex() if ok else ''), ok
def pointer_hop(ph, address):
    data, ok = read_exact(ph, address, 4)
    value = int.from_bytes(bytes.fromhex(data), 'little') if ok else 0
    return {'address': hex(address), 'bytes': data, 'ok': ok, 'value': hex(value) if ok else None}
def pointer_chain(ph, global_address, data, ok):
    root = {'address': hex(global_address), 'bytes': data, 'ok': ok, 'value': None}
    if not ok:
        return {'root': root, 'vtable': None, 'slot0': None}
    root_value = int.from_bytes(bytes.fromhex(data), 'little')
    root['value'] = hex(root_value)
    if not root_value:
        return {'root': root, 'vtable': None, 'slot0': None}
    vtable = pointer_hop(ph, root_value)
    slot0 = pointer_hop(ph, int(vtable['value'], 16)) if vtable['ok'] and vtable['value'] != '0x0' else None
    return {'root': root, 'vtable': vtable, 'slot0': slot0}
def object_slot(ph, global_address, offset):
    root = pointer_hop(ph, global_address)
    if not root['ok'] or root['value'] == '0x0':
        return {'root': root, 'vtable': None, 'slot': None}
    vtable = pointer_hop(ph, int(root['value'], 16))
    if not vtable['ok'] or vtable['value'] == '0x0':
        return {'root': root, 'vtable': vtable, 'slot': None}
    slot = pointer_hop(ph, int(vtable['value'], 16) + offset)
    return {'root': root, 'vtable': vtable, 'slot': slot}
def nested_slot(ph, global_address, member_offset, slot_offset):
    root = pointer_hop(ph, global_address)
    if not root['ok'] or root['value'] == '0x0':
        return {'root': root, 'member': None, 'vtable': None, 'slot': None}
    member = pointer_hop(ph, int(root['value'], 16) + member_offset)
    if not member['ok'] or member['value'] == '0x0':
        return {'root': root, 'member': member, 'vtable': None, 'slot': None}
    vtable = pointer_hop(ph, int(member['value'], 16))
    if not vtable['ok'] or vtable['value'] == '0x0':
        return {'root': root, 'member': member, 'vtable': vtable, 'slot': None}
    slot = pointer_hop(ph, int(vtable['value'], 16) + slot_offset)
    return {'root': root, 'member': member, 'vtable': vtable, 'slot': slot}
def module_snapshot(ph):
    arr = (C.c_void_p * 128)(); needed = W.DWORD()
    ok = bool(ps.EnumProcessModulesEx(ph, arr, C.sizeof(arr), C.byref(needed), 3))
    if not ok: return {'ok': False, 'error': int(C.get_last_error()), 'modules': []}
    out = []
    for i in range(min(needed.value // C.sizeof(C.c_void_p), 128)):
        buf = C.create_unicode_buffer(32768)
        ps.GetModuleFileNameExW(ph, arr[i], buf, len(buf))
        out.append({'base': hex(int(arr[i]) & 0xffffffff), 'path': buf.value})
    return {'ok': True, 'error': 0, 'modules': out}

def main():
    exe = sys.argv[1] if len(sys.argv) > 1 else r'G:\goldenLand2\game\GoldenLand.exe'
    cwd = sys.argv[2] if len(sys.argv) > 2 else r'G:\goldenLand2\game'
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
    arm_after = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    enable_watch = len(sys.argv) <= 4 or sys.argv[4] == 'watch'
    si = STARTUPINFOW(); si.cb = C.sizeof(si); pi = PROCESS_INFORMATION()
    cmd = C.create_unicode_buffer('"' + exe + '"')
    assert k.CreateProcessW(exe, cmd, None, None, False, DEBUG_ONLY_THIS_PROCESS, None, cwd, C.byref(si), C.byref(pi)), C.get_last_error()
    status = []; hits = []; watched = set(); pending_exec = set(); events = {}; exceptions = {}; exception_addresses = {}; load_bases = []; av_modules = []; image_base = None; initial_tid = None; watch_armed = False; end = time.time() + seconds
    try:
        while time.time() < end:
            ev = EV()
            if not k.WaitForDebugEvent(C.byref(ev), 100): continue
            code = int(ev.code); raw = bytes(ev.u); events[str(code)] = events.get(str(code), 0) + 1
            if code == DEBUG_EVENT:
                ex = struct.unpack_from('<I', raw, 0)[0]; exceptions[hex(ex)] = exceptions.get(hex(ex), 0) + 1
                addr32 = struct.unpack_from('<I', raw, 12)[0]; addr64 = struct.unpack_from('<Q', raw, 16)[0]
                key = hex(addr64 or addr32); exception_addresses[key] = exception_addresses.get(key, 0) + 1
                if ex == 0xC0000005 and not av_modules:
                    av_modules = module_snapshot(pi.process)
            if code == CREATE_PROCESS:
                image_base = struct.unpack_from('<Q', raw, 24)[0]
                initial_tid = int(ev.tid)
                watched.add(initial_tid)
                if enable_watch and watch_armed: set_watch(initial_tid, status)
            elif code == CREATE_THREAD:
                watched.add(int(ev.tid))
                if enable_watch and watch_armed: set_watch(ev.tid, status)
            if code == 6:
                load_bases.append(hex(struct.unpack_from('<Q', raw, 8)[0]))
                if enable_watch and not watch_armed and len(load_bases) >= arm_after:
                    watch_armed = True
                    for tid in watched: set_watch(tid, status)
            if code == DEBUG_EVENT and struct.unpack_from('<I', raw, 0)[0] in EXC_DEBUG_CODES:
                th = k.OpenThread(0x1FFFFF, False, ev.tid); ctx = C.create_string_buffer(716); struct.pack_into('<I', ctx, 0, 0x1003F)
                if th and k.Wow64GetThreadContext(th, ctx):
                    eip = struct.unpack_from('<I', ctx, 184)[0]; dr6 = struct.unpack_from('<I', ctx, 20)[0]
                    if ev.tid in pending_exec:
                        pending_exec.remove(ev.tid)
                        eflags = struct.unpack_from('<I', ctx, 192)[0] & ~0x100
                        copied = read_bytes(pi.process, 0x46D8A0, 24)
                        server_callback, server_callback_ok = read_exact(pi.process, 0x46D824, 4)
                        client_callback, client_callback_ok = read_exact(pi.process, 0x46D844, 4)
                        postcopy_469a08, postcopy_469a08_ok = read_exact(pi.process, 0x469A08, 4)
                        postcopy_454a48, postcopy_454a48_ok = read_exact(pi.process, 0x454A48, 4)
                        postcopy_46d800, postcopy_46d800_ok = read_exact(pi.process, 0x46D800, 4)
                        postcopy_chains = {'469a08': pointer_chain(pi.process, 0x469A08, postcopy_469a08, postcopy_469a08_ok), '454a48': pointer_chain(pi.process, 0x454A48, postcopy_454a48, postcopy_454a48_ok), '46d800': pointer_chain(pi.process, 0x46D800, postcopy_46d800, postcopy_46d800_ok)}
                        server_dispatch = object_slot(pi.process, 0x14088DC4, 0x20)
                        initializer_global, initializer_global_ok = read_exact(pi.process, 0x14088DA8, 4)
                        service_result_db4, service_result_db4_ok = read_exact(pi.process, 0x14088DB4, 4)
                        service_result_db0, service_result_db0_ok = read_exact(pi.process, 0x14088DB0, 4)
                        service_chain = nested_slot(pi.process, 0x140891BC, 0x10, 0x10)
                        host_slot_cc = object_slot(pi.process, 0x140891BC, 0xCC)
                        post_eax = struct.unpack_from('<I', ctx, 176)[0]
                        allocated_vtable = pointer_hop(pi.process, post_eax) if post_eax else None
                        allocated_object_bytes = read_bytes(pi.process, post_eax, 0x30) if post_eax else ''
                        hits.append({'kind': 'execute_after', 'target': hex(EXEC_TARGET), 'tid': int(ev.tid), 'eip_after': hex(eip), 'post_eax': hex(post_eax), 'allocated_vtable': allocated_vtable, 'allocated_object_bytes': allocated_object_bytes, 'service_result_14088db4': service_result_db4, 'service_result_14088db4_ok': service_result_db4_ok, 'service_result_14088db0': service_result_db0, 'service_result_14088db0_ok': service_result_db0_ok, 'service_chain_140891bc': service_chain, 'host_slot_cc_140891bc': host_slot_cc, 'copied_slots': copied, 'server_callback': server_callback, 'server_callback_ok': server_callback_ok, 'client_callback': client_callback, 'client_callback_ok': client_callback_ok, 'callback_ptrs_46d824_46d844': server_callback + client_callback, 'postcopy_roots': {'469a08': pointer_chain(pi.process, 0x469A08, postcopy_469a08, postcopy_469a08_ok), '454a48': pointer_chain(pi.process, 0x454A48, postcopy_454a48, postcopy_454a48_ok), '46d800': pointer_chain(pi.process, 0x46D800, postcopy_46d800, postcopy_46d800_ok)}})
                        struct.pack_into('<I', ctx, 192, eflags); struct.pack_into('<I', ctx, 20, 0); struct.pack_into('<I', ctx, 24, 0xDDDD0055); k.Wow64SetThreadContext(th, ctx)
                    else:
                        if dr6 & 0xF:
                            fired = [index for index in range(4) if dr6 & (1 << index)]
                            module = 'Client.dll' if 0x12000000 <= eip < 0x12100000 else ('Server.dll' if 0x14000000 <= eip < 0x14100000 else ('GoldenLand.exe' if 0x00400000 <= eip < 0x00450000 else 'unknown'))
                            hits.append({'kind': 'write', 'tid': int(ev.tid), 'eip_after': hex(eip), 'module': module, 'dr6': hex(dr6), 'fired_dr': fired, 'eax': hex(struct.unpack_from('<I', ctx, 176)[0]), 'ebx': hex(struct.unpack_from('<I', ctx, 164)[0]), 'ebp': hex(struct.unpack_from('<I', ctx, 180)[0]), 'esp': hex(struct.unpack_from('<I', ctx, 196)[0]), 'edi': hex(struct.unpack_from('<I', ctx, 156)[0]), 'stack': read_bytes(pi.process, struct.unpack_from('<I', ctx, 196)[0], 32), 'near_eip': read_bytes(pi.process, eip - 8, 16), 'fields': {hex(address): read_bytes(pi.process, address, 4) for address in WATCHES}, 'time': time.time()})
                            struct.pack_into('<I', ctx, 20, 0)
                            struct.pack_into('<I', ctx, 24, 0xDDDD0055)
                            k.Wow64SetThreadContext(th, ctx)
                        if False and dr6 & 2:
                            esp = struct.unpack_from('<I', ctx, 196)[0]; return_address, return_address_ok = read_exact(pi.process, esp, 4)
                            ecx = struct.unpack_from('<I', ctx, 172)[0]; ecx_210c, ecx_210c_ok = read_exact(pi.process, ecx + 0x210c, 4)
                            edx = struct.unpack_from('<I', ctx, 168)[0]; service_slot_10 = pointer_hop(pi.process, edx + 0x10) if edx else None
                            service_result_db4, service_result_db4_ok = read_exact(pi.process, 0x14088DB4, 4); service_result_db0, service_result_db0_ok = read_exact(pi.process, 0x14088DB0, 4)
                            host_root = pointer_hop(pi.process, 0x140891BC); host_base = int(host_root['value'], 16) if host_root['ok'] else 0; host_slot_44 = pointer_hop(pi.process, host_base + 0x44) if host_base else None; host_slot_48 = pointer_hop(pi.process, host_base + 0x48) if host_base else None; host_slot_cc = pointer_hop(pi.process, host_base + 0xCC) if host_base else None; state_cb_e0 = pointer_hop(pi.process, 0x46C2E0); state_cb_dc = pointer_hop(pi.process, 0x46C2DC)
                            callback_object_44 = pointer_hop(pi.process, 0x46D840 + 0x44); callback_object_48 = pointer_hop(pi.process, 0x46D840 + 0x48)
                            hits.append({'kind': 'execute', 'target': hex(EXEC_TARGET), 'tid': int(ev.tid), 'eip': hex(eip), 'eip_after': hex(eip), 'eax': hex(struct.unpack_from('<I', ctx, 176)[0]), 'ecx': hex(ecx), 'edx': hex(edx), 'service_slot_10': service_slot_10, 'host_slot_44_140891bc': host_slot_44, 'host_slot_44_object_vtable': host_slot_44_object_vtable, 'host_slot_48_140891bc': host_slot_48, 'host_slot_cc_140891bc': host_slot_cc, 'state_cb_e0_46c2e0': state_cb_e0, 'state_cb_dc_46c2dc': state_cb_dc, 'callback_object_44': callback_object_44, 'callback_object_48': callback_object_48, 'service_result_14088db4': service_result_db4, 'service_result_14088db0': service_result_db0, 'eflags': hex(struct.unpack_from('<I', ctx, 192)[0]), 'dr6': hex(dr6), 'esp': hex(esp), 'stack': read_bytes(pi.process, esp, 16), 'return_address': return_address, 'return_address_ok': return_address_ok, 'field': read_bytes(pi.process, WATCH, 4), 'time': time.time()})
            continuation = DBG_CONTINUE
            if code == DEBUG_EVENT and struct.unpack_from('<I', raw, 0)[0] not in (*EXC_BREAK_CODES, *EXC_SINGLE_CODES):
                continuation = DBG_EXCEPTION_NOT_HANDLED
            k.ContinueDebugEvent(ev.pid, ev.tid, continuation)
            if len(hits) >= 32: break
        initial_ok = any(x.get('tid') == initial_tid and x.get('ok') for x in status)
        print(json.dumps({'pid': int(pi.pid), 'image_base': hex(image_base or 0), 'initial_thread': initial_tid, 'initial_watch_ok': initial_ok, 'watch_enabled': enable_watch, 'arm_after_loads': arm_after, 'watch_armed': watch_armed, 'watches': [hex(x) for x in WATCHES], 'watch': [hex(x) for x in WATCHES], 'events': events, 'exceptions': exceptions, 'exception_addresses': exception_addresses, 'load_bases': load_bases, 'modules': module_snapshot(pi.process), 'av_modules': av_modules, 'hits': hits, 'watch_status': status, 'threads_watched': sorted(watched)}, indent=2))
    finally:
        k.TerminateProcess(pi.process, 0); k.CloseHandle(pi.thread); k.CloseHandle(pi.process)

if __name__ == '__main__': main()
