from pathlib import Path
import ast,json,time,struct,ctypes as C
from automation.host_paths import assert_writable_target
ROOT=Path(__file__).resolve().parents[2]
TARGET_REF=713;TARGET_KIND=3

def run(cap,controller,hwnd,baseline_capture):
 baseline_capture(controller,hwnd)
 report={'status':'PREPARED','target':{'reference':TARGET_REF,'kind':TARGET_KIND},'inputs':[],'hover_controls':[],'snapshots':[]}
 out=assert_writable_target(controller.RUN/'equipment-action.json')
 def save():out.write_text(json.dumps(report,indent=2),encoding='utf-8')
 def snap(label):
  value=cap.snapshot(controller,hwnd,label);report['snapshots'].append({'phase':label,'selected_party_id':value['selected_party_id']});save();return value
 def hover_read(snap):
  controller.check_process(snap['pid'],controller.GAME);assert cap.U.GetForegroundWindow()==hwnd
  h=cap.K.OpenProcess(0x410,False,snap['pid']);assert h
  try:
   ptr=cap.u32(h,0x121109a8);active=cap.u32(h,ptr+0x1d8);index=cap.u32(h,ptr+0x1dc)
   result={'active':active,'index':index,'ui_1d8_to_1f0':[cap.u32(h,ptr+off) for off in range(0x1d8,0x1f4,4)],'global_input_gate':cap.u32(h,cap.u32(h,0x12110924))}
   if active:
    manager=cap.u32(h,0x12110edc);count=cap.u32(h,manager+0x18);table=cap.u32(h,manager+0x14);bitmap=cap.u32(h,manager+0x1c)
    assert count<=65536 and index<count and cap.read_exact(h,bitmap+index//8,1)[0]&(1<<(index%8))
    item=cap.u32(h,table+4*index);raw=cap.read_exact(h,item,0xc0)
    result.update(kind=struct.unpack_from('<I',raw,8)[0],reference=struct.unpack_from('<I',raw,0xa8)[0],owner=struct.unpack_from('<I',raw,0xac)[0],amount=struct.unpack_from('<I',raw,0xb0)[0],raw=raw.hex())
   return result
  finally:cap.K.CloseHandle(h)
 def targets(snap):
  return [(int(k),x) for k,row in snap['owners'].items() for x in row.get('items',[]) if x['kind']==TARGET_KIND and x['reference']==TARGET_REF]
 def signature(snap):
  return sorted((key,x['slot'],x['index'],x['reference'],x['amount']) for key,row in snap['owners'].items() for x in row.get('items',[]))
 def move(point,label,prior):
  assert cap.U.GetForegroundWindow()==hwnd
  result=controller.driver._hover(hwnd,*point,1.5);time.sleep(.3)
  item=hover_read(prior)
  image_path=assert_writable_target(controller.RUN/'screenshots'/('%02d-%s.png'%(len(report['hover_controls']),label)))
  controller.driver._grab(hwnd).save(image_path)
  report['hover_controls'].append({'phase':label,'point':point,'input':result,'read':item,'screenshot':str(image_path.relative_to(ROOT))});save()
  return item
 def correct(item,owner,index):return item.get('active')==1 and item.get('reference')==TARGET_REF and item.get('kind')==TARGET_KIND and item.get('owner')==owner and item.get('index')==index and item.get('amount')==1
 def right(point):
  fn=next(n for n in ast.parse(Path(controller.driver.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='_move_and_click')
  fn.name='right_click';counts={2:0,4:0}
  for n in ast.walk(fn):
   if isinstance(n,ast.Constant) and type(n.value) is int and n.value in counts:
    old=n.value;counts[old]+=1;n.value={2:8,4:16}[old]
   elif isinstance(n,ast.Constant) and n.value=='DRAG':n.value='RIGHT'
  assert counts=={2:1,4:1}
  scope=dict(vars(controller.driver));exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'right_click937','exec'),scope)
  return scope['right_click'](hwnd,*point,hold=.35,steps=6)
 try:
  before=snap('action-before');found=targets(before);assert len(found)==1
  source,item=found[0];index=item['index'];backpack=before['inventory_ui_fields']['0x188'];gear=before['inventory_ui_fields']['0x18c']
  assert source==gear and item['amount']==1 and source!=backpack
  empty=move((500,28),'non-item-negative',before);assert empty['active']==0
  selected=move((48,499),'bow-positive',before);assert correct(selected,source,index),selected
  before=snap('bow-hover-positive')
  report['admitted_target']={'technical_key':'BOW_1_01_1','index':index,'source_owner':source,'backpack_owner':backpack,'party_id':before['selected_party_id'],'point':[48,499]};save()
  gesture='RIGHT';action=right((48,499));report['inputs'].append({'purpose':'unequip','gesture':gesture,'result':action});save();time.sleep(1)
  after=snap('after-unequip-candidate')
  if signature(before)==signature(after):
   # Materially different activation hypothesis, only while the same item/owner
   # and exact hover association remain unchanged. Never click a different row.
   selected=move((48,499),'bow-before-double',after);assert correct(selected,source,index)
   gesture='DOUBLE';action=controller.driver._double_click(hwnd,48,499);report['inputs'].append({'purpose':'unequip alternative','gesture':gesture,'result':action});save();time.sleep(1)
   after=snap('after-double-unequip-candidate')
  found=targets(after)
  if not (len(found)==1 and found[0][0]==backpack):
   report['status']='NO_VERIFIED_UNEQUIP';save();return
  assert found[0][1]['index']==index and found[0][1]['amount']==1
  report['unequip_observed']=True;report['gesture']=gesture;save()
  # Find the same current record through native hover identity, not row order or
  # an index copied from a prior process. Candidate points are screen probes only.
  point=None
  for x in (164,220,276,332,388,444,500,556,612,668,724,780,836):
   candidate=move((x,727),'find-same-bow-in-backpack',after)
   if correct(candidate,backpack,index):point=(x,727);break
  if point is None:
   report['status']='UNEQUIPPED_RETURN_TARGET_NOT_VISIBLE';save();return
  snap('backpack-helmet-hover-positive')
  assert cap.U.GetForegroundWindow()==hwnd
  action=right(point) if gesture=='RIGHT' else controller.driver._double_click(hwnd,*point)
  report['inputs'].append({'purpose':'return same helmet','gesture':gesture,'point':point,'result':action});save();time.sleep(1)
  final=snap('after-reequip-candidate');found=targets(final)
  report['reequip_observed']=len(found)==1 and found[0][0]==source and found[0][1]['index']==index and found[0][1]['amount']==1
  report['roundtrip_owner_signature_equal']=signature(before)==signature(final)
  report['status']='ROUNDTRIP_CAPTURED' if report['reequip_observed'] else 'RETURN_DID_NOT_REEQUIP';save()
 except BaseException as e:
  report['status']='FAILED';report['error']=repr(e);save();raise
