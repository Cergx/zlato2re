"""One ordinary P382 equipment-request selection; passive state/owner brackets.

Run from the repository root:
  python tools/observe_p382_equipment_request.py --run-id iteration946-p382-request
The committed Iteration945 navigation and Iteration940 slot0/cleanup helpers are
reused unchanged. Refuses an existing run manifest or preexisting game/DXWnd.
No debugger, memory writes, reply loops, rewards or direct dialogue invocation.
"""
from pathlib import Path
import argparse,ast,contextlib,ctypes as C,ctypes.wintypes as W,hashlib,importlib.util,json,re,struct,sys,time,traceback
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
from PIL import Image,ImageChops,ImageStat
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run-id',required=True)
args=parser.parse_args()
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',args.run_id):parser.error('unsafe run id')
RUN=assert_writable_target(resolve_host_path('project_root')/'runs'/args.run_id)
if (RUN/'manifest.json').exists():raise RuntimeError('refusing to overwrite an existing runtime experiment')
RUN.mkdir(parents=True,exist_ok=True)
nav_path=ROOT/'runs/iteration945-p382-native-motion/drive.py'
spec=importlib.util.spec_from_file_location('p382_native_navigation',nav_path);working_navigation=importlib.util.module_from_spec(spec);spec.loader.exec_module(working_navigation)

def capture_equipment_request(g):
 hwnd=g['hwnd'];K=g['K'];U=g['U'];pid=g['initial']['pid'];read_exact=g['read_exact'];u32=g['u32']
 h=K.OpenProcess(0x410,False,pid)
 if not h:raise C.WinError(C.get_last_error())
 read=lambda p,n:read_exact(h,p,n)
 u=lambda p:u32(h,p)
 snapshots=[];report={'method':'One screenshot/context-gated ordinary equipment-request reply; ReadProcessMemory only','snapshots':snapshots,'reply_inputs':[]}
 def save():assert_writable_target(RUN/'request-observation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 # Reuse the bounded, positive-controlled numeric registry traversal; intel is optional,
 # never synthesized when absent. The three actual protocol/world inputs are required.
 src=ROOT/'runs/iteration934-initial-inputs/observe.py'
 fn=next(n for n in ast.parse(src.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='named_snapshot')
 required={'LastPhrase','LastAnswer','L1_Svetlograd_n1_GetWeapon'}
 for node in ast.walk(fn):
  if isinstance(node,ast.If) and ast.unparse(node.test)=='set(found) != TARGETS':
   node.test=ast.parse('not REQUIRED.issubset(found)',mode='eval').body
 ns={'u32':u32,'read_exact':read_exact,'struct':struct,'TARGETS':required|{'intel','MainQuest','Kotar_povtor'},'REQUIRED':required}
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(src),'exec'),ns)
 owner_source=ROOT/'runs/iteration885-kotar-owner-bracket/observe.py'
 owner_fn=next(n for n in ast.parse(owner_source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='direct_bitmap_slots')
 owner_ns={'u32':u32,'read_exact':read_exact,'struct':struct,'SLOT_PROBES':[]}
 exec(compile(ast.fix_missing_locations(ast.Module(body=[owner_fn],type_ignores=[])),str(owner_source),'exec'),owner_ns)
 direct=owner_ns['direct_bitmap_slots']
 def owners():
  manager=u(0x14088df8);assert manager
  count=u(manager+0xc);table=u(manager+0x10);assert count<=65536 and (not count or table)
  pairs=list(struct.iter_unpack('<2I',read(table,count*8))) if count else []
  registry={x['slot']:x['pointer'] for x in direct(h,manager,0x18,0x1c,0x20,'current-item registry',65536)}
  actors={};containers={}
  for key,name in ((22,'Hero'),(1,'L1_2.P382_Weaponary_Leader'),(5,'L1.P618_Svet_1Zav')):
   records=g['initial']['server_type2_actor_records_by_key'][str(key)];assert len(records)==1 and records[0]['exact_name_cp1251']==name
   actor=int(records[0]['pointer'],16);assert u(actor)==0x1408e4a8 and u(actor+4)==key
   equipment,current=u(actor+0xc),u(actor+0x10)
   actors[str(key)]={'name':name,'pointer':hex(actor),'equipment_owner_key':equipment,'current_owner_key':current}
   for owner in {equipment,current}:
    if str(owner) in containers:continue
    matches=[p for k,p in pairs if k==owner]
    if len(matches)!=1 or not matches[0]:
     containers[str(owner)]={'status':'not_uniquely_resolved','matches':[hex(p) for p in matches]};continue
    p=matches[0];slots=direct(h,p,0xc,0x10,0x14,'owner '+str(owner),65536);items=[]
    for slot in slots:
     index=slot['pointer'];item=registry.get(index)
     if not item:raise RuntimeError('owned item absent from occupied current registry: '+str(index))
     raw=read(item,0xc0);again=read(item,0xc0)
     items.append({'owner_slot':slot['slot'],'registry_index':index,'pointer':hex(item),'kind':struct.unpack_from('<I',raw,8)[0],'reference':struct.unpack_from('<I',raw,0xa8)[0],'amount':struct.unpack_from('<i',raw,0xb0)[0],'max_stack_raw':struct.unpack_from('<I',raw,0x34)[0],'stable':raw==again,'raw_0xc0':raw.hex(),'sha256':hashlib.sha256(raw).hexdigest()})
    containers[str(owner)]={'status':'resolved','pointer':hex(p),'items':items}
  return {'manager':hex(manager),'owner_map_count':count,'actors':actors,'containers':containers,'bitmap_probes':list(owner_ns['SLOT_PROBES'])}
 def context():
  assert U.GetForegroundWindow()==hwnd
  p=u(0x14088de8);return {'pointer':hex(p),'generation':u(p+0x2c0),'active':u(p+0x2cc),'script':hex(u(p+0x2d0)),'caller':u(p+0x2d4)}
 def snapshot(label):
  image=g['frame'](hwnd,label);r={'label':label,'monotonic':time.monotonic(),'context_before':context(),'named':ns['named_snapshot'](h),'owners':owners(),'context_after':context(),'screenshot':str(image.relative_to(ROOT)),'screenshot_sha256':hashlib.sha256(image.read_bytes()).hexdigest()};snapshots.append(r);save();return r
 def panel_gate(label):
  image_path=g['frame'](hwnd,label);image=Image.open(image_path).convert('RGB')
  reference=Image.open(ROOT/'runs/iteration945-p382-native-motion/screenshots/p382-final-dialogue.png').convert('RGB')
  assert image.size==reference.size==(1024,768)
  region=(208,523,720,588);delta=ImageChops.difference(image.crop(region).convert('L'),reference.crop(region).convert('L'));hist=delta.histogram()
  metric={'screenshot':str(image_path.relative_to(ROOT)),'region':list(region),'mean_abs_luma':ImageStat.Stat(delta).mean[0],'changed_gt8_fraction':sum(hist[9:])/sum(hist)}
  metric['pass']=metric['mean_abs_luma']<2 and metric['changed_gt8_fraction']<.03;report.setdefault('gates',[]).append(metric);save()
  if not metric['pass']:raise RuntimeError('fresh initial equipment-request text gate failed')
  return context()
 try:
  assert g['obs']['status']=='P382_NATIVE_DIALOGUE_ACTIVE'
  before=snapshot('request-before');assert before['context_before']==before['context_after']
  assert before['context_after']['active']==1 and before['context_after']['caller']==22
  # LastPhrase is previous-selection state, not the currently rendered phrase.
  ctx=panel_gate('request-immediate-gate');assert ctx==before['context_after']
  # Native row2 text is independently matched to SDB2036. This is ordinary input,
  # not a direct selection-ID write or an injected LastAnswer.
  record=g['controller'].driver._move_and_click(hwnd,440,574,hold=.35,steps=6)
  report['reply_inputs'].append({'client_point':[440,574],'record':record,'expected_visible_text':'Да. Могу ли я получить какое-нибудь вооружение?','sdb_text_key':2036,'limit':'SDB text match is not a captured native type12 ID record'});save()
  time.sleep(1);snapshot('request-after-1s');time.sleep(4);snapshot('request-after-settle')
  report['status']='ONE_EQUIPMENT_REQUEST_OBSERVED';g['obs']['status']='P382_EQUIPMENT_REQUEST_OBSERVED';g['save']()
 except Exception as exc:
  report['status']='FAILED';report['error']=f'{type(exc).__name__}: {exc}';save();raise
 finally:K.CloseHandle(h);save()

source=ROOT/'runs/iteration940-native-admission/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ROOT' for t in n.targets):n.value=ast.parse("resolve_host_path('project_root')",mode='eval').body
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/'+args.run_id
 if isinstance(n,ast.Constant) and n.value=='L1.P618_Svet_1Zav':n.value='L1_2.P382_Weaponary_Leader'
