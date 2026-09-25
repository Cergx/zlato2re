import ctypes,sys,time
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True)
WNDENUM=ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
u.GetWindowTextLengthW.argtypes=[ctypes.c_void_p];u.GetWindowTextLengthW.restype=ctypes.c_int
u.GetWindowTextW.argtypes=[ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_int];u.GetWindowTextW.restype=ctypes.c_int
u.EnumWindows.argtypes=[WNDENUM,ctypes.c_void_p]
f=ctypes.c_void_p()
u.GetForegroundWindow.restype=ctypes.c_void_p
def cb(h,l):
 n=u.GetWindowTextLengthW(h);b=ctypes.create_unicode_buffer(n+1);u.GetWindowTextW(h,b,n+1)
 if 'GoldenLand' in b.value:f.value=h;return False
 return True
u.EnumWindows(WNDENUM(cb),0);assert f.value
class R(ctypes.Structure):_fields_=[('l',ctypes.c_long),('t',ctypes.c_long),('r',ctypes.c_long),('b',ctypes.c_long)]
class P(ctypes.Structure):_fields_=[('x',ctypes.c_long),('y',ctypes.c_long)]
u.ClientToScreen.argtypes=[ctypes.c_void_p,ctypes.POINTER(P)];u.ClientToScreen.restype=ctypes.c_bool
p=P(0,0);assert u.ClientToScreen(f,ctypes.byref(p));print('client_origin',p.x,p.y)
r=R();u.GetWindowRect(f,ctypes.byref(r));print('hwnd',f.value,'rect',r.l,r.t,r.r,r.b)
if len(sys.argv)>1 and sys.argv[1]=='shot':
 assert u.GetForegroundWindow()==f.value,'GoldenLand is not foreground';ImageGrab.grab(bbox=(r.l,r.t,r.r,r.b),all_screens=True).save(sys.argv[2]);print('shot',sys.argv[2])
elif len(sys.argv)>1 and sys.argv[1]=='click':
 x,y=map(int,sys.argv[2:4]);u.SetForegroundWindow(f);assert u.GetForegroundWindow()==f.value,'GoldenLand is not foreground';u.SetCursorPos(p.x+x,p.y+y);u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0);print('click',p.x+x,p.y+y)
elif len(sys.argv)>1 and sys.argv[1]=='keys':
 u.SetForegroundWindow(f);assert u.GetForegroundWindow()==f.value,'GoldenLand is not foreground'
 for k in map(int,sys.argv[2:]):
  if k==27:u.keybd_event(0,1,8,0);u.keybd_event(0,1,10,0)
  else:u.keybd_event(k,0,0,0);u.keybd_event(k,0,2,0)
  time.sleep(.15)
 assert u.GetForegroundWindow()==f.value,'GoldenLand lost foreground after input'
