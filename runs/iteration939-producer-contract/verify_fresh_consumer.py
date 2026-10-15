from pathlib import Path
import sys,ast,json,hashlib,struct
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
source=ROOT/'runs/iteration938-item-contract/verify_native_application.py'
tree=ast.parse(source.read_text(encoding='utf-8'));tree.body=tree.body[:next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Try))]
ns={'__file__':str(source)};exec(compile(tree,str(source),'exec'),ns)
Machine=ns['Machine'];H=ns['H'];STACK=ns['STACK'];ACTOR=ns['ACTOR'];STOP=ns['STOP']
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ECX,UC_X86_REG_ESP
output=assert_writable_target(ROOT/'runs/iteration939-producer-contract/fresh-consumer.json')
results=[]
for key in (77,68,67):
 m=Machine();service=H+0x70000;vtable=H+0x71000;callback=H+0x72000;system=H+0x73000
 m.w(0x140891bc,system);m.w(system+0x88,service);m.w(system+0x98,service);m.w(service,vtable);m.w(vtable,callback);m.w(vtable+0xc,callback+0x10)
 m.w(ACTOR+0x109c,key)
 calls=[]
 def hook(u,address,size,data):
  if address not in (callback,callback+0x10):return
  sp=u.reg_read(UC_X86_REG_ESP)
  if address==callback:
   ptr=m.r(sp+4);words=[m.r(ptr+i*4) for i in range(6)]
   calls.append({'role':'descriptor-provider','words':words});m.ret(0x1234,4)
  else:
   ptr=m.r(sp+4);target=m.r(sp+8);words=[m.r(ptr+i*4) for i in range(6)]
   calls.append({'role':'appearance-provider','words':words,'target_offset':target-ACTOR});m.ret(0x5678,8)
 m.uc.hook_add(UC_HOOK_CODE,hook)
 before=m.snapshot();sp=STACK+0x1e000;m.w(sp,STOP);m.uc.reg_write(UC_X86_REG_ESP,sp);m.uc.reg_write(UC_X86_REG_ECX,ACTOR)
 m.uc.emu_start(0x14016c24,STOP+1,timeout=3000000,count=250000)
 assert m.returned and before==m.snapshot()
 assert [c['role'] for c in calls]==['descriptor-provider','descriptor-provider','appearance-provider','appearance-provider'],calls
 assert all(c['words'][1:]==[0xffffffff]*5 for c in calls) if key!=68 else all(c['words'][1]==713 for c in calls[::2])
 assert [c['target_offset'] for c in calls if c['role']=='appearance-provider']==[8,0x6b0]
 assert m.r(ACTOR+0x5e0)==0x5678
 assert all(a not in m.trace for a in (0x1404cd28,0x1404d04c,0x1404d2e0,0x140455c0))
 results.append({'input_owner':key,'owner_items':before['owners'][str(key)]['items_in_slot_order'],'calls':calls,'owner_item_state_unchanged':True,'entries':{hex(a):m.trace.count(a) for a in (0x14016c24,0x140499ac,0x1404bf8c,0x14004f14)},'instructions':len(m.trace)})
report={'status':'PASS','hypothesis_refuted':'Fresh initializer subordinate14016C24 creates or grants starting equipment. It instead consumes the owner109C through140499AC and passes two6-word descriptors to appearance providers.', 'scope':'Exactly14016C24 and actual downstream499AC with real registry lookup. Declared external descriptor/appearance providers return controlled handles. Not whole fresh-world initialization, actor stat formulas or runtime call causality.','module_sha256':ns['expected'],'cases':results,'declared_boundaries':{'140891BC+88/vslot0':'Record6-word descriptor; return1234','140891BC+98/vslot0C':'Record descriptor and destination8/6B0; return5678 without writing modeled item state'},'cleanup':{'live_processes_started':0,'instrumentation':False},'harness_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
output.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({'status':'PASS','cases':len(results),'empty_and_populated_controls':True,'owner_item_state_unchanged':True}))
