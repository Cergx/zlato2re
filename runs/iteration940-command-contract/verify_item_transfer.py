"""Failed native transfer probe: retain the exact missing provider boundary, not a passing handoff."""
from pathlib import Path
import ast,json,struct
ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'runs/iteration940-command-contract/verify_item_test.py';tree=ast.parse(source.read_text(encoding='utf-8'));tree.body=tree.body[:next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Try))];exec(compile(tree,str(source),'exec'),globals())
OUT=assert_writable_target(ROOT/'runs/iteration940-command-contract/native-item-transfer.json');DEST=H+0x26000;DESTNAME=H+0x63400
class TransferMachine(TestMachine):
 def __init__(self,amount=1,present=True,destination_owner=77,source_inactive=False):
  super().__init__(present=present);self.side_effect_boundaries=[]
  self.w(WORLD+0x256c,3);self.w(H+0x24008,DEST);self.uc.mem_write(H+0x24300,b'\x06')
  self.w(DEST+4,2);self.w(DEST+0x10,destination_owner);self.w(DEST+0x14,2);self.uc.mem_write(DEST+0x4c,b'L1.P618_Svet_1Zav\0')
  self.uc.mem_write(DESTNAME,b'L1.P618_Svet_1Zav\0');self.w(ACTOR+0x150,int(source_inactive))
  self.w(0x14089740,NAME,3,DESTNAME,3,KEY,3,amount,0,0,0xffffffff)
 def hook(self,u,address,size,_):
  if address in (0x1402ee60,0x140482e8):
   sp=u.reg_read(UC_X86_REG_ESP);count=2 if address==0x1402ee60 else 4
   self.side_effect_boundaries.append({'entry':hex(address),'ecx':hex(u.reg_read(UC_X86_REG_ECX)),'args_raw':[self.r(sp+4+i*4) for i in range(count)]});self.ret(0,count*4);return
  super().hook(u,address,size,_)
 def transfer(self):
  sp=STACK+0x1e000;self.w(sp,TRAMP);self.uc.reg_write(UC_X86_REG_ESP,sp);before=self.snapshot()
  try:self.uc.emu_start(0x140401dc,STOP+1,timeout=3_000_000,count=250000)
  except Exception as e:raise RuntimeError({'eip':hex(self.uc.reg_read(UC_X86_REG_EIP)),'last':[hex(x) for x in self.trace[-16:]],'error':repr(e)}) from e
  assert self.returned
  return {'before':before,'after':self.snapshot(),'return_f64':struct.unpack('<d',self.uc.mem_read(RESULT,8))[0],'boundaries':self.side_effect_boundaries,'reference_provider':self.provider_calls,'native_entries':{hex(a):self.trace.count(a) for a in (0x140401dc,0x14038c6c,0x14048790,0x1404c690,0x1404a04c,0x1404bf8c,0x1404d2e0,0x1404d04c) if a in self.trace},'instructions':len(self.trace)}
report={'status':'RUNNING','module_sha256':expected[1],'scope':'Research fixture only. World1402EE60 and notification140482E8 are declared recorded boundaries. Actual handoff is NOT VERIFIED; provider+28 name lookup and subsequent creation/allocation are not supplied. No port/game state or live memory is modified.','cases_passed':0}
m=TransferMachine()
try:
 data=m.transfer()
 report.update(status='UNEXPECTEDLY_COMPLETED',result=data)
 raise AssertionError('Provider-gap probe unexpectedly completed; re-investigate fixture')
except RuntimeError as e:
 pc=m.uc.reg_read(UC_X86_REG_EIP)
 if pc!=0 or 0x1404a861 not in m.trace:raise
 report.update(status='OPEN_PROVIDER_28_GAP',error=str(e),failed_eip=hex(pc),last_instructions=[hex(x) for x in m.trace[-16:]],instruction_count=len(m.trace),reference_provider=m.provider_calls,boundaries=m.side_effect_boundaries,limit='Mode0 reached provider vtable+28 at1404A861, fetched zero because this fixture supplies only provider+2C. No complete transfer, owner mutation, partial/negative quantity case, or ablation is claimed.')
finally:OUT.write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'status':report['status'],'native_transfer_verified':False,'cases_passed':0}))
