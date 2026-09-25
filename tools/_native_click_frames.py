import ctypes, sys, time, hashlib
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); hwnd=62982574; pid=24948
u.GetForegroundWindow.restype=ctypes.c_void_p; u.ClientToScreen.argtypes=[ctypes.c_void_p,ctypes.POINTER(wintypes.POINT)]
def check():
 fg=u.GetForegroundWindow(); p=ctypes.c_ulong(); title=''; 
 if fg: u.GetWindowThreadProcessId(fg,ctypes.byref(p)); t=ctypes.create_unicode_buffer(256); u.GetWindowTextW(fg,t,256); title=t.value
 assert fg and int(fg)==hwnd and p.value==pid and title.startswith('GoldenLand'),(int(fg) if fg else None,p.value,title)
def shot(path):
 r=wintypes.RECT(); assert u.GetWindowRect(hwnd,ctypes.byref(r)); assert r.right>r.left and r.bottom>r.top; im=ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True); im.save(path); return hashlib.sha256(im.tobytes()).hexdigest()
u.SetForegroundWindow(hwnd); time.sleep(.15); check(); print('before',shot(sys.argv[1]))
p=wintypes.POINT(int(sys.argv[3]),int(sys.argv[4])); assert u.ClientToScreen(hwnd,ctypes.byref(p)); u.SetCursorPos(p.x,p.y); u.mouse_event(2,0,0,0,0); u.mouse_event(4,0,0,0,0)
for i in range(1,6):
 time.sleep(.25); check(); print('frame',i,shot(f'{sys.argv[2]}-{i}.png'))
