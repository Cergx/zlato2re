from pathlib import Path
import sys,json,struct,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'.omp/tooling/iteration926-native-engine'))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pe_map import load
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_EBX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
OUT=assert_writable_target(ROOT/'runs/iteration938-item-contract');OUTPUT=assert_writable_target(OUT/'native-application.json')
images=[load(resolve_host_path('runtime_base')/'game'/name) for name in ('GoldenLand.exe','Server.dll')]
expected=['7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff','418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837']
assert [hashlib.sha256(v.data).hexdigest() for v in images]==expected
assert images[0].u32(0x481d7c+8*4)==0x41656a and images[1].u32(0x14092ea0+0xe8)==0x1402d7e8
H=0x20000000;STACK=0x30000000;MANAGER=H;WORLD=H+0x10000;ACTOR=H+0x20000;PLAYER=H+0x22000;CONNECTION=H+0x30000;STOP=H+0xff000
report={'status':'RUNNING','module_sha256':dict(zip(('GoldenLand.exe','Server.dll'),expected)),'boundaries':{'host_slice':'Start415ED5 with a declared connection/stream/stack. Stop at415EA9 after the completed Server callback. This is not a socket/gameplay input test.','0x412E6C':'Read next unsigned stream byte; declared byte-reader boundary.','0x412EC4':'Read next little-endian unsigned16 stream value; declared reader boundary.','0x1400CB64':'Return declared actor1 characteristic0x17 scalar. This is not a recovered skill/stat formula.','0x14025F84':'Record exact notification arguments; UI delivery not emulated.'},'not_stubbed':['Host opcode jump table and payload copy','Server world+E8 receiver1402D7E8','Item dispatcher1404A04C','Mode6 application14044B20','Owner lookup1404BF8C/14004F14','Current-item owner check1404DBEC','Source removal1404D2E0','Destination insertion1404D04C and owner+AC writes','Native Server stack probe1406AA40'],'cases':[]}
def save():OUTPUT.write_text(json.dumps(report,indent=2),encoding='utf-8')
class Machine:
 def __init__(self,*,stat=0,weapon_flags=0x1095,ammo_flags=0xc0400118,protected_extra=False,destination=67,occupied=True):
  self.uc=Uc(UC_ARCH_X86,UC_MODE_32)
  for image in images:
   size=(max(s[2]+max(s[1],s[3]) for s in image.sections)+0xfff)&~0xfff;self.uc.mem_map(image.image_base,size)
   for name,vs,va,rs,raw in image.sections:
    if rs:self.uc.mem_write(image.image_base+va,image.data[raw:raw+rs])
  self.uc.mem_map(H,0x100000);self.uc.mem_map(STACK,0x20000)
  self.stat=stat;self.destination=destination;self.trace=[];self.calls=[];self.returned=False;self.position=0
  self.w(0x14088df8,MANAGER);self.w(0x14088dc4,WORLD);self.w(0x46d830,WORLD);self.w(WORLD,0x14092ea0)
  self.w(MANAGER+0xc,3);self.w(MANAGER+0x10,H+0x1000)
  self.owners={67:H+0x4000,68:H+0x5000,77:H+0x6000}
  for i,(key,pointer) in enumerate(self.owners.items()):self.w(H+0x1000+i*8,key,pointer)
  self.w(MANAGER+0x18,H+0x1800);self.w(MANAGER+0x1c,8);self.w(MANAGER+0x20,H+0x1900)
  self.items={i:H+0x8000+i*0x200 for i in range(1,5)}
  for index,ptr in self.items.items():self.w(H+0x1800+index*4,ptr);self.w(ptr+0xa4,index)
  self.uc.mem_write(H+0x1900,bytes([0x1e if occupied else 0x1c]))
  self.w(self.items[1]+8,3,weapon_flags);self.w(self.items[1]+0x34,1);self.w(self.items[1]+0xa8,713,68,1)
  self.w(self.items[2]+8,10,ammo_flags);self.w(self.items[2]+0x34,50);self.w(self.items[2]+0xa8,919,68,44)
  self.w(self.items[3]+8,18,0xc0000000);self.w(self.items[3]+0x34,100000000);self.w(self.items[3]+0xa8,812,67,3993)
  self.w(self.items[4]+8,10,0xc0400158);self.w(self.items[4]+0x34,50);self.w(self.items[4]+0xa8,919,68,2)
  for i,(key,pointer) in enumerate(self.owners.items()):
   base=H+0x40000+i*0x1000;self.w(pointer+4,key);self.w(pointer+0xc,base);self.w(pointer+0x10,16);self.w(pointer+0x14,base+0x100)
   self.w(pointer+0x130,base+0x200);self.w(pointer+0x134,16);self.w(pointer+0x138,base+0x300)
  self.w(H+0x40000,3);self.uc.mem_write(H+0x40100,b'\x01')
  self.w(H+0x41000,1,2,*([4] if protected_extra else []));self.uc.mem_write(H+0x41100,bytes([7 if protected_extra else 3]))
  self.w(WORLD+0x2564,H+0x24000);self.w(WORLD+0x2568,H+0x24200);self.w(H+0x24200,H+0x24300);self.uc.mem_write(H+0x24300,b'\x02');self.w(WORLD+0x256c,2);self.w(H+0x24004,ACTOR);self.w(ACTOR+0x10,67)
  self.w(WORLD+0x1cf4,H+0x25000);self.w(H+0x25000,PLAYER);self.w(WORLD+0x1cf8,H+0x25200);self.w(H+0x25200,H+0x25300);self.uc.mem_write(H+0x25300,b'\x01');self.w(WORLD+0x1cfc,1);self.w(PLAYER,1)
  self.w(CONNECTION+0x2130,0)
  self.uc.hook_add(UC_HOOK_CODE,self.hook)
 def w(self,address,*values):self.uc.mem_write(address,struct.pack('<'+'I'*len(values),*[x&0xffffffff for x in values]))
 def r(self,address):return struct.unpack('<I',self.uc.mem_read(address,4))[0]
 def ret(self,value,pop):
  sp=self.uc.reg_read(UC_X86_REG_ESP);target=self.r(sp);self.uc.reg_write(UC_X86_REG_EAX,value&0xffffffff);self.uc.reg_write(UC_X86_REG_ESP,sp+4+pop);self.uc.reg_write(UC_X86_REG_EIP,target)
 def hook(self,u,address,size,_):
  self.trace.append(address)
  if address in (STOP,0x415ea9):self.returned=True;u.emu_stop();return
  sp=u.reg_read(UC_X86_REG_ESP)
  if address in (0x412e6c,0x412ec4):
   width=1 if address==0x412e6c else 2;part=self.stream[self.position:self.position+width];assert len(part)==width
   self.position+=width;self.ret(int.from_bytes(part,'little'),0)
  elif address==0x1400cb64:
   args=[self.r(sp+4),self.r(sp+8)];assert args==[1,0x17],args
   self.calls.append({'boundary':'characteristic17','args':args,'value':self.stat});self.ret(self.stat,8)
  elif address==0x14025f84:
   args=[self.r(sp+i*4) for i in range(1,4)];self.calls.append({'boundary':'notification','args':args});self.ret(0,12)
 def snapshot(self):
  owners={}
  for key,pointer in self.owners.items():
   bitmap=bytes(self.uc.mem_read(self.r(pointer+0x14),2));slots=[self.r(self.r(pointer+0xc)+i*4) for i in range(16) if bitmap[i//8]&(1<<(i%8))]
   owners[str(key)]={'items_in_slot_order':slots,'dirty':self.r(pointer+0x18)}
  return {'owners':owners,'items':{str(i):{'owner':self.r(p+0xac),'flags':self.r(p+0xc),'amount':self.r(p+0xb0)} for i,p in self.items.items()},'player_queue_words':[self.r(PLAYER+x) for x in (0x4b0,0x4c0)]}
 def run(self,source=68,mode=6):
  packet=struct.pack('<IIBII',1,1,mode,source,self.destination);self.stream=b'\x08'+struct.pack('<H',len(packet))+packet
  self.position=0;sp=STACK+0x1e000;self.w(sp,STOP);self.w(sp+0x1328,0);self.uc.reg_write(UC_X86_REG_ESP,sp);self.uc.reg_write(UC_X86_REG_EBX,CONNECTION)
  before=self.snapshot()
  try:self.uc.emu_start(0x415ed5,STOP+1,timeout=3_000_000,count=250000)
  except Exception as e:raise RuntimeError({'eip':hex(self.uc.reg_read(UC_X86_REG_EIP)),'last':[hex(x) for x in self.trace[-18:]],'error':repr(e)}) from e
  assert self.returned and self.position==len(self.stream)
  entries=(0x41656a,0x1402d7e8,0x1404a04c,0x14044b20,0x1404bf8c,0x14004f14,0x1404dbec,0x1404d2e0,0x1404d04c,0x1406aa40)
  return {'stream_hex':self.stream.hex(),'before':before,'after':self.snapshot(),'declared_boundaries':self.calls,'native_entries':{hex(a):self.trace.count(a) for a in entries if a in self.trace},'instruction_count':len(self.trace)}
def case(name,m,check):
 data=m.run();check(data);report['cases'].append({'case':name,**data});save()
def expect_moves(data,weapon_owner,ammo_owner):
 assert data['after']['items']['1']['owner']==weapon_owner and data['after']['items']['2']['owner']==ammo_owner,data
 assert data['after']['items']['1']['amount']==1 and data['after']['items']['2']['amount']==44
 assert '0x14044b20' in data['native_entries'] and '0x1406aa40' in data['native_entries']
try:
 def ordinary(d):
  expect_moves(d,67,67);assert d['after']['items']['1']['flags']==0x95 and d['after']['items']['2']['flags']==0xc0000118
  assert d['after']['owners']['68']['items_in_slot_order']==[] and d['after']['owners']['67']['items_in_slot_order']==[3,2,1]
  assert d['after']['owners']['67']['dirty']==2 and d['after']['owners']['68']['dirty']==2
 case('primary_bow_moves_matching_ammo_before_weapon',Machine(),ordinary)
 def asymmetric(d):
  expect_moves(d,77,67);assert d['after']['owners']['77']['items_in_slot_order']==[1] and d['after']['owners']['67']['items_in_slot_order']==[3,2]
 case('ammo_prefers_actor_backpack_not_requested_weapon_destination',Machine(destination=77),asymmetric)
 def alternate(d):
  expect_moves(d,67,67);assert d['after']['items']['1']['flags']==0x95 and d['after']['items']['2']['flags']==0xc0000118
 case('secondary_weapon_slot_selects_secondary_ammo_mask',Machine(weapon_flags=0x2095,ammo_flags=0xc0800118),alternate)
 def unmarked(d):
  expect_moves(d,67,68);assert d['after']['items']['2']['flags']==0xc0400118
 case('no_weapon_slot_bits_does_not_move_ammo',Machine(weapon_flags=0x95),unmarked)
 def denied(d):
  assert d['before']['owners']==d['after']['owners'] and d['before']['items']==d['after']['items'],d
  assert [v['args'] for v in d['declared_boundaries'] if v['boundary']=='notification']==[[1,6,0xb1]]
 case('bit40_weapon_denied_below_characteristic10',Machine(stat=9,weapon_flags=0x10d5),denied)
 case('bit40_weapon_admitted_at_characteristic10',Machine(stat=10,weapon_flags=0x10d5),lambda d:expect_moves(d,67,67))
 def partial(d):
  expect_moves(d,68,67);assert d['after']['items']['1']['flags']==0x1095 and d['after']['items']['4']['owner']==68
  assert d['after']['owners']['68']['items_in_slot_order']==[1,4]
  assert [v['args'] for v in d['declared_boundaries'] if v['boundary']=='notification']==[[1,6,0xb1]]
 case('later_protected_ammo_rejection_does_not_rollback_earlier_ammo_move',Machine(stat=9,protected_extra=True),partial)
 m=Machine();data=m.run(source=67);assert data['before']['owners']==data['after']['owners'] and data['before']['items']==data['after']['items'] and '0x14044b20' not in data['native_entries'];report['cases'].append({'case':'wrong_source_owner_rejected_before_application',**data});save()
 report.update(status='PASS',scope='Native host command8 routing and Server mode6 mutate actual emulated registry/owner memory. Ordinary nonstackable weapon limit1 subset and coupled ammo path only. No port gameplay, live UI gesture, stat recalculation or general equip/stack split semantics are claimed.')
 save();print(json.dumps({'status':'PASS','native_cases':len(report['cases']),'real_owner_mutation':True,'live_game_or_port_equipment':False}))
except BaseException as e:report.update(status='FAILED',error=repr(e));save();raise
