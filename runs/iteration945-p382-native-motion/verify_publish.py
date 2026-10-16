from pathlib import Path
import sys,json,hashlib,re,struct
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'replay'))
from automation.host_paths import assert_writable_target,resolve_host_path
from tools.evidence_write import put,get
from tools.pedis import load,va_to_off
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
from pak_reader import Pak
from cs_reader import read_cs
from sdb_text import walk_sdb
from PIL import Image
assert ROOT==resolve_host_path('project_root');assert_writable_target(Path(__file__))
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
run='runs/iteration945-p382-native-motion';old='runs/iteration945-p382'
nav=read(run+'/navigation.json');obs=read(run+'/observation.json');failed=read(old+'/observation.json')
assert obs['status']=='P382_NATIVE_DIALOGUE_ACTIVE'
assert obs['target']['server']['exact_name_cp1251']=='L1_2.P382_Weaponary_Leader'
assert obs['target']['server']['actor_key']==obs['target']['client']['entity_id']==1
ptr=obs['target']['client']['pointer'];delivery=obs['settled_button_delivery']
assert delivery['cursor_reposition_events']==0 and delivery['hold_s']==.35
assert len(delivery['samples'])==3 and all(x['hit_pointer']==ptr for x in delivery['samples'])
first,last=nav['states'][0],nav['states'][-1]
assert first['hero']['cell']==[279,71] and first['dialogue']['active']==0
assert last['hero']['cell']==[200,56] and last['hero']['cancel5dc']==0
assert last['hero']['interaction_target']==1 and last['hero']['route_remaining']==0
assert last['hero']['queue_read']==last['hero']['queue_write']==3
assert last['dialogue']['active']==1 and last['dialogue']['generation']==1 and last['dialogue']['caller']==22
assert int(last['dialogue']['script'],16)!=0
pans=[e for e in nav['events'] if e['kind']=='camera-only-hover'];assert len(pans)==4
assert all(e['before']!=e['after'] and e['edge']==[0,300] for e in pans)
click_index=next(i for i,s in enumerate(nav['states']) if s['label']=='p382-pre-down')
assert all(s['hero']['pixel']==first['hero']['pixel'] and s['dialogue']['active']==0 for s in nav['states'][:click_index+1])
assert failed['status']=='FAILED' and 'camera pan' in failed['error'] if 'error' in failed else failed['status']=='FAILED'
cleanups={}
for r in (old,run):
 m=read(r+'/manifest.json')
 assert m['status']=='CLEANED' and m['hkcu_restored'] and not m['cleanup_errors'] and not m['remaining_experiment_processes']
 assert m['disposable_reset_after']['baseline_hashes_match'] and not m['disposable_reset_after']['external_writes']
 cleanups[r]={k:m[k] for k in ('status','hkcu_restored','cleanup_errors','remaining_experiment_processes','disposable_reset_after')}
image_path=ROOT/obs['snapshots'][-1]['screenshot'];assert Image.open(image_path).size==(1024,768)
assert hashlib.sha256(image_path.read_bytes()).hexdigest()==obs['snapshots'][-1]['screenshot_sha256']
pakdir=resolve_host_path('pak_data_dir');scripts=Pak(str(pakdir/'scripts.pak'));sdb=Pak(str(pakdir/'sdb.pak'))
resource=r'scripts\dialogs\l1_1\l1_2.p382_weaponary_leader.d382.age.cs';payload=scripts.read(resource);parsed=read_cs(payload)
assert parsed['tier']=='A' and parsed['end']==parsed['size'] and not parsed['out_of_range_links'] and len(parsed['nodes'])==474
assert payload==(ROOT/'corpus/dialogs-base/l1_1'/resource.split('\\')[-1]).read_bytes()
sdb_payload=sdb.read(r'sdb\dialogs\dialogsphrases.sdb');phrases=walk_sdb(sdb_payload)
text_matches={}
for needle in ('Ты чего-то хотел, ученик?','Нет. Всего хорошего.','Могу ли я получить какое-нибудь вооружение?'):
 matches=[{'key':k,'text':v} for k,v in phrases if needle in v]
 assert len(matches)==1,(needle,matches)
 text_matches[needle]=matches[0]
