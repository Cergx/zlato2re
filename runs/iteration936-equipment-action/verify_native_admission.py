from pathlib import Path
import sys,json,struct,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'.omp/tooling/iteration926-native-engine'))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
OUT=assert_writable_target(ROOT/'runs/iteration936-equipment-action')
image=load(resolve_host_path('runtime_base')/'game/Client.dll')
SHA=hashlib.sha256(image.data).hexdigest();assert SHA=='fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16'
H=0x20000000;STACK=0x30000000;STOP=H+0xf000
PRED=0x1205e390;USE=0x120976a8;EVENT=0x120697ec
md=Cs(CS_ARCH_X86,CS_MODE_32)
def run(kind,service=1,event=None,state=0,occupied=True,index=1,force_equip=False,predicate=PRED):
 uc=Uc(UC_ARCH_X86,UC_MODE_32)
 size=max(s[2]+max(s[1],s[3]) for s in image.sections);size=(size+0xfff)&~0xfff
 uc.mem_map(image.image_base,size)
 for name,vs,va,rs,raw in image.sections:
  if rs:uc.mem_write(image.image_base+va,image.data[raw:raw+rs])
 uc.mem_map(H,0x10000);uc.mem_map(STACK,0x10000)
 def w(addr,*values):uc.mem_write(addr,struct.pack('<'+'I'*len(values),*[x&0xffffffff for x in values]))
 def r(addr):return struct.unpack('<I',uc.mem_read(addr,4))[0]
 registry=H;item=H+0x1000;svc=H+0x2000;vt=H+0x2100;thunk=H+0x3000;owner=H+0x4000;packet=H+0x7000
 w(0x12110edc,registry);w(registry+0x14,H+0x200);w(registry+0x18,2);w(registry+0x1c,H+0x100)
 uc.mem_write(H+0x100,bytes([2 if occupied else 0]));w(H+0x204,item);w(item+8,kind)
 w(0x12110efc,svc);w(svc,vt);w(vt+0x58,thunk)
 w(owner+0x184,37);w(owner+0x188,39);w(owner+0x18c,41)
 w(owner+0x178,H+0x5000);w(owner+0x17c,H+0x5100);w(owner+0x180,H+0x5200)
 w(owner+0x1d4,state);w(packet,900,event or 0)
 calls=[];returned=False;trace=[]
 def ret(value,pop):
  sp=uc.reg_read(UC_X86_REG_ESP);target=r(sp);uc.reg_write(UC_X86_REG_EAX,value&0xffffffff);uc.reg_write(UC_X86_REG_ESP,sp+4+pop);uc.reg_write(UC_X86_REG_EIP,target)
 def hook(u,addr,size,_):
  nonlocal returned
  trace.append(addr)
  if addr==STOP:returned=True;u.emu_stop();return
  sp=u.reg_read(UC_X86_REG_ESP)
  if addr==0x120c54dc: calls.append({'kind':'selected_actor'});ret(22,0)
  elif addr==thunk:
   args=[r(sp+4),r(sp+8)];assert args==[22,index],args
   calls.append({'kind':'service58','args':args,'return':service});ret(service,8)
  elif addr==0x120aeef0:ret(0,0)
  elif addr==0x120a4b24:
   calls.append({'kind':'owner_lookup','key':r(sp+4)});ret(0,4)
  elif addr==0x12003a1c:
   key,outptr=r(sp+4),r(sp+8);assert key==900
   accepted=u.reg_read(UC_X86_REG_ECX)==H+0x5000
   if accepted:w(outptr,index)
   ret(int(accepted),8)
  elif addr==0x120a38e8:
   args=[r(sp+i*4) for i in range(1,6)];calls.append({'kind':'transfer_boundary','args':args});ret(0,20)
  elif addr==PRED and force_equip:
   calls.append({'kind':'ABLATION_force_equip_predicate'});ret(1,4)
 sp=STACK+0x8000
 w(sp,STOP,packet if event is not None else index)
 uc.reg_write(UC_X86_REG_ESP,sp);uc.reg_write(UC_X86_REG_ECX,owner)
 uc.hook_add(UC_HOOK_CODE,hook)
 entry=EVENT if event is not None else predicate
 try:uc.emu_start(entry,STOP+1,timeout=2_000_000,count=50000)
 except Exception as e:raise RuntimeError(f'kind={kind} event={event} state={state} at {uc.reg_read(UC_X86_REG_EIP):#x}: {e}') from e
 assert returned,{'kind':kind,'event':event,'last':hex(trace[-1])}
 return {'kind':kind,'service':service,'event':event,'predicate':hex(predicate),'state':state,'occupied':occupied,'index':index,'return':uc.reg_read(UC_X86_REG_EAX),'calls':calls,'instruction_count':len(trace),'native_entries':{hex(a):trace.count(a) for a in (EVENT,PRED,USE,0x12061344) if a in trace},'transfer_calls':[c['args'] for c in calls if c['kind']=='transfer_boundary']}
