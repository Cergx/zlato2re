from pathlib import Path
import ast,sys,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
assert ROOT==resolve_host_path('project_root').resolve()
OUT=assert_writable_target(ROOT/'runs/iteration936-equipment-action')
SOURCE=ROOT/'runs/iteration889-inventory-owner-hover-retry/observe.py'
tree=ast.parse(SOURCE.read_text(encoding='utf-8'));changes={}
def hit(k):changes[k]=changes.get(k,0)+1
class Adapt(ast.NodeTransformer):
 def visit_Constant(self,n):
  if isinstance(n.value,str):
   if 'iteration889-inventory-owner-hover-retry' in n.value:n.value=n.value.replace('iteration889-inventory-owner-hover-retry','iteration936-equipment-action');hit('output_path')
   if n.value=='iteration889':n.value='iteration936'
  return n
 def visit_FunctionDef(self,n):
  if n.name=='memory_snapshot':n.name='base_memory_snapshot';hit('snapshot')
  if n.name=='capture_inventory_hover_sequence':
   assert isinstance(n.body[-1],ast.Return)
   n.body.insert(-1,ast.Expr(value=ast.Call(func=ast.Name(id='equipment_activation',ctx=ast.Load()),args=[ast.Name(id='hwnd',ctx=ast.Load()),ast.Name(id='join',ctx=ast.Load())],keywords=[])));hit('action')
  if n.name=='gated_drag':
   for child in ast.walk(n):
    if isinstance(child,ast.If) and ast.unparse(child.test)=="label != 'kotar-goodbye'":
     child.body=ast.parse("result=original_drag(hwnd,x,y,**kwargs)\nif label=='menu-to-character': time.sleep(30)\nreturn result").body;hit('setup_settle')
  return n
tree=Adapt().visit(tree)
assert changes.get('snapshot')==changes.get('action')==changes.get('setup_settle')==1,changes
extra=ast.parse('''
def memory_snapshot(phase,screenshot_path,point=None):
 snap=base_memory_snapshot(phase,screenshot_path,point)
 actor=snap['current_item_records'];pointer=int(actor['hero_server_actor_pointer'],16)
 handle=K.OpenProcess(0x410,False,snap['pid'])
 if not handle:raise C.WinError(C.get_last_error())
 try:
  header=struct.unpack('<6I',read_exact(handle,pointer,24));assert list(header)==actor['hero_server_actor_header_raw']
  manager=u32(handle,SERVER_MANAGER_GLOBAL);count=u32(handle,manager+0x0c);table=u32(handle,manager+0x10)
  assert count<=65536
  pairs=list(struct.iter_unpack('<II',read_exact(handle,table,count*8)))
  registry={e['slot']:e['pointer'] for e in direct_bitmap_slots(handle,manager,0x18,0x1c,0x20,'current registry')}
  owners={}
  for label,key in [('actor_plus_0c',header[3]),('actor_plus_10',header[4])]:
   matches=[p for k,p in pairs if k==key];assert len(matches)==1
   records=[]
   for e in direct_bitmap_slots(handle,matches[0],0x0c,0x10,0x14,label):
    ptr=registry[e['pointer']];raw=read_exact(handle,ptr,0xc0);assert raw==read_exact(handle,ptr,0xc0)
    records.append({'slot':e['slot'],'index':e['pointer'],'kind':struct.unpack_from('<I',raw,8)[0],'reference':struct.unpack_from('<I',raw,0xa8)[0],'amount':struct.unpack_from('<i',raw,0xb0)[0],'raw':raw.hex()})
   owners[label]={'key':key,'pointer':hex(matches[0]),'records':records}
  snap['both_actor_owners']=owners
 finally:K.CloseHandle(handle)
 return snap

def equipment_activation(hwnd,join):
 assert join['direct_screenshot_hover_to_owner_record_observed']
 OBSERVATION['equipment_attempts']=[]
 def take(label):
  image,snap=capture_snapshot(hwnd,label,label+'.png',point=(228,727));return image,snap
 before_image,before=take('before-activation')
 time.sleep(1)
 _,control=take('no-action-control')
 assert before['both_actor_owners']==control['both_actor_owners']
 assert U.GetForegroundWindow()==hwnd
 action=menu._double_click(hwnd,228,727)
 time.sleep(.7)
 image,after=take('after-double-click')
 OBSERVATION['equipment_attempts'].append({'input':action,'before_phase':before['phase'],'after_phase':after['phase'],'owners_changed':before['both_actor_owners']!=after['both_actor_owners']});save_observation()
 if before['both_actor_owners']!=after['both_actor_owners']:return
 if not character_sheet_gate(image,'post-double-click before alternate input')['accepted']:return
 # A distinct, bounded alternative to double-click: right-click the same verified item.
 source=Path(menu.__file__).read_text(encoding='utf-8')
 fn=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='_move_and_click')
 fn.name='bounded_right_click';flags={2:0,4:0}
 for node in ast.walk(fn):
  if isinstance(node,ast.Constant) and type(node.value) is int and node.value in flags:
   old=node.value;flags[old]+=1;node.value={2:8,4:16}[old]
  elif isinstance(node,ast.Constant) and node.value=='DRAG':node.value='RIGHT'
 assert flags=={2:1,4:1},flags
 scope=dict(vars(menu));exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'bounded_right_click','exec'),scope)
 action=scope['bounded_right_click'](hwnd,228,727,hold=.35,steps=6)
 time.sleep(.7)
 _,right=take('after-right-click')
 OBSERVATION['equipment_attempts'].append({'input':action,'before_phase':after['phase'],'after_phase':right['phase'],'owners_changed':after['both_actor_owners']!=right['both_actor_owners']});save_observation()
 time.sleep(1)
 take('post-action-settled')
''').body
# Install extensions after all reusable function declarations, before the owned launch.
idx=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Attribute) and ast.unparse(t)=='menu.focus' for t in n.targets))
tree.body[idx:idx]=extra
# Make this experiment's input purpose explicit before its pre-launch manifest is stored.
for i,n in enumerate(tree.body):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EXECUTION_MANIFEST' for t in n.targets):
  tree.body[i+1:i+1]=ast.parse("EXECUTION_MANIFEST.update(iteration=936,attempt=1,named_contract='Native activation admission and owner/equipment mutation for verified Hero bracelet1019',purpose='Reuse proven gates, sample both actor owners before/no-action/after one double-click; right-click alternative only if owners and known panel remain unchanged',method_change='New item activation experiment, not a repeat of hover evidence',prior_attempt=None)\nEXECUTION_MANIFEST['input_scope']['item_activation']='At most one double-click and one conditional right-click at screenshot/owner-verified item; no drag/drop, save, debugger or process writes' ").body
  break
ast.fix_missing_locations(tree)
# Supply ast to the preserved module without rewriting its imports.
globals()['ast']=ast
assert_writable_target(OUT/'observer-adaptation.json').write_text(__import__('json').dumps({'source':str(SOURCE.relative_to(ROOT)),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'changes':changes,'transformed_source_sha256':hashlib.sha256(ast.unparse(tree).encode()).hexdigest()},indent=2),encoding='utf-8')
exec(compile(tree,str(Path(__file__).resolve()),'exec'),globals())
