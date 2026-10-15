from pathlib import Path
import sys, json, hashlib, os
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path, assert_writable_target
from automation.goldenctl import process_rows
from tools.evidence_write import put
assert ROOT == resolve_host_path('project_root')
def load(rel): return json.loads((ROOT/rel).read_text(encoding='utf-8'))
report=load('runs/iteration938-item-contract/current-owner-admission.json')
native=load('runs/iteration938-item-contract/native-application.json')
assert report['status']==native['status']=='PASS'
assert len(report['cases'])==4 and len(native['cases'])==8
for case in report['cases']:
    entries=case['mode_application_entries']
    assert entries['0x14044f80']==1 and entries['0x140455c0']==0
    assert case['after']['player_queue_words']==[5,0xffffffff]
rows=process_rows()
assert any(row['pid']==os.getpid() for row in rows)
remaining=[row for row in rows if row['name'].casefold() in ('goldenland.exe','dxwnd.exe')]
assert not remaining, remaining
query_names=['server-api','item-apply','mode6','mode78','owner-remove','owner-insert','equip-central']
queries=[]
artifacts=['runs/iteration938-item-contract/'+name for name in ['verify_native_application.py','native-application.json','mapped-routing.json','verify_current_owner_admission.py','current-owner-admission.json']]
for name in query_names:
    rel='runs/iteration938-'+name
    m=load(rel+'/run-manifest.json')
    assert m['headless_return_code']==0 and m['query_verifier_success']
    assert m['disposable_project_content_unchanged'] and m['cleanup_verified']
    assert not m['processes_matching_unique_copy_after_cleanup'] and not m['disposable_project_locks_after_query']
    queries.append({'path':rel+'/run-manifest.json','address':m['query_address'],'output_bytes':m['output_bytes'],'exit':0,'verifier':True,'per_file_content_unchanged':True,'cleanup_verified':True})
    artifacts += [rel+'/run-manifest.json',rel+'/query-console.log']
hashes={rel:hashlib.sha256((ROOT/rel).read_bytes()).hexdigest() for rel in artifacts}
evidence={
 'iteration':938,
 'status':'RESEARCH_ONLY_RECEIVER_APPLICATION_RECOVERED; CURRENT_CALCULATED_ITEMS_REJECT_MODES7_AND8',
 'missing_gameplay_contract':'Exact primary command receiving route and owner/wear application, plus whether current calculated-session items can support an honest equipment cutover.',
 'why_this_method':'Continue retained937 producer bytes through the host opcode8 receiver and actual Server registry/owner mutators. Compare resource-calculated session items at the same receiver instead of retrying failed hover coordinates.',
 'new_executable_gameplay_behavior':False,'production_files_changed':[],
 'derived_from':['evidence/product-iteration-937.json','evidence/product-iteration-922.json','evidence/product-iteration-923.json',*artifacts],
 'proven_static':[
  'Host primary consumer40EE11 uses Client API+D0. Host opcode8 jump target41656A calls Server API vtable+E8; GetServerAPI1405CBF0 binds vptr14092EA0 whose+E8 entry is1402D7E8. Receiver decodes17-byte records and calls1404A04C after source/destination/current-owner admission.',
  'Dispatcher mode6 reaches14044B20; modes7/8 reach14044F80. The latter kind switch rejects18 and25 before140455C0. This is a receiving-path rejection, distinct from936 Client UI gates.',
  'Receiver1402DA66/1402DA71 writes queue words5/FFFFFFFF after processing records, independently of the item application return value. These writes must not be labeled equipment success.'
 ],
 'native_byte_execution':{
  'status':'PASS','scope':'Real mapped host/Server bytes in Unicorn with synthetic connection/player/registry/owner memory, not a live native-game gesture. Items for admission checks calculated from actual packaged resource loaders; never injected into the port.',
  'module_sha256':native['module_sha256'],'declared_boundaries':native['boundaries'],'not_stubbed':native['not_stubbed'],
  'mode6_cases':[case['case'] for case in native['cases']],
  'new_current_owner_cases':[{'kind':c['item']['kind'],'reference':c['item']['item_reference'],'mode':c['mode'],'reaches_mode78':True,'reaches_wear_mutator':False,'owners_items_unchanged':True,'receiver_queue_after':c['after']['player_queue_words']} for c in report['cases']],
  'mode6_effects':['Nonstackable weapon moves source68 to requested destination67; matching primary ammo moves first; flags clear withFF000FFF; item+AC and owner slots/dirty fields change through native mutators.', 'Ammo uses actor+10 owner67 even if requested weapon destination77; secondary weapon flags select secondary ammo mask; absent weapon slot bits leave ammo in source.', 'Flag40 denies below characteristic17 value10 and admits at10; a later protected ammo rejection leaves an earlier unprotected ammo move applied, not an atomic transaction.', 'Wrong source owner rejects before mode6 application.'],
  'ablation':{'method':'Replace emulated1404D04C entry withRET4 to suppress insertion only. Positive mutation assertion turns RED; restore/read back original bytes; pristine execution GREEN. No live instrumentation.','result':report['insertion_ablation']['red'] and report['insertion_ablation']['bytes_restored_readback'] and report['insertion_ablation']['green_after_restore']},
  'diagnostic_corrections':['Initial central-mutator expectation was wrong: modes7/8 reject kinds18/25 in14044F80 before140455C0.', 'Whole-snapshot no-change assertion was too broad: owners/items are unchanged but receiver queue becomes5/FFFFFFFF. No gameplay-success semantics inferred from that queue or host final EAX.']
 },
 'closed_route':'Directly equipping the currently calculated money812 or granted bracelet1019 through received modes7/8 is CLOSED for these kind/template inputs. This is not a global item-use or future eligible-equipment refutation.',
 'integration_decision':'No fake equipment action or detached transfer API. The calculated session has no eligible equipped weapon/source owner; the real saved bow713 is not an admissible substitute for a native-backed fresh or scripted producer. Mode6 memory application is recovered but not naturally reachable with an eligible calculated item in the playable slice.',
 'queries':queries,
 'verification_commands':['python runs/iteration938-item-contract/verify_current_owner_admission.py'],
 'cleanup':{'process_inventory_positive_control':'Current Python PID present','game_dxwnd_processes_after':remaining,'query_copies_cleanup_verified':True,'live_input_or_debugger_started':False,'emulated_patch_restored':True,'protected_input_writes':False,'protected_roots_rehashed':False},
 'remaining_limits':['Native row/gesture binding','Eligible calculated item/owner producer','Full mode7/8 wear and actor-stat effects','General stack split/merge','Gameplay network timing and permission branches','Persistence'],
 'next_step':'Iteration939: recover and integrate a resource-backed fresh-Hero eligible item/owner producer from14018990 and its authored inventory path; reuse existing mode6 application proof and do not inject the saved bow or deepen packet serialization.',
 'artifact_sha256':hashes
}
p=assert_writable_target(ROOT/'evidence/product-iteration-938.json')
p.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
assert_writable_target(ROOT/'evidence/client-dialogue-cs-20261004.json')
put('NATIVE_ITERATION938_PRIMARY_RECEIVER_OWNER_MUTATION_AND_CURRENT_ITEM_REJECTION',evidence)
print(json.dumps({'recorded_iteration':938,'native_cases':8,'calculated_admission_cases':4,'queries_verified':len(queries),'game_dxwnd_remaining':remaining}))
