from pathlib import Path
import sys,json,struct,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'.omp/tooling/iteration926-native-engine'))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
OUT=assert_writable_target(ROOT/'runs/iteration937-equipment')
image=load(resolve_host_path('runtime_base')/'game/Client.dll')
SHA=hashlib.sha256(image.data).hexdigest();assert SHA=='fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16'
H=0x20000000;STACK=0x30000000;STOP=H+0xf000;MANAGER=H;ITEM=H+0x1000;WORLD=H+0x2000;BUFFER=H+0x9000;QUEUE=H+0x800
report={'status':'RUNNING','module_sha256':SHA,'scope':'Actual Client producer and primary handoff code, not Server execution. Synthetic current-item/owner/queue inputs; only the producer source-owner-map membership lookup is controlled. No captured game state injected into the port.','cases':[]}
out=assert_writable_target(OUT/'native-transfer-handoff.json')
def save():out.write_text(json.dumps(report,indent=2),encoding='utf-8')
class Machine:
 def __init__(self):
  self.uc=Uc(UC_ARCH_X86,UC_MODE_32);size=(max(s[2]+max(s[1],s[3]) for s in image.sections)+0xfff)&~0xfff
  self.uc.mem_map(image.image_base,size)
  for name,vs,va,rs,raw in image.sections:
   if rs:self.uc.mem_write(image.image_base+va,image.data[raw:raw+rs])
  self.uc.mem_map(H,0x10000);self.uc.mem_map(STACK,0x10000)
  self.w(0x12110edc,MANAGER);self.w(MANAGER+0x14,H+0x200);self.w(MANAGER+0x18,2);self.w(MANAGER+0x1c,H+0x100);self.uc.mem_write(H+0x100,b'\x02');self.w(H+0x204,ITEM)
  self.w(ITEM+8,3);self.w(ITEM+0xa8,713);self.w(ITEM+0xac,68);self.w(ITEM+0xb0,1)
  self.w(MANAGER+0x24,QUEUE);self.w(MANAGER+0x28,4);self.w(MANAGER+0x2c,H+0x900)
  self.w(0x12110f28,WORLD);self.w(WORLD+0x5b0,100);self.w(0x12106b84,H+0x4000);self.w(H+0x408c,10)
  self.trace=[];self.boundaries=[];self.returned=False;self.uc.hook_add(UC_HOOK_CODE,self.hook)
 def w(self,address,*values):self.uc.mem_write(address,struct.pack('<'+'I'*len(values),*[v&0xffffffff for v in values]))
 def r(self,address):return struct.unpack('<I',self.uc.mem_read(address,4))[0]
 def hook(self,u,address,size,_):
  self.trace.append(address)
  if address==STOP:self.returned=True;u.emu_stop()
  elif address==0x12003600:
   sp=u.reg_read(UC_X86_REG_ESP);args=[u.reg_read(UC_X86_REG_ECX),self.r(sp+4)];assert args==[MANAGER+8,68],args
   self.boundaries.append({'address':hex(address),'receiver_and_key':args,'result':1})
   u.reg_write(UC_X86_REG_EAX,1);u.reg_write(UC_X86_REG_ESP,sp+8);u.reg_write(UC_X86_REG_EIP,self.r(sp))
 def call(self,entry,*args):
  self.trace=[];self.returned=False;sp=STACK+0xf000;self.w(sp,STOP,*args)
  self.uc.reg_write(UC_X86_REG_ESP,sp);self.uc.reg_write(UC_X86_REG_ECX,MANAGER)
  try:self.uc.emu_start(entry,STOP+1,timeout=2_000_000,count=100000)
  except Exception as e:raise RuntimeError({'entry':hex(entry),'eip':hex(self.uc.reg_read(UC_X86_REG_EIP)),'last_instructions':[hex(v) for v in self.trace[-16:]],'error':repr(e)}) from e
  assert self.returned,{'entry':hex(entry),'last':[hex(v) for v in self.trace[-16:]]}
  return self.uc.reg_read(UC_X86_REG_EAX)
 def state(self):return {'queue_bitmap':self.r(H+0x900),'record':list(struct.unpack('<6I',self.uc.mem_read(QUEUE,24))),'current_owner':self.r(ITEM+0xac),'amount':self.r(ITEM+0xb0)}
 def emit(self,write=True):
  self.uc.mem_write(BUFFER,b'\xcd'*64);size=self.call(0x120c70d4,BUFFER if write else 0)
  return {'size':size,'bytes':bytes(self.uc.mem_read(BUFFER,size)).hex() if write and size else '', 'state':self.state(),'instructions':len(self.trace),'actual_stack_probe_executed':0x120e6610 in self.trace}
