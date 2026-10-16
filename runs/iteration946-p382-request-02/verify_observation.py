from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'replay'))
from automation.host_paths import assert_writable_target,resolve_host_path
from pak_reader import Pak
from sdb_text import walk_sdb
from inventory import technical_item_references
from PIL import Image
assert ROOT==resolve_host_path('project_root');assert_writable_target(Path(__file__))
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
run='runs/iteration946-p382-request-02';first='runs/iteration946-p382-request'
a=read(run+'/request-observation.json');failed=read(first+'/request-observation.json')
assert failed['status']=='FAILED' and failed['error']=='AssertionError: ' and not failed['reply_inputs']
assert failed['snapshots'][0]['named']['variables']['LastPhrase']['double']==0
assert a['status']=='ONE_EQUIPMENT_REQUEST_OBSERVED' and len(a['reply_inputs'])==1
assert a['reply_inputs'][0]['client_point']==[440,574]
assert a['reply_inputs'][0]['record']['move_events']==6 and a['reply_inputs'][0]['record']['down_events']==a['reply_inputs'][0]['record']['up_events']==1
assert a['gates'][0]['pass'] and a['gates'][0]['mean_abs_luma']==a['gates'][0]['changed_gt8_fraction']==0
snap=a['snapshots'];assert [s['label'] for s in snap]==['request-before','request-after-1s','request-after-settle']
expected=[(1,0,0),(2,2033,2036),(2,2033,2036)]
for s,(generation,phrase,answer) in zip(snap,expected):
 assert s['context_before']==s['context_after'] and s['context_after']['generation']==generation and s['context_after']['active']==1 and s['context_after']['caller']==22
 values=s['named']['variables'];assert values['LastPhrase']['double']==phrase and values['LastAnswer']['double']==answer
 assert values['L1_Svetlograd_n1_GetWeapon']['double']==0 and values['intel']['double']==5 and values['Kotar_povtor']['double']==1
 assert all(v['stable'] for v in values.values())
 p=ROOT/s['screenshot'];assert Image.open(p).size==(1024,768) and hashlib.sha256(p.read_bytes()).hexdigest()==s['screenshot_sha256']
assert len({s['context_after']['script'] for s in snap})==1

def semantic_owners(s):
 owners=s['owners'];rows={}
 assert all(c['status']=='resolved' for c in owners['containers'].values())
 for key,c in owners['containers'].items():
  assert all(i['stable'] for i in c['items'])
  rows[key]={'pointer':c['pointer'],'items':[{k:i[k] for k in ('owner_slot','registry_index','pointer','kind','reference','amount','max_stack_raw')} for i in c['items']]}
 return {'actors':owners['actors'],'containers':rows}
base=semantic_owners(snap[0]);assert all(semantic_owners(s)==base for s in snap[1:])
assert len(base['containers'])==6 and sum(len(c['items']) for c in base['containers'].values())==11
raws=[{k:[i['sha256'] for i in c['items']] for k,c in s['owners']['containers'].items()} for s in snap]
raw_equal=all(r==raws[0] for r in raws[1:])
pakdir=resolve_host_path('pak_data_dir');pak=Pak(str(pakdir/'sdb.pak'));payload=pak.read(r'sdb\dialogs\dialogsphrases.sdb');records=walk_sdb(payload)
text={}
for needle in ('В принципе можешь. А зачем оно тебе?','Это не важно. Просто выдай мне оружие.','Ладно, я пошутил. Пока.'):
 matches=[{'key':k,'text':v} for k,v in records if needle in v];assert len(matches)==1,(needle,matches)
 text[needle]=matches[0]
refs=technical_item_references(pak.read(r'sdb\items\tech_names.sdb'))
refs={k:refs[k] for k in ('BOW_1_01_1','ARW_1_0_2','QST_1_0_1')};assert refs=={'BOW_1_01_1':713,'ARW_1_0_2':919,'QST_1_0_1':971}
clean={}
for r in (first,run):
 m=read(r+'/manifest.json');assert m['status']=='CLEANED' and m['hkcu_restored'] and not m['cleanup_errors'] and not m['remaining_experiment_processes']
 assert m['disposable_reset_after']['baseline_hashes_match'] and not m['disposable_reset_after']['external_writes']
 clean[r]={k:m[k] for k in ('status','hkcu_restored','cleanup_errors','remaining_experiment_processes','disposable_reset_after')}
plan=read(run+'/request-plan.json');hashes={k.replace('\\','/'):v for k,v in plan['source_hashes'].items()};assert hashes['tools/observe_p382_equipment_request.py']==hashlib.sha256((ROOT/'tools/observe_p382_equipment_request.py').read_bytes()).hexdigest()
old=read(first+'/request-plan.json');hashes={k.replace('\\','/'):v for k,v in old['source_hashes'].items()};assert hashes['tools/observe_p382_equipment_request.py']==hashlib.sha256((ROOT/first/'runner-at-attempt.py').read_bytes()).hexdigest()
report={'status':'PASS','ordinary_reply_input_count':1,'observed_dialogue':{'before_generation':1,'after_generation':2,'caller':22,'LastPhrase':[0,2033,2033],'LastAnswer':[0,2036,2036],'visible_result_exact_sdb_text':text,'key_provenance':'Result-page keys are unique exact text joins, not a Type12 record capture. Named post-selection LastPhrase2033/LastAnswer2036 directly observed.'},'observed_named_state':{'L1_Svetlograd_n1_GetWeapon':[0,0,0],'intel':[5,5,5],'Kotar_povtor':[1,1,1]},'owner_comparison':{'sampled_actors':base['actors'],'owners':base['containers'],'owner_handle_and_semantic_item_changes':False,'all_raw_item_records_identical':raw_equal,'resolved_owner_count':6,'item_count':11,'reference_names':refs},'observation_interval_seconds':snap[-1]['monotonic']-snap[0]['monotonic'],'cleanup':clean,'limits':['Only named slots listed here and six sampled current/equipment owners are covered; no full-world-state or registry-mutation census.','No bow, arrows or QST transfer observed in sampled owners. This does not prove no item creation elsewhere.','No XP/allocation/notification/quest-completion or full intelligence initializer/formula inference.','No second dialogue reply. The result asks why a weapon is wanted, not route completion.','Captured native intel5 is an observation, never a production seed.']}
report['text_provenance']={'resource':r'sdb\dialogs\dialogsphrases.sdb','payload_sha256':hashlib.sha256(payload).hexdigest(),'payload_bytes':len(payload),'decoder':'replay.sdb_text.walk_sdb, exact-closure walk'}
assert_writable_target(ROOT/run/'verified-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','reply_inputs':1,'generations':[1,2,2],'named_GetWeapon':[0,0,0],'sampled_owner_changes':False,'all_raw_items_identical':raw_equal,'result_text_keys':[v['key'] for v in text.values()],'evidence':run+'/verified-result.json'}))
