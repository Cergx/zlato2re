"""Summarize actual persisted observations, never count absent records as success."""
from pathlib import Path
import sys,json,hashlib,collections
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
assert ROOT==resolve_host_path('project_root').resolve()
name=sys.argv[1] if len(sys.argv)>1 else 'iteration942-live-boundary-canonical'
assert name in ('iteration942-live-boundary-canonical','iteration942-settled-boundary-fixed')
RUN=assert_writable_target(ROOT/'runs'/name)
rows=[json.loads(s) for s in (RUN/'hits.jsonl').read_text(encoding='utf-8').splitlines()]
probe=json.loads((RUN/'probe.json').read_text(encoding='utf-8'));obs=json.loads((RUN/'observation.json').read_text(encoding='utf-8'));manifest=json.loads((RUN/'manifest.json').read_text(encoding='utf-8'))
assert rows and probe.get('detach') and not probe.get('error')
assert len(probe['arm'])==len(probe['sites'])==len(probe['restore']) and all(r['matches'] for r in probe['restore'])
assert manifest['status']=='CLEANED' and manifest['hkcu_restored'] and manifest['disposable_reset_after']['baseline_hashes_match'] and not manifest['remaining_experiment_processes']
assert obs['status']=='IDENTITY_GATED_TARGET_CLICK_CAPTURED' and not obs['remaining_processes']
target=obs['target'];assert target['server']['actor_key']==target['client']['entity_id']==5 and target['server']['exact_name_cp1251']=='L1.P618_Svet_1Zav'
counts=collections.Counter((r['phase'],r['site']) for r in rows)
actual=collections.Counter()
for r in rows:
 actual[r['phase']+':'+r['site']]+=1
assert dict(actual)==probe['counts']
selected=[r for r in rows if r['site'] in ('0x4167fb','0x140294a0','0x14034228','0x14017aa4','0x14035368') or (r['site']=='0x120c7358' and int.from_bytes(bytes.fromhex(r['stack_raw'])[4:8],'little')!=0)]
out={'status':'VERIFIED_PERSISTED_TRACE_AND_CLEANUP','rows':len(rows),'phase_site_counts':dict(sorted(actual.items())),'transitions':selected,'phase_states':{}}
for phase in sorted({r['phase'] for r in rows}):
 rr=[r for r in rows if r['phase']==phase]
 states={json.dumps({k:r[k] for k in ('owner_fields','input_fields','preproducer_gates_raw','selected_sources')},sort_keys=True) for r in rr}
 out['phase_states'][phase]={'distinct_raw_states':len(states),'sample':rr[0]}
path=assert_writable_target(RUN/'trace-summary.json');path.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({'status':out['status'],'rows':len(rows),'counts':out['phase_site_counts'],'native_transitions':len(selected)},indent=2))
