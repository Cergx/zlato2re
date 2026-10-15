from pathlib import Path
import sys,json,struct,hashlib,builtins
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'replay')]
from automation.host_paths import resolve_host_path,assert_writable_target
from pak_reader import Pak
from input_play import _kotar_initial_world_inputs,_initial_kotar_page,_kotar_script_nodes,_observed_kotar_pages
from dialogue_delivery import DialogueDelivery
OUT=assert_writable_target(ROOT/'runs/iteration935-startup-state')
pakdir=resolve_host_path('pak_data_dir')
scripts=Pak(pakdir/'scripts.pak');levels=Pak(pakdir/'levels.pak');sdb=Pak(pakdir/'sdb.pak')
fixture=json.loads((ROOT/'evidence/scenarios/kotar-initial-world-inputs.json').read_text(encoding='utf-8'))
expected={name:struct.unpack('<dI',bytes.fromhex(row['raw_hex'])) for name,row in fixture['variables'].items()}
real_open=builtins.open
def reject_fixture(file,*args,**kwargs):
 if str(file).endswith('kotar-initial-world-inputs.json'):raise AssertionError('captured bootstrap read')
 return real_open(file,*args,**kwargs)
builtins.open=reject_fixture
try:
 values=_kotar_initial_world_inputs(scripts)
 page=_initial_kotar_page(levels,sdb,'l1_3',_kotar_script_nodes(scripts),values)
finally:builtins.open=real_open
assert all(expected[name]==(value,0) for name,value in values.items())
native=_observed_kotar_pages(levels,sdb,'l1_3')[0]
context,header=DialogueDelivery(0,True).page(page['keys'][0],page['keys'][1:])
assert page['keys']==native['keys'] and header==native['record'][:12]
resource='scripts\\dialogs_special\\zlato_vars.scr';payload=scripts.read(resource)
lines=[{'line':n,'declaration':line.partition('//')[0].strip()} for n,line in enumerate(payload.decode('cp1251').splitlines(),1) if any(name in line.partition('//')[0].split() for name in values)]
assert len(lines)==3
result={'status':'PASS','resource':resource,'resource_sha256':hashlib.sha256(payload).hexdigest(),'declarations':lines,'values':values,'native_raw_slot_comparison':{name:{'value':expected[name][0],'kind':expected[name][1],'agrees':True} for name in values},'captured_bootstrap_reads_blocked':True,'initial_keys':page['keys'],'calculated_header':header.hex(),'native_header':native['record'][:12].hex(),'native_control':'evidence/scenarios/kotar-initial-world-inputs.json','limit':'Subset source/value equivalence, not a complete pre-dialogue write census or actor admission.'}
assert_writable_target(OUT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
