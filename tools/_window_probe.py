import ctypes
import sys
u = ctypes.windll.user32
foreground = u.GetForegroundWindow()
rows = []
F = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def cb(hwnd, _):
    pid = ctypes.c_ulong()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    title = ctypes.create_unicode_buffer(256)
    u.GetWindowTextW(hwnd, title, 256)
    if title.value and (pid.value in ((int(sys.argv[1]),) if len(sys.argv) > 1 else (20468, 34408)) or hwnd == foreground):
        rows.append((int(hwnd), pid.value, bool(u.IsWindowVisible(hwnd)), title.value))
    return True
u.EnumWindows(F(cb), 0)
print('foreground', int(foreground))
for row in rows:
    print(row)
