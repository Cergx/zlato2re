import ctypes, sys, time
from ctypes import wintypes
from PIL import ImageGrab
u = ctypes.WinDLL('user32', use_last_error=True)
hwnd, pid = 16125160, 20468
u.GetForegroundWindow.restype = ctypes.c_void_p
u.ClientToScreen.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.POINT)]
def check():
    fg = u.GetForegroundWindow(); p = ctypes.c_ulong(); u.GetWindowThreadProcessId(fg, ctypes.byref(p)); t = ctypes.create_unicode_buffer(256); u.GetWindowTextW(fg,t,256)
    assert int(fg)==hwnd and p.value==pid and t.value.startswith('GoldenLand'), (int(fg),p.value,t.value)
u.SetForegroundWindow(hwnd); time.sleep(.15); check()
r = wintypes.RECT(); u.GetWindowRect(hwnd, ctypes.byref(r)); ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[1])
p = wintypes.POINT(int(sys.argv[3]), int(sys.argv[4])); assert u.ClientToScreen(hwnd,ctypes.byref(p)); u.SetCursorPos(p.x,p.y); u.mouse_event(2,0,0,0,0); u.mouse_event(4,0,0,0,0); time.sleep(.4); check()
r = wintypes.RECT(); u.GetWindowRect(hwnd, ctypes.byref(r)); ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[2]); print('PASS',sys.argv[1],sys.argv[2])
