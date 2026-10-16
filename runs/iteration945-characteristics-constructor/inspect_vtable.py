from pathlib import Path
import sys,struct,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from tools.pedis import load,va_to_off
source=resolve_host_path('authoritative_zlato2',must_exist=True)/'Server.dll'
data,base,sections=load()
assert base==0x14000000
va=0x140928c0;rva=va-base
section=next(s for s in sections if s[1]<=rva and rva+0x24<=s[1]+s[4])
offset=va_to_off(base,sections,va);assert offset is not None
raw=data[offset:offset+0x24];assert len(raw)==0x24
result={'source':str(source),'sha256':hashlib.sha256(data).hexdigest(),'image_base':hex(base),'vtable':hex(va),'section':section[0],'raw':raw.hex(),'slots':{hex(i*4):hex(v) for i,v in enumerate(struct.unpack('<9I',raw))},'claim':'constructor assigns this vtable; slot +4 is the sync record accessor, implementation still requires decode'}
assert result['slots']['0x4']=='0x140508cc'
native=json.loads((ROOT/'runs/iteration945-p382-native-motion/navigation.json').read_text(encoding='utf-8'))['states'][-1]['characteristics']
assert result['vtable']==native['vtable'] and result['raw']==native['vtable_raw']
assert_writable_target(Path(__file__).with_name('vtable.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
