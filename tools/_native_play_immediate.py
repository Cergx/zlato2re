import ctypes,sys,time,json
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); hwnd=16125160; pid=20468
u.GetForegroundWindow.restype=ctypes.c_void_p; u.ClientToScreen.argtypes=[ctypes.c_void_p,ctypes.POINTER(wintypes.POINT)]
def owner():
 fg=u.GetForegroundWindow(); p=ctypes.c_ulong(); title=ctypes.create_unicode_buffer(256)
 if fg: u.GetWindowThreadProcessId(fg,ctypes.byref(p)); u.GetWindowTextW(fg,title,256)
 return {'hwnd':int(fg) if fg else None,'pid':p.value,'title':title.value}
def valid(o): return o['hwnd']==hwnd and o['pid']==pid and o['title'].startswith('GoldenLand')
def shot(path):
 r=wintypes.RECT(); assert u.GetWindowRect(hwnd,ctypes.byref(r)); assert r.right>r.left and r.bottom>r.top; ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(path)
u.SetForegroundWindow(hwnd); time.sleep(.1); before=owner(); assert valid(before),before
p=wintypes.POINT(765,145); assert u.ClientToScreen(hwnd,ctypes.byref(p)); u.SetCursorPos(p.x,p.y); u.mouse_event(2,0,0,0,0); u.mouse_event(4,0,0,0,0)
after=owner(); result={'before':before,'after_click':after,'captured':False}
if valid(after): shot(sys.argv[1]); result['captured']=True
with open(sys.argv[2],'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