def case(name,data):report['cases'].append({'case':name,**data});save()
try:
 for mode in (6,7,8):
  m=Machine();m.call(0x120a38e8,1,68,67,mode,0);queued=m.state()
  assert queued['queue_bitmap']==1 and queued['record']==[1,mode,0,68,67,1 if mode==6 else 0xffffffff],queued
  size_only=m.emit(False);assert size_only['size']==17 and size_only['state']['record'][2]==0,size_only
  emitted=m.emit();expected=struct.pack('<IIBII',1,1 if mode==6 else 0xffffffff,mode,68,67)
  assert emitted['size']==17 and emitted['bytes']==expected.hex() and emitted['state']['record'][2]==100 and emitted['state']['current_owner']==68,emitted
  repeat=m.emit();assert repeat['size']==0 and repeat['state']['queue_bitmap']==1,repeat
  m.w(ITEM+0xac,67);ack=m.emit();assert ack['size']==0 and ack['state']['queue_bitmap']==0,ack
  case('producer_and_handoff_mode_%d'%mode,{'queued':queued,'size_only':size_only,'first_write':emitted,'repeat_without_ack':repeat,'destination_mirror_ack':ack,'controlled_boundaries':m.boundaries})
 m=Machine();m.call(0x120a38e8,1,68,67,6,0);m.emit();m.w(WORLD+0x5b0,110);edge=m.emit();assert edge['size']==0 and edge['state']['queue_bitmap']==1,edge
 m.w(WORLD+0x5b0,111);expired=m.emit();assert expired['size']==0 and expired['state']['queue_bitmap']==0,expired
 case('strict_expiry_boundary',{'at_tick_110':edge,'at_tick_111':expired})
 m=Machine();m.call(0x120a38e8,1,68,67,6,0);m.uc.mem_write(H+0x100,b'\x00');missing=m.emit();assert missing['size']==0 and missing['state']['queue_bitmap']==0,missing
 case('missing_current_item_cancels_pending',missing)
 m=Machine();m.call(0x120a38e8,1,99,67,6,0);assert m.state()['queue_bitmap']==0 and not m.boundaries
 case('source_owner_mismatch_rejected_before_map',m.state())
 # Discriminator: alter only the amount field in an otherwise identical pending record.
 m=Machine();m.call(0x120a38e8,1,68,67,6,0);m.w(QUEUE+0x14,0x11223344);changed=m.emit();assert changed['bytes']==struct.pack('<IIBII',1,0x11223344,6,68,67).hex(),changed
 case('amount_field_discriminator',changed)
 report.update(status='PASS',contract={'producer':'120A38E8 retains six dwords: item index, mode, unsent tick0, source owner, destination owner, amount (mode6 current quantity; modes7/8 all ones).','handoff':'Client world vtable121332A0+0xD0 ->120C70D4 ->120A2B04. Writes17-byte little-endian <IIBII>: item index, amount, mode byte, source owner, destination owner.','completion':'Queue retention is not owner mutation: repeats suppressed after tick stamp; destination owner already present in Client current-item mirror acknowledges by clearing pending occupancy. Missing item or strict timeout also clears occupancy.','limits':'Does not recover GameEXE/Server receiving path, equip admission/stat calculation, physical item gesture or original owner-role derivation. Native GUI target association failed before activation in two disposable controls.'})
 md=Cs(CS_ARCH_X86,CS_MODE_32);mapped={}
 for label,start,end in [('primary_handoff',0x120a2b04,0x120a32e8),('primary_wrapper',0x120c70d4,0x120c70e6),('producer',0x120a38e8,0x120a44c4),('native_stack_probe',0x120e6610,0x120e663f)]:
  data=image.data[image.va2off(start):image.va2off(end)];mapped[label]={'start':hex(start),'end_exclusive':hex(end),'raw':data.hex(),'instructions':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(data,start)]}
 assert_writable_target(OUT/'native-transfer-handoff-mapped.json').write_text(json.dumps(mapped,indent=2),encoding='utf-8');save()
 print(json.dumps({'status':report['status'],'native_scenarios':len(report['cases']),'server_or_port_owner_mutation_proved':False,'output':str(out.relative_to(ROOT))}))
except BaseException as e:report.update(status='FAILED',error=repr(e));save();raise
