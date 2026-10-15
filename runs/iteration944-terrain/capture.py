from pathlib import Path
import struct,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
def capture(g,s,label):
 if label not in ('target-preclick','target-postclick-12s'):return
 from automation.host_paths import resolve_host_path,assert_writable_target
 from tools.pe_map import load
 from automation.goldenctl import process_rows
 run=assert_writable_target(resolve_host_path('project_root')/'runs/iteration944-terrain')
 expected=(resolve_host_path('runtime_work')/'game/GoldenLand.exe').resolve()
 matches=[r for r in process_rows() if r['pid']==s['pid']];assert len(matches)==1 and Path(matches[0]['executable_path']).resolve()==expected
 h=g['K'].OpenProcess(0x410,False,s['pid']);assert h
 try:
  read=lambda p,n:g['read_exact'](h,p,n)
  u=lambda p:g['u32'](h,p)
  api=u(0x14088e30);vt=u(api);assert u(vt+0x64)==0x426234
  host=load(resolve_host_path('authoritative_zlato2')/'GoldenLand.exe');offset=host.va2off(0x426234);code=host.data[offset:offset+0x5b];assert read(0x426234,0x5b)==code
  manager=u(0x14088da8);w,ht=struct.unpack('<2I',read(api+0x328,8));assert (w,ht)==struct.unpack('<2I',read(manager+0x50,8));assert 0<w*ht<1000000
  cols=(w+1)//2;rows=(ht+1)//2;table=u(api+0x330);pointers=struct.unpack('<'+'I'*cols,read(table,4*cols))
  terrain=b''.join(read(p,0x28*rows) for p in pointers)
  occupancy=read(u(0x14088dac),4*w*ht)
  actors={}
  for key in ('1','5','22'):
   records=s['server_type2_actor_records_by_key'][key];assert len(records)==1;p=int(records[0]['pointer'],16)
   actors[key]={'pointer':hex(p),'name':records[0]['exact_name_cp1251'],'fields':{hex(o):u(p+o) for o in [4,0x18,0x1c,0x5dc,0x604,0x608,0x60c,0x610,0x2670,0x2674]},'queue_raw':read(p+0x2788,0x21c).hex()}
  files={}
  for name,data in [('terrain-columns',terrain),('occupancy',occupancy)]:
   dest=assert_writable_target(run/(label+'-'+name+'.bin'));assert not dest.exists();dest.write_bytes(data);files[name]={'path':dest.relative_to(ROOT).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
  row={'label':label,'pid':s['pid'],'method':'ReadProcessMemory only; no debugger/code/data writes','width':w,'height':ht,'column_count':cols,'paired_rows':rows,'terrain_record_stride':40,'terrain_flags_offset':0,'terrain_bit':256,'quadrant_shift':'(x&1)+2*(y&1)','host_method':hex(0x426234),'host_method_complete_byte_match':True,'host_method_sha256':hashlib.sha256(code).hexdigest(),'actors':actors,'files':files}
  dest=assert_writable_target(run/(label+'-world.json'));assert not dest.exists();dest.write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
 finally:g['K'].CloseHandle(h)