query_ids=['iteration945-intelligence-sync','iteration945-intelligence-value','iteration945-intelligence-arithmetic','iteration945-intelligence-round','iteration945-characteristics-constructor','iteration945-characteristics-record']
queries={}
for q in query_ids:
 m=read('runs/'+q+'/run-manifest.json');assert m['cleanup_verified'] and m['disposable_project_content_unchanged'] and m['headless_return_code']==0
 queries[q]={'cleanup_verified':True,'source_project_content_unchanged':m.get('source_project_content_unchanged'),'disposable_project_content_unchanged':True}
data,base,sections=load();assert hashlib.sha256(data).hexdigest()==obs['snapshots'][-1]['modules']['Server.dll']['sha256']
decode={};md=Cs(CS_ARCH_X86,CS_MODE_32)
for q in ('iteration945-intelligence-sync','iteration945-intelligence-value','iteration945-characteristics-constructor','iteration945-characteristics-record'):
 log=(ROOT/'runs'/q/'query-console.log').read_text(encoding='utf-8')
 match=re.search(r'body \[\[([0-9a-f]+), ([0-9a-f]+)\]\] size (\d+)',log,re.I);assert match,q
 start,end,size=int(match[1],16),int(match[2],16),int(match[3]);assert end-start+1==size
 offset=va_to_off(base,sections,start);assert offset is not None
 raw=data[offset:offset+size];ins=list(md.disasm(raw,start));assert sum(i.size for i in ins)==size and ins[-1].address+ins[-1].size==end+1
 decode[q]={'start':hex(start),'end_inclusive':hex(end),'bytes':size,'sha256':hashlib.sha256(raw).hexdigest(),'raw':raw.hex(),'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]}
assert any(i['mnemonic']=='add' and i['operands'].endswith('0xff0') for i in decode['iteration945-characteristics-record']['instructions'])
static_path=assert_writable_target(ROOT/run/'mapped-bodies.json');static_path.write_text(json.dumps(decode,indent=2)+'\n',encoding='utf-8')
selected=[]
for r in (old,run):
 directory=ROOT/r
 selected.extend(p for p in directory.iterdir() if p.is_file() and p.suffix in ('.py','.json'))
 selected.extend((directory/'screenshots').glob('*.png'))
 selected.extend(ROOT/a['path'] for a in read(r+'/manifest.json')['preserved_runtime_artifacts'])
for q in query_ids:
 selected.extend(p for p in (ROOT/'runs'/q).iterdir() if p.is_file() and p.suffix in ('.py','.json','.log'))
selected=sorted(set(selected));artifacts=[]
for p in selected:
 assert p.is_file();assert_writable_target(p)
 artifacts.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
product={'iteration':945,'status':'PROVEN_NATIVE_P382_ORDINARY_APPROACH_AND_INITIAL_DIALOGUE','named_missing_contract':'Actual P382 actor interaction admission for the authored GetWeapon route and authentic intelligence record source','completion_boundary':'Normal native viewport navigation, exact actor association, path movement and initial P382 dialogue observed end to end. No reply selected. Full equipment effects and executable port semantics remain unsupported.','new_executable_gameplay_behavior':False,'new_native_gameplay_observation':'Hero22 approaches P382 key1 and opens the visible initial equipment-request dialogue through the ordinary click path','production_files_changed':[],'contract':{'initial':first,'admitted':last,'camera_transitions':pans,'settled_button_delivery':delivery,'visible_text_exact_sdb_matches':text_matches,'resource':{'path':resource,'sha256':hashlib.sha256(payload).hexdigest(),'nodes':474,'exact_closure':True,'independent_corpus_byte_match':True},'sdb_sha256':hashlib.sha256(sdb_payload).hexdigest(),'characteristics':{'runtime':last['characteristics'],'constructor':'1402FE96 calls140584F4; latter calls1400D7E4 and assigns vtable140928C0','record_accessor':'vtable+4=140508CC uses occupied Server world slots, requires actor flags+14 bit2, returns actor+FF0 or0','sync':'14007E20 copies71 dwords record->manager+50 through168; non-null updates cache key+14 and invokes slots+C/+10; null clears block without updating key/callbacks','scalar_source':'manager+60 comes from record+10, structurally actor+1000; sampled raw5 is not a claimed final INTELLIGENCE result','remaining_formula':'14007FB0 aggregates selector10 context entries, including integer and scalar-weighted contributions;1400619C rounds; optional manager+17C, stat15 threshold fromCB64, floor/cap. Configuration/initializer and final native return remain unresolved'}},'attempts':[{'run':old,'outcome':'Stops before actor click: SetCursorPos hover12,300 did not change sampled origin; not a P382 admission failure'},{'run':run,'outcome':'Native relative motion plus exact boundary0,300 moves camera; four pans then fresh pointer-gated hold; real approach and visible dialogue','causal_limit':'Boundary coordinate and native motion both changed; necessity of either alone is not isolated'},{'outcome':'Adapter preflight stopped on missing automation import path before launching second native run; fixed before native execution'},{'outcome':'Standalone vtable decoder lacked pefile; changed to existing tools.pedis section mapper; no native runtime affected'}],'cleanup':cleanups,'instrumentation':'ReadProcessMemory only in both native runs; no debugger, code/data writes or forced calls. Six read-only disposable Ghidra queries separately cleanup/hash-verified.','queries':queries,'limits':['No dialogue reply selected; GetWeapon transition, QST transfer, provider28, allocation/notification and quest/XP effects are NOT observed here.','No captured raw5 stat, actor state, LastPhrase/Answer or item seed is supplied to port gameplay.','No production integration: initial strict evaluator intel-call contract and fresh characteristic initializer/formula remain unresolved; native scene admission is not a restored port actor/world.','P618 unchanged-scene terrain boundary from944 remains; no door identity or persistent reachability claim.','Prior owner/ammo, wear/stat/stack/travel/combat/Ivlis/persistence/art/identity and861 historical limits remain.'],'artifacts':artifacts}
product_path=assert_writable_target(ROOT/'evidence/product-iteration-945.json');product_path.write_text(json.dumps(product,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ledger=assert_writable_target(ROOT/'evidence/client-dialogue-cs-20261004.json');put('ITERATION945_P382_NATIVE_APPROACH_INITIAL_DIALOGUE_AND_CHARACTERISTIC_RECORD',{'classification':'PROVEN_RUNTIME_AND_STATIC','product':'evidence/product-iteration-945.json','native_dialogue':last['dialogue'],'source_cell':last['hero']['cell'],'target_key':1,'characteristic_record_offset':'0xFF0','scalar_source_offset':'0x1000','port_gameplay_added':False,'limits':product['limits']},path=ledger)
integrity=assert_writable_target(ROOT/'evidence/host-reassembly-buffer-20261003.json');mark=get('state_integrity',path=integrity);assert mark['recorded_at_iteration']==944 and mark['state_max_lesson']==133 and mark['state_lesson_count']==132
mark['recorded_at_iteration']=945;mark['iteration_945_note']='Ordinary native Hero22 approach opens P382 key1 initial equipment dialogue after four native-motion viewport pans and fresh held-pointer gate. No reply or port reward; characteristic manager+60 structurally maps to actor+1000 via record+FF0. Two runtime cleanups and six disposable query cleanups passed. Lesson max/count133/132 unchanged. See product-iteration-945.json.';put('state_integrity',mark,path=integrity)
print(json.dumps({'status':'PASS','native_dialogue_active':True,'native_reply_selected':False,'new_port_gameplay':False,'artifact_count':len(artifacts),'source_cell':last['hero']['cell'],'characteristic_record':'actor+0xFF0','scalar_source':'actor+0x1000','product':str(product_path)}))
