import ctypes,sys,time,json
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); hwnd=16125160; pid=20468
u.GetForegroundWindow.restype=ctypes.c_void_p
def owner():
 fg=u.GetForegroundWindow(); p=ctypes.c_ulong(); t=ctypes.create_unicode_buffer(256)
 if fg: u.GetWindowThreadProcessId(fg,ctypes.byref(p)); u.GetWindowTextW(fg,t,256)
 return {'hwnd':int(fg) if fg else None,'pid':p.value,'title':t.value}
def valid(x): return x['hwnd']==hwnd and x['pid']==pid and x['title'].startswith('GoldenLand')
def shot(path):
 r=wintypes.RECT(); assert u.GetWindowRect(hwnd,ctypes.byref(r)); ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(path)
u.SetForegroundWindow(hwnd); time.sleep(.1); before=owner(); assert valid(before),before
u.keybd_event(0,0x1c,0,0); u.keybd_event(0,0x1c,2,0)
after=owner(); result={'before':before,'after_key':after,'captured':False}
if valid(after): shot(sys.argv[1]); result['captured']=True
with open(sys.argv[2],'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
