import ctypes,sys,time,json
from ctypes import wintypes
from PIL import ImageGrab
u=ctypes.WinDLL('user32',use_last_error=True); h=16125160; pid=20468
u.SetForegroundWindow(h); time.sleep(.15)
def owner():
 f=u.GetForegroundWindow(); p=wintypes.DWORD(); t=ctypes.create_unicode_buffer(256)
 if f: u.GetWindowThreadProcessId(f,ctypes.byref(p)); u.GetWindowTextW(f,t,256)
 return {'hwnd':int(f) if f else None,'pid':p.value,'title':t.value}
def good(x): return x['hwnd']==h and x['pid']==pid and x['title'].startswith('GoldenLand')
r=wintypes.RECT(); u.GetWindowRect(h,ctypes.byref(r)); before=owner(); assert good(before),before
ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[1])
u.keybd_event(0,0x02,0,0); u.keybd_event(0,0x02,2,0); time.sleep(.25)
after=owner(); result={'method':'keybd_event scan code DIK_1','before':before,'after':after,'captured':False}
if good(after): ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom),all_screens=True).save(sys.argv[2]); result['captured']=True
with open(sys.argv[3],'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