settled_source=ROOT/'runs/iteration940-settled-admission/observe.py';fn=next(n for n in ast.parse(settled_source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='settled_click')
for n in ast.walk(fn):
 if isinstance(n,ast.Name) and n.id=='ns':n.id='settled_namespace'
settled_namespace=globals();exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(settled_source),'exec'),globals())
main=next(n for n in tree.body if isinstance(n,ast.Try));idx=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and ast.unparse(t)=="obs['target']" for t in n.targets));assert ast.unparse(main.body[idx+1])=='save()'
main.body[idx+2:]=ast.parse('working_navigation.navigate(globals())\ncapture_equipment_request(globals())').body
main.finalbody[:0]=ast.parse("obs['iteration']=946\nobs['method']='Proven P382 navigation followed by one screenshot/context-gated equipment-request reply and passive named-state/item-owner brackets'").body
plan={'iteration':946,'missing_contract':'Actual effect of the visible initial P382 equipment-request reply','invocation':'python tools/observe_p382_equipment_request.py --run-id '+args.run_id,'scope':'One reply only; no follow-up selections, debugger, writes or inferred rewards','reuse':{'navigation':str(nav_path.relative_to(ROOT)),'slot0_and_cleanup':str(source.relative_to(ROOT)),'settled_actor_hold':str(settled_source.relative_to(ROOT))},'limits':{'native_approach_seconds':45,'camera_steps':30,'reply_hold_seconds':.35,'post_reply_samples':'1s and 4s later, plus sampling time'},'source_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),nav_path,source,settled_source,ROOT/'runs/iteration945-p382/drive.py')}}
assert_writable_target(RUN/'request-plan.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
exit_code=0
with assert_writable_target(RUN/'console.log').open('w',encoding='utf-8') as console,contextlib.redirect_stdout(console),contextlib.redirect_stderr(console):
 try:exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
 except BaseException as exc:
  traceback.print_exc();exit_code=exc.code if isinstance(exc,SystemExit) and isinstance(exc.code,int) else 1
print(json.dumps({'run':args.run_id,'exit_code':exit_code,'status':globals().get('obs',{}).get('status'),'console':str((RUN/'console.log').relative_to(ROOT)),'request_observation':str((RUN/'request-observation.json').relative_to(ROOT))}))
raise SystemExit(exit_code)
