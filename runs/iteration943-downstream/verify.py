from pathlib import Path
import sys,json,struct,collections,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
from automation.goldenctl import process_rows
assert ROOT==resolve_host_path('project_root').resolve()
def words(r):return list(struct.unpack('<7I',bytes.fromhex(r['stack_raw'])))
def queue(r,label='source'):
 raw=r['actors'][label].get('queue_raw')
 if raw is None:return None
 w=struct.unpack('<135I',bytes.fromhex(raw));rd,wr=w[128:130]
 return {'read':rd,'write':wr,'current':list(w[130:134]),'owner':hex(w[134]),'pending':[list(w[(i&31)*4:(i&31)*4+4]) for i in range(rd,min(wr,rd+32))]}
all_rows={};out=[]
for name in ['iteration943-downstream','iteration943-consumer','iteration943-queueclear','iteration943-queueclear-fixed']:
 run=ROOT/'runs'/name;obs=json.loads((run/'observation.json').read_text());manifest=json.loads((run/'manifest.json').read_text());probe=json.loads((run/'probe.json').read_text());rows=[json.loads(s) for s in (run/'hits.jsonl').read_text().splitlines()];all_rows[name]=rows
 assert obs['status']=='IDENTITY_GATED_TARGET_CLICK_CAPTURED' and not obs.get('probe_cleanup_error') and not obs.get('cleanup_error') and not obs['remaining_processes']
 assert manifest['status']=='CLEANED' and manifest['hkcu_restored'] and not manifest['cleanup_errors'] and not manifest['remaining_experiment_processes'] and manifest['disposable_reset_after']['baseline_hashes_match']
 assert probe['detach'] and not probe.get('error') and not probe['pending_at_close'] and len(probe['arm'])==len(probe['restore'])==len(probe['sites']) and all(r['matches'] and r['original']==r['readback'] for r in probe['restore'])
 counted=collections.Counter(r['phase']+':'+r['site'] for r in rows);assert dict(counted)==probe['counts']
 entries=[r for r in rows if r['site']=='0x14017aa4'];assert len(entries)==1
 entry=entries[0];source=entry['actors']['source'];target=entry['actors']['target'];hero=obs['snapshots'][0]['server_type2_actor_records_by_key']['22'][0]
 assert hero['exact_name_cp1251']=='Hero' and source['pointer']==hero['pointer'] and target['pointer']==obs['target']['server']['pointer']
 assert source['fields']['0x4']==22 and target['fields']['0x4']==5 and obs['target']['server']['exact_name_cp1251']=='L1.P618_Svet_1Zav'
 assert words(entry)[1]==int(target['pointer'],16)
 hold=obs['settled_button_delivery'];assert hold['cursor_reposition_events']==0 and hold['down_events']==hold['up_events']==1 and all(s['hit_pointer']==obs['target']['client']['pointer'] for s in hold['samples'])
 after=next(r for r in rows if r['site']=='0x14017f72');assert after['actors']['source']['fields']['0x2670']==5 and after['actors']['target']['fields']['0x2674']==1
 summary={'run':name,'status':'PASS','trace_rows':len(rows),'site_counts':dict(collections.Counter(r['site'] for r in rows)),'source':source['pointer'],'target':target['pointer'],'click':hold,'armed_restored':len(probe['sites']),'cleanup':'CLEANED','events':[]}
 for r in rows:
  if r['site']!='0x1401f4a3' or not summary['events']:
   summary['events'].append({'site':r['site'],'phase':r['phase'],'registers':r['registers'],'stack':words(r),'source_state':r.get('actors',{}).get('source',{}).get('state_fields'),'source_queue':queue(r) if 'source' in r.get('actors',{}) else None})
 gates=[r for r in rows if r['site']=='0x1401f4a3'];summary['gate_result_counts']=dict(collections.Counter(str(r['registers']['eax']) for r in gates))
 for k,r in [('first_gate',gates[0] if gates else None),('last_gate',gates[-1] if gates else None)]:
  if r:summary[k]={'source_queue':queue(r),'source_state':r['actors']['source']['state_fields'],'source_fields':r['actors']['source']['fields'],'world_mode':r['world_mode']}
 assert_writable_target(run/'trace-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');out.append({k:summary[k] for k in ['run','status','trace_rows','site_counts','gate_result_counts','armed_restored']})
a=all_rows['iteration943-downstream'];assert next(r for r in a if r['site']=='0x14017ad1')['registers']['eax']==0
pushes=[r for r in a if r['site']=='0x1401f854' and r['registers']['ecx']==int(next(r for r in a if r['site']=='0x14017aa4')['actors']['source']['pointer'],16)+0x2788 and words(r)[1:5]==[0,17,0,0]];assert len(pushes)==1
b=all_rows['iteration943-consumer'];dispatch=next(r for r in b if r['site']=='0x1401f517');assert dispatch['registers']['edx']==4 and queue(dispatch)['write']>queue(dispatch)['read']
assert not any(r['site'] in ['0x1401f6bc','0x1404410c','0x140441d8'] for r in b)
c=all_rows['iteration943-queueclear-fixed']
source_pointer=int(next(r for r in c if r['site']=='0x14017aa4')['actors']['source']['pointer'],16)
resets=[r for r in c if r['site'] in ['0x1401f8ec','0x1401f902'] and r['registers']['ecx']==source_pointer+0x2788 and words(r)[0]==0x14018583]
assert len(resets)==2 and [r['site'] for r in resets]==['0x1401f8ec','0x1401f902']
assert queue(resets[0])['read']==3 and queue(resets[0])['write']==5 and queue(resets[1])['read']==queue(resets[1])['write']==3
assert queue(resets[0])['pending']==[[0,0,0,0],[0,17,0,0]] and queue(resets[1])['pending']==[]
assert resets[0]['registers']['eax']==1
assert not any(r['site'] in ['0x1401f6bc','0x1404410c'] for r in c)
proof={'reset_call':hex(0x1401857e),'return_address':hex(0x14018583),'flag_loaded_from_source_plus5dc':resets[0]['registers']['eax'],'before':queue(resets[0]),'after':queue(resets[1]),'observed_readiness_gate_calls':len([r for r in c if r['site']=='0x1401f4a3']),'source_action_dispatches':[words(r)[1:4] for r in c if r['site']=='0x14021bc8' and r['registers']['ecx']==source_pointer]}
assert_writable_target(ROOT/'runs/iteration943-queueclear-fixed/causal-proof.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
remaining=[r for r in process_rows() if r['name'].casefold() in ('goldenland.exe','dxwnd.exe')];assert not remaining
print(json.dumps({'status':'PASS','runs':out,'remaining_processes':remaining},indent=2))
