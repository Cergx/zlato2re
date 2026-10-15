from pathlib import Path
import sys,json,hashlib,os
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
from automation.goldenctl import process_rows
from tools.evidence_write import put
assert ROOT==resolve_host_path('project_root')
def load(rel):return json.loads((ROOT/rel).read_text(encoding='utf-8'))
fresh=load('runs/iteration939-producer-contract/fresh-consumer.json');route=load('runs/iteration939-producer-contract/authored-route.json');query=load('runs/iteration939-fresh-owner-consumer/run-manifest.json')
assert fresh['status']==route['status']=='PASS'
assert query['headless_return_code']==0 and query['query_verifier_success'] and query['disposable_project_content_unchanged'] and query['cleanup_verified']
assert not query['processes_matching_unique_copy_after_cleanup'] and not query['disposable_project_locks_after_query']
rows=process_rows();assert any(r['pid']==os.getpid() for r in rows)
remaining=[r for r in rows if r['name'].casefold() in ('goldenland.exe','dxwnd.exe')];assert not remaining,remaining
artifacts=['runs/iteration939-producer-contract/'+n for n in ('verify_fresh_consumer.py','fresh-consumer.json','verify_authored_route.py','authored-route.json')]+['runs/iteration939-fresh-owner-consumer/run-manifest.json','runs/iteration939-fresh-owner-consumer/query-console.log']
evidence={'iteration':939,'status':'RESEARCH_ONLY_DIRECT_FRESH_PRODUCER_HYPOTHESIS_REFUTED_AND_AUTHORED_BOW_ROUTE_NARROWED','new_executable_gameplay_behavior':False,'production_files_changed':[],
'missing_gameplay_contract':'A legitimate eligible item producer feeding the calculated session, without injecting the native slot5 bow or inventing an equipment owner.',
'why_this_method':'Reuse921 fresh initializer and770 empty-owner factory facts; execute its actual16C24->499AC subordinate on empty and occupied owners to distinguish item creation from descriptor consumption. Once that direct producer hypothesis is refuted, pivot to the authored GetWeapon/P382/P618 route, using the existing strict evaluator and exact resources rather than repeating native hover probes.',
'derived_from':['evidence/product-iteration-770.json','evidence/product-iteration-921.json','evidence/product-iteration-922.json','evidence/product-iteration-938.json',*artifacts],
'proven_static':[
 'Retained14018990 fresh branch allocates owner to actor+109C then calls14016C24. Already-proven hero_items money producer at actor+10 is reused, not rediscovered.',
 '14016C24 reads actor+109C through140499AC, then calls external provider slot+C with two6-word descriptors and actor destinations+8/+6B0; returned handle is stored at actor+5E0. It is not a direct item grant/create call.',
 '140499AC resolves existing owner and occupied current items, initializes descriptor entries toFFFFFFFF and copies item+A8 references selected by flag maskFFF000. Full body996 bytes in the retained query; direct native source does not create items. External provider side effects and full fresh-world initialization are not refuted by this experiment.'
],
'native_byte_execution':fresh,
'authored_pivot':{
 'resources':route['resources'],'independent_extractor_control':'P382 andP618 exact payloads byte-equal corpus/dialogs-base/l1_1 independent BurutPak extraction.',
 'conditional_input':route['conditional_input'],'conditional_output':route['conditional_output'],'templates':route['templates'],
 'scope':'Conditional packaged graph computation only, not observed native admission, whole dialogue execution or port grant application. No LastPhrase/LastAnswer checkpoint is injected into playable state.',
 'new_link':'P618 LastPhrase49 / reply2068 selects D_Say2117, RS_PersonAddItem(Hero,BOW_1_01_1,1), RS_PersonAddItem(Hero,ARW_1_0_2,50), D_Answer2075. Bow resolves713/kind3/cap1 and arrows cap50. This is a real authored grant source, not a saved-item bootstrap.',
 'entry_and_completion_blockers':route['unsupported_entry_and_completion'],
 'handoff_resource_facts':'P382 has GetWeapon state writes and05000001(Hero,L1.P618_Svet_1Zav,QST_1_0_1,1) calls at163/198; unsupported command name/semantics are not guessed. P618 initial page computes05000000(Hero,QST_1_0_1) into local item and04000000(Hero,INTELLIGENCE) into intel before branch selection. Its grant completion also requires GetWeapon write, quest effects,04000005(40) and calculated close.',
 'wrong_answer_control':route['wrong_answer_control']
},
'closed_route':'CLOSED: treating the direct fresh initializer subordinate14016C24 as an eligible-item producer. This does not prove the whole startup has no weapons, characterize external provider side effects, or refute later authored grants.',
'integration_decision':'No production change: currently reachable calculated money/bracelet remain ineligible. P618 has a concrete conditional grant but initial reads, native actor/dialogue admission and full terminal effects remain unimplemented. A manual reward button, seeded dialogue context, detached constructor API or captured bow would not restore gameplay.',
'diagnostic_corrections':['Exploratory wrong-shape tag21/dword3C command scan returned0; discarded, not recorded as a negative. Existing evaluator shows commands are tag48/f64; actual Kotar grant positive control fires.', 'Wrong-answer0 yields strict no-page rejection, not an empty successful page; diagnostic records the exception.'],
'query':{'path':'runs/iteration939-fresh-owner-consumer/run-manifest.json','address':'0x140499AC','exit':0,'output_bytes':query['output_bytes'],'verifier':True,'content_unchanged':True,'cleanup_verified':True},
'verification_commands':['python runs/iteration939-producer-contract/verify_fresh_consumer.py','python runs/iteration939-producer-contract/verify_authored_route.py'],
'cleanup':{'process_inventory_positive_control':'Current Python PID present','remaining_game_dxwnd':remaining,'live_game_input_debugger_started':False,'live_memory_patches':False,'query_copy_cleanup_verified':True,'protected_input_writes':False,'protected_roots_rehashed':False},
'next_step':'Iteration940: pursue the concrete P382/P618 authored weapon acquisition end-to-end, not another fresh-owner inventory census. Recover missing item-count/characteristic and command05000001 handoff semantics plus native actor admission; integrate only the reachable calculated route with full grant/completion effects. No fake manually admitted NPC or dialogue checkpoint.',
'artifact_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifacts}}
p=assert_writable_target(ROOT/'evidence/product-iteration-939.json');p.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
assert_writable_target(ROOT/'evidence/client-dialogue-cs-20261004.json');put('NATIVE_ITERATION939_FRESH_DESCRIPTOR_CONSUMER_AND_AUTHORED_BOW_SOURCE',evidence)
print(json.dumps({'recorded_iteration':939,'native_cases':len(fresh['cases']),'conditional_grants':len(route['conditional_output']['item_commands']),'query_verified':True,'remaining_game_dxwnd':remaining}))
