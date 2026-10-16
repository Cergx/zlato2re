from pathlib import Path
import ast,time,ctypes as C,ctypes.wintypes as W,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration945-p382/drive.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='x' for t in n.targets) and isinstance(n.value,ast.IfExp):n.value=ast.parse('0 if point[0]<80 else 1023 if point[0]>944 else 512',mode='eval').body
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='y' for t in n.targets) and isinstance(n.value,ast.IfExp):n.value=ast.parse('0 if point[1]<70 else 719 if point[1]>550 else 300',mode='eval').body
# Preserve the during-edge origin, not only the later centered mouse sample.
for n in ast.walk(tree):
 if isinstance(n,ast.For) and ast.unparse(n.target)=='attempt':
  i=next(i for i,b in enumerate(n.body) if isinstance(b,ast.Expr) and ast.unparse(b.value).startswith('controller.driver._hover(hwnd, x, y'))
  n.body[i+1:i+1]=ast.parse("edge_state=state('pan-during-edge');events.append({'kind':'during-viewport-edge','state':edge_state});save()").body
state_fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='state')
i=next(i for i,n in enumerate(state_fn.body) if isinstance(n,ast.Expr) and ast.unparse(n.value).startswith('states.append('))
state_fn.body[i:i]=ast.parse("manager=u(0x14088e00);r['characteristics']={'pointer':hex(manager),'vtable':hex(u(manager)),'vtable_raw':read(u(manager),0x24).hex(),'cache_key':u(manager+0x14),'scalar60':u(manager+0x60),'modeC':u(manager+0xc),'modifier17C':u(manager+0x17c),'raw_intelligence_D0':u(manager+0xd0),'modifier1EC':u(manager+0x1ec)}").body
namespace={'__file__':str(source)};exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),namespace);base_navigate=namespace['navigate']
def navigate(g):
 controller=g['controller'];original_hover=controller.driver._hover;U=g['U']
 from automation.render_capture import _MOUSEINPUT
 U.SendInput.argtypes=[W.UINT,C.c_void_p,C.c_int];U.SendInput.restype=W.UINT
 def native_hover(hwnd,x,y,seconds=8):
  assert U.GetForegroundWindow()==hwnd
  original_hover(hwnd,x,y,seconds=0)
  event=controller.driver._INPUT();event.type=0;event.mi=_MOUSEINPUT(1 if x<1023 else -1,0,0,1,0,0)
  assert U.SendInput(1,C.pointer(event),C.sizeof(event))==1
  original_hover(hwnd,x,y,seconds=0);time.sleep(seconds)
  return {'key':'HOVER_NATIVE_RELATIVE','client_point':[x,y],'relative_events':1,'seconds':seconds}
 controller.driver._hover=native_hover
 try:return base_navigate(g)
 finally:controller.driver._hover=original_hover
