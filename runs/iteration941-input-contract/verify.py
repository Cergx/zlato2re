from pathlib import Path
import sys,struct,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'.omp/tooling/iteration926-native-engine'))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_EBX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
OUT=assert_writable_target(Path(__file__).parent/'native-input-contract.json')
images=[load(resolve_host_path('runtime_base')/'game'/n) for n in ('GoldenLand.exe','Client.dll','Server.dll')]
expected=['7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff','fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16','418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837']
assert [hashlib.sha256(i.data).hexdigest() for i in images]==expected
assert images[0].u32(0x481d7c+3*4)==0x41675b
assert images[2].u32(0x14092ea0+0x3c)==0x140294a0
H=0x20000000;STACK=0x30000000;OWNER=H;TARGET=H+0x10000;INPUT=H+0x20000;CONN=H+0x30000;BUF=H+0x40000;WORLD=H+0x50000;PLAYER=H+0x60000;ACTOR=H+0x70000;STOPT=H+0xff000
class Machine:
 def __init__(self,mode=0,press=1,double=0,source=22,life=44,blocked=0,turn=0,allowed=True):
  self.u=Uc(UC_ARCH_X86,UC_MODE_32)
  for image in images:
   size=(max(s[2]+max(s[1],s[3]) for s in image.sections)+4095)&~4095;self.u.mem_map(image.image_base,size)
   for _,vs,va,rs,raw in image.sections:
    if rs:self.u.mem_write(image.image_base+va,image.data[raw:raw+rs])
  self.u.mem_map(0,0x1000);self.u.mem_map(H,0x100000);self.u.mem_map(STACK,0x20000)
  self.calls=[];self.trace=[];self.phase='';self.finished=False
  self.w(OWNER,0x121332a0);self.w(OWNER+0x418,TARGET);self.w(TARGET+4,5);self.w(TARGET+0x14,0x42)
  self.w(OWNER+0x6f0,mode,77);self.w(OWNER+0x434,0xffffffff)
  self.w(0x12110f48,INPUT);self.w(INPUT,0x47fce0);self.w(INPUT+0xf4c,press);self.w(INPUT+0xf58,double)
  self.w(0x46d858,OWNER);self.w(BUF+0x2004,0x2000);self.w(CONN+0x2130,H+0x80000)
  self.w(0x46d830,WORLD);self.w(0x14088dc4,WORLD);self.w(WORLD,0x14092ea0)
  self.w(WORLD+0x1cf4,H+0x90000);self.w(H+0x90000,PLAYER);self.w(PLAYER,source)
  self.w(0x14088de8,H+0x91000);self.w(0x14088db8,H+0x92000);self.w(H+0x92014,source if allowed else 99);self.w(WORLD+0x605c,0 if allowed else 1)
  self.w(WORLD+0x2564,H+0x93000);self.w(WORLD+0x2568,H+0x94000);self.w(H+0x94000,H+0x94100);self.u.mem_write(H+0x94100,b'\x20\x00\x40');self.w(WORLD+0x256c,23)
  self.w(H+0x93000+22*4,ACTOR);self.w(H+0x93000+5*4,TARGET);self.w(ACTOR,0x1408e4a8);self.w(ACTOR+4,22)
  self.w(TARGET+0x150,blocked);self.w(TARGET+0x14fc,life);self.w(0x1407fafc,H+0x95000);self.w(H+0x9508c,turn);self.w(0x1407fb00,H+0x96000)
  self.u.hook_add(UC_HOOK_CODE,self.hook)
 def w(self,a,*v):self.u.mem_write(a,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 def r(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def ret(self,value=0,pop=0):
  sp=self.u.reg_read(UC_X86_REG_ESP);target=self.r(sp);self.u.reg_write(UC_X86_REG_EAX,value);self.u.reg_write(UC_X86_REG_ESP,sp+4+pop);self.u.reg_write(UC_X86_REG_EIP,target)
 def hook(self,u,a,size,_):
  self.trace.append(a);sp=u.reg_read(UC_X86_REG_ESP)
  if a==STOPT or (self.phase=='receive' and a==0x415ea9):self.finished=True;u.emu_stop();return
  if a==0x120292c4:self.calls.append({'boundary':'cursor','id':self.r(sp+4)});self.ret(pop=4)
  elif a==0x14034228:
   self.calls.append({'boundary':'action_builder','ecx':hex(u.reg_read(UC_X86_REG_ECX)),'args':[self.r(sp+4*i) for i in range(1,9)]});self.ret(H+0x97000,32)
  elif a==0x140224d8:self.calls.append({'boundary':'actor_state_helper','arg':self.r(sp+4)});self.ret(pop=4)
  elif a==0x14017aa4:self.calls.append({'boundary':'actor_virtual_interaction','actor':hex(u.reg_read(UC_X86_REG_ECX)),'target':hex(self.r(sp+4))});self.ret(pop=4)
 def invoke(self,a,ecx,args=(),phase='call'):
  self.phase=phase;self.finished=False;sp=STACK+0x1e000;self.w(sp,STOPT,*args);self.u.reg_write(UC_X86_REG_ESP,sp);self.u.reg_write(UC_X86_REG_ECX,ecx)
  if phase=='receive':self.w(sp+0x1328,H+0x80000);self.u.reg_write(UC_X86_REG_EBX,CONN)
  try:self.u.emu_start(a,STOPT+1,count=200000,timeout=3_000_000)
  except Exception as e:raise RuntimeError({'phase':phase,'eip':hex(self.u.reg_read(UC_X86_REG_EIP)),'last':[hex(x) for x in self.trace[-16:]],'error':repr(e)}) from e
  assert self.finished
 def run(self):
  self.invoke(0x120c80a4,OWNER);descriptor=[self.r(OWNER+0x424+i*4) for i in range(4)]
  self.invoke(0x40fee4,CONN,[BUF]);packet=bytes(self.u.mem_read(BUF,self.r(BUF+0x2008)))
  if packet:
   self.u.mem_write(CONN+0x11c,packet);self.w(CONN+0x11c+0x2008,len(packet));self.w(CONN+0x11c+0x200c,0)
   self.invoke(0x415ed5,0,phase='receive');assert self.r(CONN+0x11c+0x200c)==len(packet)
  entries=(0x120c80a4,0x120c54dc,0x40c304,0x40c2c8,0x120c7358,0x40fee4,0x120c7324,0x4133e0,0x412854,0x41286c,0x41675b,0x140294a0,0x1401618c,0x1405d1bc)
  return {'descriptor':descriptor,'wire_hex':packet.hex(),'calls':self.calls,'native_entries':{hex(x):self.trace.count(x) for x in entries if x in self.trace},'action_target_word':self.r(H+0x97000+0x164),'instructions':len(self.trace)}
report={'status':'RUNNING','module_sha256':expected,'scope':'Synthetic input/owner/world fixtures, not live P618 or native dialogue admission. Execute actual Client producer, host input getter/writers/readers/dispatcher and Server case2 admission. Boundaries: cursor presentation, action builder, actor-state helper and actor virtual interaction. No socket/framing or dialogue/path execution.','cases':[]}
def case(name,kwargs,check):
 d=Machine(**kwargs).run();check(d);report['cases'].append({'case':name,'fixture':kwargs,**d});OUT.write_text(json.dumps(report,indent=2),encoding='utf-8')
def action(d):
 assert d['descriptor'][0:3]==[2,5,0] and d['wire_hex']=='03020500000000000000',d
 a=[c for c in d['calls'] if c['boundary']=='action_builder'];assert len(a)==1 and a[0]['args'][1:3]==[ACTOR,TARGET] and d['action_target_word']==5,d
def rejected(d):assert not any(c['boundary'] in ('action_builder','actor_virtual_interaction') for c in d['calls']),d
case('default_single_left_press_reaches_action_builder',{},action)
case('no_edge_emits_nothing',{'press':0},lambda d:(rejected(d),exec("assert d['wire_hex']=='' and d['descriptor']==[0,0,0,0]")))
case('double_latch_reaches_same_target_with_param4_one',{'press':0,'double':1},lambda d: (exec("assert d['descriptor']==[2,5,1,0] and d['wire_hex']=='03020500010000000000'"),exec("assert any(c['boundary']=='action_builder' for c in d['calls'])")))
case('missing_selected_actor_rejected',{'source':0xffffffff},rejected)
case('turn_mode_noncurrent_source_rejected',{'allowed':False},rejected)
case('dead_target_rejected',{'life':0},rejected)
case('target_plus150_nonzero_rejected',{'blocked':1},rejected)
case('explicit_mode16_single_left_reaches_action',{'mode':16},action)
case('turn_mode_calls_actor_virtual_interaction',{'turn':1},lambda d:exec("assert any(c['boundary']=='actor_virtual_interaction' and c['target']==hex(TARGET) for c in d['calls'])"))
case('unsupported_mode_emits_nothing',{'mode':4},lambda d:exec("assert d['wire_hex']==''"))
m=Machine();original=bytes(m.u.mem_read(0x120c7358,3));m.u.mem_write(0x120c7358,b'\xc2\x10\x00')
red=m.run();assert red['wire_hex']=='';rejected(red)
m.u.mem_write(0x120c7358,original);assert bytes(m.u.mem_read(0x120c7358,3))==original
m.u.ctl_remove_cache(0x120c7358,0x120c7383)
m.w(BUF+0x2008,0);green=m.run();action(green)
report['ablation']={'mutation':'Emulated Client descriptor writer entry replaced with ret16; no disk/process write','red':red,'restored_green':green,'bytes_restored':True}
report['status']='PASS';OUT.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({'status':'PASS','cases':len(report['cases']),'live_input':False,'new_gameplay':False}))
