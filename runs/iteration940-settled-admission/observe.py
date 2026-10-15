"""Repeat the bounded identity procedure with NO cursor traversal after the final hit gate."""
from pathlib import Path
import ast
ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'runs/iteration940-native-admission/observe.py'
class SettledVariant(ast.NodeTransformer):
 def visit_Constant(self,node):
  if node.value=='runs/iteration940-native-admission':return ast.copy_location(ast.Constant('runs/iteration940-settled-admission'),node)
  return node
 def visit_Call(self,node):
  self.generic_visit(node)
  if isinstance(node.func,ast.Attribute) and node.func.attr=='_move_and_click' and {k.arg for k in node.keywords}=={'hold','steps'}:
   node.func=ast.Name(id='settled_click',ctx=ast.Load())
  return node
ns={'__file__':str(__file__),'__name__':'__main__'}
def settled_click(hwnd,x,y,hold,steps):
 import time,ctypes as C,ctypes.wintypes as W
 from automation.render_capture import _MOUSEINPUT
 g=ns;U=g['U'];K=g['K'];Input=g['controller'].driver._INPUT
 U.SendInput.argtypes=[W.UINT,C.c_void_p,C.c_int];U.SendInput.restype=W.UINT
 U.GetCursorPos.argtypes=[C.POINTER(W.POINT)];U.GetCursorPos.restype=W.BOOL
 U.ClientToScreen.argtypes=[W.HWND,C.POINTER(W.POINT)];U.ClientToScreen.restype=W.BOOL
 origin=W.POINT(0,0);assert U.ClientToScreen(hwnd,C.byref(origin))
 point=W.POINT();assert U.GetCursorPos(C.byref(point));assert (point.x,point.y)==(origin.x+x,origin.y+y)
 assert U.GetForegroundWindow()==hwnd
 h=K.OpenProcess(0x410,False,g['initial']['pid']);assert h
 record={'key':'SETTLED_HOLD','client_point':[x,y],'cursor_reposition_events':0,'hold_s':hold,'samples':[]}
 def sample(label):record['samples'].append({'phase':label,'hit_pointer':hex(g['u32'](h,g['owner']+0x418))})
 def event(flags):
  item=Input();item.type=0;item.mi=_MOUSEINPUT(0,0,0,flags,0,0)
  return U.SendInput(1,C.pointer(item),C.sizeof(Input))
 pressed=False
 try:
  sample('immediately_before_down');assert record['samples'][-1]['hit_pointer']==hex(g['ptr'])
  pressed=True;record['down_events']=event(2);assert record['down_events']==1
  time.sleep(.10);sample('held_100ms');time.sleep(max(0,hold-.10));sample('before_release')
 finally:
  if pressed:record['up_events']=event(4)
  K.CloseHandle(h)
 g['obs']['settled_button_delivery']=record;g['save']()
 assert record.get('up_events')==1
 return record
ns['settled_click']=settled_click
tree=SettledVariant().visit(ast.parse(source.read_text(encoding='utf-8')));ast.fix_missing_locations(tree)
exec(compile(tree,str(source),'exec'),ns)
