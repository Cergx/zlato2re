import ctypes, sys, time
from ctypes import wintypes
from PIL import ImageGrab
u = ctypes.WinDLL('user32', use_last_error=True)
hwnd = 16125160
u.GetForegroundWindow.restype = ctypes.c_void_p
u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
for attempt in range(3):
    u.SetForegroundWindow(hwnd)
    time.sleep(0.15)
    fg = u.GetForegroundWindow()
    pid = ctypes.c_ulong()
    u.GetWindowThreadProcessId(fg, ctypes.byref(pid))
    title = ctypes.create_unicode_buffer(256)
    u.GetWindowTextW(fg, title, 256)
    print('attempt', attempt + 1, 'foreground', int(fg), 'pid', pid.value, 'title', repr(title.value), flush=True)
    if int(fg) == hwnd and pid.value == 20468 and title.value.startswith('GoldenLand'):
        r = wintypes.RECT()
        u.GetWindowRect(hwnd, ctypes.byref(r))
        ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom), all_screens=True).save(sys.argv[1])
        print('captured', sys.argv[1], flush=True)
        raise SystemExit(0)
raise SystemExit('GoldenLand did not retain foreground')
