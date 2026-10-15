"""Execute registered RS_TestPersonHasItem and its real resolver/owner/count bodies."""
from pathlib import Path
import ast,sys,json,struct
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
source=ROOT/'runs/iteration938-item-contract/verify_native_application.py';tree=ast.parse(source.read_text(encoding='utf-8'));tree.body=tree.body[:next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Try))];exec(compile(tree,str(source),'exec'),globals())
OUT=assert_writable_target(ROOT/'runs/iteration940-command-contract/native-item-test.json')
PROVIDER=H+0x60000;VTABLE=H+0x61000;CALLBACK=H+0x62000;NAME=H+0x63000;KEY=H+0x63100;RESULT=H+0x63200;TRAMP=STOP-0x100
class TestMachine(Machine):
 def __init__(self,*,quantity=1,present=True,provider=True,actor_type=2,actor_name='Hero',signature=True,wrap=False):
  super().__init__();self.provider=provider;self.provider_calls=[]
  self.w(ACTOR+4,1);self.w(ACTOR+0x14,actor_type);self.uc.mem_write(ACTOR+0x4c,actor_name.encode()+b'\0')
  self.uc.mem_write(NAME,b'Hero\0');self.uc.mem_write(KEY,b'QST_1_0_1\0')
  self.w(0x14089740,NAME,3 if signature else 0,KEY,3,0,0xffffffff)
  self.w(0x14088dfc,PROVIDER);self.w(PROVIDER,VTABLE);self.w(VTABLE+0x2c,CALLBACK)
  self.w(self.items[1]+8,25,0x80000028);self.w(self.items[1]+0xa8,971,67 if present else 68,quantity)
  if present:self.w(H+0x40004,1);self.uc.mem_write(H+0x40100,b'\x03');self.uc.mem_write(H+0x41100,b'\x02')
  if wrap:
   self.w(self.items[2]+0xa8,971,67,0xffffffff);self.w(H+0x40008,2);self.uc.mem_write(H+0x40100,b'\x07');self.uc.mem_write(H+0x41100,b'\0')
  self.uc.mem_write(TRAMP,b'\xdd\x1d'+struct.pack('<I',RESULT)+b'\xe9'+struct.pack('<i',STOP-(TRAMP+11)))
 def hook(self,u,address,size,_):
  if address==CALLBACK:
   sp=u.reg_read(UC_X86_REG_ESP);name=self.r(sp+4);out=self.r(sp+8);assert name==KEY
   self.provider_calls.append({'input':'QST_1_0_1','out_reference':971,'success':self.provider})
   self.w(out,971);self.ret(int(self.provider),8);return
  super().hook(u,address,size,_)
 def execute(self):
  sp=STACK+0x1e000;self.w(sp,TRAMP);self.uc.reg_write(UC_X86_REG_ESP,sp);before=self.snapshot()
  try:self.uc.emu_start(0x14040144,STOP+1,timeout=3_000_000,count=250000)
  except Exception as e:raise RuntimeError({'eip':hex(self.uc.reg_read(UC_X86_REG_EIP)),'last':[hex(x) for x in self.trace[-16:]],'error':repr(e)}) from e
  assert self.returned and before==self.snapshot()
  return {'return_f64':struct.unpack('<d',self.uc.mem_read(RESULT,8))[0],'provider_calls':self.provider_calls,'native_entries':{hex(a):self.trace.count(a) for a in (0x14040144,0x14038c6c,0x1402914c,0x14029270,0x1404bf8c,0x1404c574,0x1404dbec) if a in self.trace},'inventory_unchanged':True,'instructions':len(self.trace)}
report={'status':'RUNNING','scope':'Synthetic declared actor/owner registry with actual Server command, signature, name resolver and signed count bytes; provider+2c is a declared reference resolution boundary. Not native dialogue admission or port gameplay.','module_sha256':expected[1],'cases':[]}
try:
 for label,kwargs,want in [('present_positive',{},1.),('missing_from_current_owner',{'present':False},0.),('zero_amount',{'quantity':0},0.),('negative_signed_amount',{'quantity':0xffffffff},0.),('wrapped_sum_zero',{'wrap':True},0.),('missing_provider_reference',{'provider':False},0.),('type10_fallback',{'actor_type':0x10},1.),('wrong_exact_name',{'actor_name':'hero'},0.),('invalid_argument_type',{'signature':False},0.)]:
  result=TestMachine(**kwargs).execute();assert result['return_f64']==want,(label,result)
  report['cases'].append({'case':label,'fixture':kwargs,**result})
 report['status']='PASS'
finally:OUT.write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'status':report['status'],'native_cases':len(report['cases']),'actual_handlers_and_counts':True}))