cases=[]
for kind in list(range(33))+[0x7fffffff,0xffffffff]:
 for service in (0,1):
  result=run(kind,service);allowed=(kind in set(range(18))|{28})
  assert result['return']==int(allowed and service)
  assert sum(c['kind']=='service58' for c in result['calls'])==int(allowed)
  cases.append(result)
for occupied,index in ((False,1),(True,2),(True,0xffffffff)):
 result=run(0,occupied=occupied,index=index);assert result['return']==0 and not result['calls'];cases.append(result)
for kind in list(range(33))+[0x7fffffff,0xffffffff]:
 for service in (0,1):
  result=run(kind,service,predicate=USE);allowed=kind in (19,20,21,26)
  assert result['return']==int(allowed and service)
  assert sum(c['kind']=='service58' for c in result['calls'])==int(allowed)
  cases.append(result)
events=[]
for kind in (0,17,18,19,22,25,26,28,29):
 for state in (0,1):
  result=run(kind,event=0x49,state=state)
  allowed=kind in set(range(18))|{28}
  assert result['transfer_calls']==([[1,39,41,8 if state==0 else 7,0]] if allowed else []),result
  events.append(result)
for kind in (0,28):
 result=run(kind,service=0,event=0x49)
 assert not result['transfer_calls'];events.append(result)
result=run(25,event=0x4b)
assert not result['transfer_calls'] and hex(USE) in result['native_entries']
assert not any(c['kind']=='service58' for c in result['calls'])
events.append(result)
# The real kind25 path must not enter either transfer branch. Force its gate to
# demonstrate that these event controls can detect an erroneous equip admission.
red=run(25,event=0x49,force_equip=True);assert red['transfer_calls']==[[1,39,41,8,0]]
green=run(25,event=0x49);assert not green['transfer_calls']
assert green['native_entries']=={hex(EVENT):1,hex(PRED):1,hex(0x12061344):1}
assert hashlib.sha256(image.data).hexdigest()==SHA
result={'status':'PASS','module_sha256':SHA,'native_predicate_cases':cases,'native_event_cases':events,'ablation':{'forced_gate_red':red,'restored_green':green},'scope':'Actual Client code. Controlled occupied item registry, row lookup and actor/service boundaries. Transfer emission observed, not Server execution or actual owner mutation. Synthetic event0x49 is not yet mapped to a physical mouse gesture.','boundaries':{'0x12003A1C':'Selected row lookup returns the admitted registry index','0x120C54DC':'Selected actor returns22','service+0x58':'Controlled0/1 with exact actor/item arguments','0x120A4B24':'Pre-event owner lookup; return ignored, kind25 fallback rejects before further owner access','0x120AEEF0':'Auxiliary UI reset','0x120A38E8':'Record all five transfer arguments; do not execute native transport'},'conclusion':'Kind25 reaches neither ordinary event49 transfer nor its kind19/20/22 fallback; candidate bracelet1019 is unsupported by this equipment activation route. Other native routes are not globally excluded.'}
assert_writable_target(OUT/'native-admission.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
# Persist explicit section-mapped ranges, without treating a chosen range as a function boundary.
proof={}
for label,start,end in [('transfer_predicate',PRED,0x1205e490),('use_predicate',USE,0x120977e0),('activation_fallback',0x12061344,0x12061660),('inventory_event',EVENT,0x12069e14)]:
 data=image.data[image.va2off(start):image.va2off(end)]
 proof[label]={'start':hex(start),'end_exclusive':hex(end),'raw':data.hex(),'instructions':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(data,start)]}
assert_writable_target(OUT/'native-admission-mapped.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','predicate_cases':len(cases),'event_cases':len(events),'kind25_transfer_calls':green['transfer_calls'],'ablation_detected':bool(red['transfer_calls'])}))
