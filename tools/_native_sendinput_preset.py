import ctypes,sys,time,json
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); h=16125160; pid=20468
u.GetForegroundWindow.restype=ctypes.c_void_p
def owner():
 f=u.GetForegroundWindow(); p=ctypes.c_ulong(); t=ctypes.create_unicode_buffer(256)
 if f: u.GetWindowThreadProcessId(f,ctypes.byref(p)); u.GetWindowTextW(f,t,256)
 return {'hwnd':int(f) if f else None,'pid':p.value,'title':t.value}
def good(x): return x['hwnd']==h and x['pid']==pid and x['title'].startswith('GoldenLand')
class MI(ctypes.Structure): _fields_=[('dx',wintypes.LONG),('dy',wintypes.LONG),('mouseData',wintypes.DWORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('extra',ctypes.POINTER(wintypes.ULONG))]
class IN(ctypes.Structure): _fields_=[('type',wintypes.DWORD),('mi',MI)]
u.SetCursorPos.argtypes=[wintypes.INT,wintypes.INT]; u.SendInput.argtypes=[wintypes.UINT,ctypes.POINTER(IN),wintypes.INT]
u.SetForegroundWindow(h); time.sleep(.1); before=owner(); assert good(before),before
r=wintypes.RECT(); u.GetWindowRect(h,ctypes.byref(r)); ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[1])
u.SetCursorPos(r.left+114,r.top+722)
for flags in (2,4):
 x=IN(0,MI(0,0,0,flags,0,None)); assert u.SendInput(1,ctypes.byref(x),ctypes.sizeof(IN))==1
time.sleep(.2); after=owner(); result={'method':'SendInput left click','target':'hero_generator_preset_1','client':(114,722),'before':before,'after':after,'captured':False}
if good(after): ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[2]); result['captured']=True
with open(sys.argv[3],'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
