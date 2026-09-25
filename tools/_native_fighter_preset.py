import ctypes,sys,time,json
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); h=16125160; pid=20468
u.SetForegroundWindow(h); time.sleep(.15)
def owner():
 f=u.GetForegroundWindow(); p=wintypes.DWORD(); t=ctypes.create_unicode_buffer(256)
 if f: u.GetWindowThreadProcessId(f,ctypes.byref(p)); u.GetWindowTextW(f,t,256)
 return {'hwnd':int(f) if f else None,'pid':p.value,'title':t.value}
def alive():
 p=wintypes.DWORD(); tid=u.GetWindowThreadProcessId(h,ctypes.byref(p)); return bool(u.IsWindow(h)),p.value,tid
class PT(ctypes.Structure): _fields_=[('x',wintypes.LONG),('y',wintypes.LONG)]
class MI(ctypes.Structure): _fields_=[('dx',wintypes.LONG),('dy',wintypes.LONG),('mouseData',wintypes.DWORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('extra',ctypes.POINTER(wintypes.ULONG))]
class IN(ctypes.Structure): _fields_=[('type',wintypes.DWORD),('mi',MI)]
u.ClientToScreen.argtypes=[wintypes.HWND,ctypes.POINTER(PT)]; u.SetCursorPos.argtypes=[wintypes.INT,wintypes.INT]; u.SendInput.argtypes=[wintypes.UINT,ctypes.POINTER(IN),wintypes.INT]
r=wintypes.RECT(); u.GetWindowRect(h,ctypes.byref(r)); before=owner(); assert before['hwnd']==h and before['pid']==pid
ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[1])
pt=PT(300,722); u.ClientToScreen(h,ctypes.byref(pt)); u.SetCursorPos(pt.x,pt.y)
for flags in (2,4):
 x=IN(0,MI(0,0,0,flags,0,None)); u.SendInput(1,ctypes.byref(x),ctypes.sizeof(IN))
time.sleep(.5); iswin,owner_pid,tid=alive(); after=owner(); result={'target':'hero_generator_fighter','client':[300,722],'screen':[pt.x,pt.y],'before_foreground':before,'after_foreground':after,'is_window':iswin,'owner_pid':owner_pid,'owner_thread':tid,'captured':False}
if iswin:
 u.GetWindowRect(h,ctypes.byref(r)); ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[2]); result['captured']=True
with open(sys.argv[3],'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
