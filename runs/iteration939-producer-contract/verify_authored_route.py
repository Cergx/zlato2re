from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'replay'))
from automation.host_paths import resolve_host_path,assert_writable_target
from pak_reader import Pak
from cs_reader import read_cs
from cs_dialogue import evaluate_supported_dialogue,UnsupportedDialogueScript
from inventory import technical_item_references
from item_catalog import parse_tag4_item_record
pakdir=resolve_host_path('pak_data_dir');sp=Pak(str(pakdir/'scripts.pak'));sdb=Pak(str(pakdir/'sdb.pak'));items=Pak(str(pakdir/'items.pak'))
paths={'warehouse':r'scripts\dialogs\l1_1\l1.p618_svet_1zav.d618.age.cs','leader':r'scripts\dialogs\l1_1\l1_2.p382_weaponary_leader.d382.age.cs','kotar':r'scripts\dialogs\l1_1\l1_3.p1_kotar.d1.age.cs'}
parsed={k:read_cs(sp.read(v)) for k,v in paths.items()}
for p in parsed.values():assert p['tier']=='A' and p['end']==p['size'] and not p['out_of_range_links']
for label in ('warehouse','leader'):
 independent=ROOT/'corpus/dialogs-base/l1_1'/paths[label].split('\\')[-1]
 assert independent.read_bytes()==sp.read(paths[label]), label
assert len(parsed['kotar']['nodes'])==1154
assert any(n.tag==48 and n.f64==0x05000004 for n in parsed['kotar']['nodes'])
nodes=parsed['warehouse']['nodes'];state={'LastPhrase':49,'LastAnswer':2068,'L1_Svetlograd_n1_GetWeapon':0}
result=evaluate_supported_dialogue(nodes,state)
assert result['phrase_key']==2117 and result['reply_keys']==(2075,)
assert [(c['reference'],c['amount']) for c in result['item_commands']]==[('BOW_1_01_1',1),('ARW_1_0_2',50)]
try:
 control=evaluate_supported_dialogue(nodes,{**state,'LastAnswer':0})
except UnsupportedDialogueScript as e:
 assert str(e)=='path produced neither D_Say nor close request'
 control={'rejected':str(e)}
else:
 assert not control['item_commands']
failures={}
for label,graph,entry in [('warehouse_initial',nodes,{'LastPhrase':0,'LastAnswer':0,'L1_Svetlograd_n1_GetWeapon':0}),('warehouse_completion',nodes,{'LastPhrase':2117,'LastAnswer':2075,'L1_Svetlograd_n1_GetWeapon':0}),('leader_initial',parsed['leader']['nodes'],{'LastPhrase':0,'LastAnswer':0,'L1_Svetlograd_n1_GetWeapon':0})]:
 try:evaluate_supported_dialogue(graph,entry)
 except UnsupportedDialogueScript as e:failures[label]=str(e)
 else:raise AssertionError(label+' unexpectedly supported')
refs=technical_item_references(sdb.read(r'sdb\items\tech_names.sdb'));templates={}
for name in ('BOW_1_01_1','ARW_1_0_2','QST_1_0_1'):
 ref=refs[name];payload=items.read(r'items\data\%d.itm'%ref);template=parse_tag4_item_record(payload)
 templates[name]={'reference':ref,'prefix':template['unresolved_header'],'sha256':hashlib.sha256(payload).hexdigest()}
assert templates['BOW_1_01_1']['reference']==713 and templates['BOW_1_01_1']['prefix'][0]==3
assert templates['BOW_1_01_1']['prefix'][2]==1
assert templates['ARW_1_0_2']['prefix'][2]==50
# Preserve exact nodes, not inferred command names for unsupported IDs.
def serial(n):return {'tag':n.tag,'dword':{hex(k):v for k,v in n.dword.items()},'f64':n.f64,'s':n.s.decode('ascii') if n.s else None}
selected={'warehouse':[26,27,28,370,371,372,376,378,379,380,382,386,388,392,394,395,481,485,490,493,498,503], 'leader':[148,149,150,153,158,163,164,165,166,167,183,184,185,188,193,198,199,200,201,202]}
report={'status':'PASS','scope':'Exact packaged graph and strict evaluator conditional grant slice only; declared LastPhrase49/LastAnswer2068 is a diagnostic, not native admission or a restored playable scene. No item commands applied to port state.','resources':{label:{'path':path,'sha256':hashlib.sha256(sp.read(path)).hexdigest(),'nodes':len(parsed[label]['nodes']),'exact_closure':True} for label,path in paths.items()},'conditional_input':state,'conditional_output':result,'wrong_answer_control':control,'unsupported_entry_and_completion':failures,'templates':templates,'selected_nodes':{label:{str(i):serial(parsed[label]['nodes'][i]) for i in indices} for label,indices in selected.items()},'remaining_contracts':['Actual actor/dialogue admission to P382/P618','Receiving semantics of05000000 item query and04000000 characteristic query for these paths','Full terminal GetWeapon write, quest stage/complete,04000005 effect and close','Native creation/insertion for eligible weapon plus50-arrow stack','Session actor/owner/travel continuity'],'no_production_changes':True}
out=assert_writable_target(ROOT/'runs/iteration939-producer-contract/authored-route.json');out.write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','bow_reference':templates['BOW_1_01_1']['reference'],'grant_amounts':[c['amount'] for c in result['item_commands']],'unsupported_boundaries':failures}))
