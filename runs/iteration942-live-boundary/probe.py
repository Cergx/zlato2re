"""Bounded, code-restoring observer; only instrumentation bytes are written."""
import sys,ctypes as C,struct,time,threading,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
from tools import _native_door_registration_probe as low
from tools.pe_map import load
SITES=(0x120c86b8,0x120c8819,0x120c8942,0x120c8c4e,0x120c80a4,0x120c7358,0x4167fb,0x140294a0,0x14034228,0x14017aa4,0x14035368)
class Probe:
 def __init__(self,pid,run,modules):
  self.pid=pid;self.run=assert_writable_target(run);self.stop=threading.Event();self.ready=threading.Event();self.phase='baseline';self.error=None;self.result={'sites':[hex(a) for a in SITES],'counts':{},'arm':[],'restore':[]};self.modules=modules
  self.thread=threading.Thread(target=self.work,name='iteration942-probe',daemon=False)
 def start(self):
  self.thread.start()
  if not self.ready.wait(15):raise RuntimeError('probe attach timeout')
  if self.error:raise RuntimeError(self.error)
 def close(self):
  self.stop.set();self.thread.join(20)
  if self.thread.is_alive():raise RuntimeError('probe did not detach')
  if self.error:raise RuntimeError(self.error)
  assert self.result.get('detach') and all(r['matches'] for r in self.result['restore'])
 def work(self):
  k=low.k;ph=None;original={};pending={};attached=False;armed=False;in_event=None
  path=assert_writable_target(self.run/'hits.jsonl');summary=assert_writable_target(self.run/'probe.json')
  try:
   expected=resolve_host_path('runtime_work')/'game/GoldenLand.exe'
   from automation.goldenctl import process_rows
   rows=[r for r in process_rows() if r['pid']==self.pid];assert len(rows)==1 and Path(rows[0]['executable_path']).resolve()==expected.resolve()
   ph=k.OpenProcess(low.ALL,False,self.pid);assert ph,('OpenProcess',C.get_last_error())
   for name,sha in [('GoldenLand.exe','7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff'),('Client.dll','fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16'),('Server.dll','418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837')]:
    p=resolve_host_path('runtime_work')/'game'/name;data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==sha,('hash',name)
    image=load(p);module=[m for m in self.modules if m['name'].casefold()==name.casefold()]
    identities={(str(Path(m['path']).resolve()).casefold(),int(m['base'],16),m['image_size']) for m in module}
    assert len(identities)==1 and next(iter(identities))[0]==str(p.resolve()).casefold(),('module_identity',name,module)
    assert next(iter(identities))[1]==image.image_base,('base',name,module)
    self.result.setdefault('validated_modules',{})[name]={'raw_records':len(module),'identity':list(next(iter(identities))),'sha256':sha}
    for a in SITES:
     try:o=image.va2off(a)
     except ValueError:continue
     prefix=data[o:o+8];live=low.read(ph,a,8);assert live==prefix and prefix[0]!=0xcc,('prefix',name,hex(a),live.hex(),prefix.hex())
     original[a]=prefix[:1]
   assert set(original)==set(SITES)
   assert k.DebugActiveProcess(self.pid);attached=True;assert k.DebugSetProcessKillOnExit(False)
   deadline=time.monotonic()+150
   with path.open('x',encoding='utf-8',buffering=1) as log:
    while time.monotonic()<deadline:
     if self.stop.is_set() and not pending:break
     ev=low.EV()
     if not k.WaitForDebugEvent(C.byref(ev),100):continue
     in_event=ev
     if not armed:
      for a,b in original.items():
       low.patch(ph,a,b'\xcc');assert low.read(ph,a,1)==b'\xcc';self.result['arm'].append({'address':hex(a),'original':b.hex(),'verified':True})
      armed=True;self.ready.set()
     raw=bytes(ev.u);ex=struct.unpack_from('<I',raw,0)[0] if ev.code==low.EXC else 0
     aa=[struct.unpack_from('<Q',raw,16)[0]&0xffffffff,struct.unpack_from('<I',raw,12)[0]]
     addr=next((a for a in aa if a in original),None)
     if ev.code==low.EXC and ((ex in low.BREAKS and addr is not None) or (ex in low.SINGLE_BREAKS and ev.tid in pending)):
      th=k.OpenThread(0x1fffff,False,ev.tid);ctx=C.create_string_buffer(716);struct.pack_into('<I',ctx,0,0x1003f)
      try:
       assert k.Wow64GetThreadContext(th,ctx)
       if ex in low.SINGLE_BREAKS:
        a=pending.pop(ev.tid);low.patch(ph,a,b'\xcc');struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]&~0x100)
       else:
        regs={n:struct.unpack_from('<I',ctx,o)[0] for n,o in [('edi',156),('esi',160),('ebx',164),('edx',168),('ecx',172),('eax',176),('ebp',180),('esp',196)]}
        esp=regs['esp'];owner=low.u32(ph,0x12110f28);world=low.u32(ph,0x14088dc4)
        def word(a):return low.u32(ph,a) if a and 0x10000<=a<0xfffffff0 else None
        def fields(p,offsets):return {hex(o):word(p+o) for o in offsets} if p else {}
        r={'time':time.time(),'phase':self.phase,'site':hex(addr),'tid':ev.tid,'registers':regs,'stack_raw':low.read(ph,esp,28).hex(),'owner':owner,'owner_fields':fields(owner,[0x418,0x41c,0x420,0x424,0x428,0x42c,0x430,0x434,0x6e8,0x6f0]),'input_fields':fields(word(0x12110f48),[0xf4c,0xf58,0xf94,0xf98]),'world':world}
        gates={}
        for g,o,n in [(0x12110cd0,0x951,1),(0x12110bec,0x198,4),(0x12110eb0,0x25,1),(0x12110ecc,4,1),(0x1211099c,0xc,4),(0x12110ce0,0x68,4),(0x12110ed4,0x13c,4)]:
         p=word(g);gates[hex(g)+'+'+hex(o)]=low.read(ph,p+o,n).hex() if p else None
        r['preproducer_gates_raw']=gates
        table=word(world+0x1cf4) if world else None;r['selection_table']=table
        indexes={0}
        if addr==0x140294a0:indexes.add(word(esp+4))
        if addr==0x4167fb:indexes.add(word(esp))
        r['selected_sources']={str(i):{'record':word(table+4*i),'key':word(word(table+4*i))} for i in indexes if table and i is not None and 0<=i<64}
        log.write(json.dumps(r,separators=(',',':'))+'\n');log.flush()
        key=self.phase+':'+hex(addr);self.result['counts'][key]=self.result['counts'].get(key,0)+1
        if sum(self.result['counts'].values())>=15000:self.stop.set()
        low.patch(ph,addr,original[addr]);struct.pack_into('<I',ctx,184,addr);struct.pack_into('<I',ctx,192,struct.unpack_from('<I',ctx,192)[0]|0x100);pending[ev.tid]=addr
       assert k.Wow64SetThreadContext(th,ctx)
      finally:k.CloseHandle(th)
      status=low.CONT
     else:status=low.NOT_HANDLED if ev.code==low.EXC and ex not in low.BREAKS+low.SINGLE_BREAKS else low.CONT
     assert k.ContinueDebugEvent(ev.pid,ev.tid,status);in_event=None
   self.result['pending_at_close']=dict(pending);assert not pending
  except BaseException as e:self.error=repr(e);self.result['error']=self.error;self.ready.set()
  finally:
   if ph and attached:
    for a,b in original.items():
     try:low.patch(ph,a,b);self.result['restore'].append({'address':hex(a),'original':b.hex(),'readback':low.read(ph,a,1).hex(),'matches':low.read(ph,a,1)==b})
     except BaseException as e:self.result['restore'].append({'address':hex(a),'matches':False,'error':repr(e)})
    if in_event:k.ContinueDebugEvent(in_event.pid,in_event.tid,low.CONT)
    self.result['detach']=bool(k.DebugActiveProcessStop(self.pid))
   if ph:k.CloseHandle(ph)
   summary.write_text(json.dumps(self.result,indent=2),encoding='utf-8')
