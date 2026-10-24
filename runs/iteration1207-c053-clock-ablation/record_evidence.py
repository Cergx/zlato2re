from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
RUN = ROOT / 'runs' / 'iteration1207-c053-clock-ablation'
MANIFEST_PATH = RUN / 'manifest.json'
MANIFEST = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(condition, message):
    if not condition:
        raise AssertionError(message)

check(MANIFEST['iteration'] == 1207, 'run manifest iteration mismatch')
check(MANIFEST['cycle'] == 'RE-C053 r3/G1', 'run manifest cycle mismatch')
check(MANIFEST['status'] == 'pass', 'real-Tk matrix did not pass')
check(MANIFEST['metadata_correction'].startswith('After execution,'),
      'post-run manifest correction is not documented')
check(MANIFEST['causal_ablation'] and MANIFEST['same_session_restore_and_retry']
      and MANIFEST['clock_only_state_invariants'], 'ablation acceptance flags absent')
check(sha256(RUN / 'viewer_verify.py') == MANIFEST['harness_sha256'],
      'executed harness hash mismatch')
check(sha256(RUN / 'build_harness.py') == MANIFEST['builder_sha256'],
      'execution-time builder hash mismatch')
check(sha256(ROOT / 'runs' / 'iteration1206-c053-held-diary' / 'viewer_verify.py')
      == MANIFEST['base_harness_sha256'], 'retained base harness hash mismatch')
for name, expected in MANIFEST['source_hashes'].items():
    check(sha256(ROOT / name) == expected, 'source identity changed: ' + name)

route_receipts = {}
for route_name, route in MANIFEST['runs'].items():
    scale = route['requested_scale']
    check(route_name == 'clock-ablation-scale%d' % scale, 'unexpected route')
    check(route['clean_exit'] and route['mainloop_returned']
          and route['root_destroyed_after_return']
          and route['cursor_restored'] and route['foreground_restored'],
          'route cleanup failed: ' + route_name)
    check(not route['errors'], 'Tk callback errors: ' + route_name)
    ablation = route['ablation_result']
    check(ablation['calendar_advanced'] and ablation['active_during_ablation']
          and ablation['exact_hold_at_restored'], 'ablation/restore failed: ' + route_name)
    check(len(route['ablation_calls']) == 1 and route['ablation_calls'][0]['was_active'],
          'actual visible control did not invoke one active-clock ablation: ' + route_name)
    check(tuple(ablation['before_snapshot']) != tuple(ablation['after_snapshot']),
          'calendar did not move during ablation: ' + route_name)
    check(ablation['before_after_id'] != ablation['after_id'],
          'timer did not continue polling during ablation: ' + route_name)
    check(len(route['restored_hold_poll_receipts']) >= 3,
          'restored-hold polling receipts missing: ' + route_name)
    restored = route['restored_hold_poll_receipts']
    check(len({item['after_id'] for item in restored}) >= 2
          and all(item['snapshot'] == restored[0]['snapshot'] for item in restored),
          'restored hold did not freeze clock while polling: ' + route_name)
    check(route['held_clock_snapshot'][:3] == [1124, 5, 11],
          'held Kotar diary date changed: ' + route_name)
    held = route['held_poll_receipts']
    check(len(held) >= 6 and len({item['after_id'] for item in held}) >= 2
          and all(item['snapshot'] == route['held_clock_snapshot'] for item in held),
          'ordinary held dialogue did not preserve the live calendar: ' + route_name)
    for key in ('restored_hold_state_invariants', 'resume_state_invariants',
                'held_before_dialogue_state_invariants'):
        check('camera_state' in ablation[key]['unchanged_fields'],
              'viewport invariant absent: ' + route_name + ':' + key)
    for event in route['events']:
        image_path = ROOT / event['screenshot']
        check(image_path.is_file() and sha256(image_path) == event['sha256'],
              'event screenshot/hash mismatch: ' + route_name + ':' + event['name'])
    for event in route['journal_events']:
        image_path = ROOT / event['screenshot']
        check(image_path.is_file() and sha256(image_path) == event['sha256'],
              'Journal screenshot/hash mismatch: ' + route_name + ':' + event['name'])
    per_scale_path = RUN / (route_name + '-manifest.json')
    per_scale = json.loads(per_scale_path.read_text(encoding='utf-8'))
    check(per_scale['iteration'] == 1207 and per_scale['cycle'] == 'RE-C053 r3/G1',
          'per-scale manifest identity mismatch: ' + route_name)
    route_receipts[route_name] = {
        'requested_scale': scale,
        'clean_exit': route['clean_exit'],
        'mainloop_returned': route['mainloop_returned'],
        'root_destroyed_after_return': route['root_destroyed_after_return'],
        'cursor_restored': route['cursor_restored'],
        'foreground_restored': route['foreground_restored'],
        'errors': route['errors'],
        'ablation_before_snapshot': ablation['before_snapshot'],
        'ablation_after_snapshot': ablation['after_snapshot'],
        'ablation_before_timer_id': ablation['before_after_id'],
        'ablation_after_timer_id': ablation['after_id'],
        'ablation_calls': route['ablation_calls'],
        'exact_connection_restored': ablation['exact_hold_at_restored'],
        'restored_hold_poll_receipts': restored,
        'hold_resume_invariants': {
            key: ablation[key] for key in (
                'restored_hold_state_invariants', 'resume_state_invariants',
                'held_before_dialogue_state_invariants')},
        'held_diary_snapshot': route['held_clock_snapshot'],
        'held_dialogue_poll_count': len(held),
        'per_scale_manifest_sha256': sha256(per_scale_path),
    }
check(set(route_receipts) == {'clock-ablation-scale1', 'clock-ablation-scale2'},
      'both fitted-scale routes are required')

report_path = RUN / 'iteration-report.md'
report_body = report_path.read_text(encoding='utf-8').strip()
report_sha = hashlib.sha256(report_body.encode('utf-8')).hexdigest()
reports_text = (ROOT / 'AUTONOMOUS_RE_REPORTS.md').read_text(encoding='utf-8')
check('"body_sha256": "%s"' % report_sha in reports_text,
      'report receipt hash does not match corrected body')
check('This was the first start since review baseline1206' in reports_text,
      'review interval accounting correction absent from report')
state_text = (ROOT / 'AUTONOMOUS_RE_STATE.md').read_text(encoding='utf-8')
check('Iteration: 1207' in state_text and 'Current NEXT: RE-C053 r3/G1' in state_text,
      'factual STATE not synchronized to Iteration1207')
status = json.loads(subprocess.check_output(
    [sys.executable, str(ROOT / 'tools' / 're_workflow.py'), 'status'],
    cwd=ROOT, text=True))
check(status['cycle_id'] == 'RE-C053' and status['revision'] == 3,
      'workflow status cycle/revision mismatch')
check(status['iteration_ids'][-1] == 1207 and status['counted_iterations'] == 8
      and status['starts_since_review'] == 1 and status['remaining_in_cycle'] == 2,
      'workflow accounting mismatch')
check(status['unfinished'] == [] and status['reporting'] is None
      and status['unreported_highwater'] == [] and status['next_iteration'] == 1208,
      'workflow has unfinished/reporting blockers or wrong NEXT')

source_names = ('replay/input_play.py', 'replay/quest_registration.py',
                'replay/game_clock.py', 'replay/cs_dialogue.py',
                'replay/dialogue_entry.py', 'replay/ui_panel.py')
evidence = {
    'schema': 'zlato2re.product-iteration.v1',
    'iteration': 1207,
    'cycle_id': 'RE-C053',
    'revision': 'r3/G1',
    'outcome': 'partial',
    'started_utc': '2026-10-24T21:31:17.167839+00:00',
    'harness_started_utc': MANIFEST['started_utc'],
    'harness_ended_utc': MANIFEST['ended_utc'],
    'title': 'Prove causal clock hold control and exact same-session restoration',
    'claim': 'At fitted real-Tk scales1/2, suppressing only GameClock.hold_at makes the actual visible Hold input leave the live clock active while timer polling continues and the calendar advances. Restoring the exact method allows same-session visible hold/resume; ordinary held Kotar progression retains the earned diary date.',
    'uncertainty_reduced': [
        'A real pointer click on the actual Hold control invoked the ablated hold_at method exactly once per scale; both clocks remained active, advanced their eight words, and the existing timer ID changed.',
        'The exact original hold_at method was restored and identity-checked before a same-session visible retry; the clock then remained held across timer polling and resumed through the visible control.',
        'Script, owner/inventory/RNG, quest/diary, delivery, presentation and viewport fields were unchanged across hold/resume alone at both scales.',
        'After re-holding, ordinary supported Kotar progression produced diary root482/child483 dated1124/5/11, matching the held live clock; Journal open/reopen and retained-repeat continuation passed.'
    ],
    'implementation': 'No production source or permanent tests changed. Retained builder, real-Tk harness, manifests, receipts, screenshots and logs are in runs/iteration1207-c053-clock-ablation/.',
    'source_identity': {name: MANIFEST['source_hashes'][name] for name in source_names},
    'harness_sha256': MANIFEST['harness_sha256'],
    'builder_sha256': MANIFEST['builder_sha256'],
    'base_harness_sha256': MANIFEST['base_harness_sha256'],
    'run_manifest_sha256': sha256(MANIFEST_PATH),
    'report_body_sha256': report_sha,
    'metadata_correction': MANIFEST['metadata_correction'],
    'runtime_observation': route_receipts,
    'limits': [
        'Calculated PORT_ONLY UI behavior; not native-game pause, clock cadence or whole-game pause parity.',
        'Ordinary resource-scene invalidation, stale-control refusal, supported recovery, and the pinned composed acceptance matrix remain unverified.',
        'C053 acceptance and whole-project completion remain unmet.'
    ],
    'acceptance': {
        'causal_control_ablation_both_scales': True,
        'same_session_exact_connection_restore_and_retry': True,
        'held_clock_polling': True,
        'hold_resume_nonclock_invariants': True,
        'ordinary_held_diary_consumer': True,
        'journal_and_repeat_continuation': True,
        'clean_teardown_both_scales': True,
        'scene_invalidation_and_recovery': False,
        'composed_acceptance_matrix': False,
        'cycle_acceptance_met': False,
    },
    'workflow_status_after_state_sync': status,
}

from tools.evidence_write import get, put
LEDGER = 'evidence/client-dialogue-cs-20261004.json'
key = 'PRODUCT_ITERATION_1207_C053_CLOCK_ABLATION'
try:
    get(key, LEDGER)
except KeyError:
    pass
else:
    raise AssertionError('refusing to overwrite existing Iteration1207 evidence')
put(key, evidence, LEDGER)

highwater_path = ROOT / 'evidence' / 'host-reassembly-buffer-20261003.json'
current_recorded = get('state_integrity.recorded_at_iteration', str(highwater_path))
check(current_recorded == 1206, 'unexpected state-integrity highwater: %r' % current_recorded)
note = ('Iteration1207 (RE-C053 r3/G1) PARTIAL: at fitted real-Tk scales1/2, a one-call ablation of only GameClock.hold_at left the actual visible Hold action ineffective while the live calendar advanced and the timer IDs changed. The exact method was restored and identity-checked; same-session visible hold/resume passed with three stable held polls per scale and unchanged script/owner-inventory-RNG/quest-diary/delivery/presentation/viewport state. Re-held ordinary Kotar progression retained diary root482/child483 date1124/5/11, Journal open/reopen, repeat continuation and clean mainloop/root/cursor/foreground cleanup. This is calculated PORT_ONLY, not native pause/cadence parity. Scene invalidation/recovery and composed acceptance remain open; no production or lesson changes. See runs/iteration1207-c053-clock-ablation/; report-body correction is recorded in AUTONOMOUS_RE_REPORTS.md.')
put('state_integrity.iteration_1207_note', note, str(highwater_path))
put('state_integrity.recorded_at_iteration', 1207, str(highwater_path))

print(json.dumps({
    'evidence_key': key,
    'run_manifest_sha256': evidence['run_manifest_sha256'],
    'report_body_sha256': report_sha,
    'workflow_status': status,
    'state_integrity_recorded_at_iteration': 1207,
    'scales': {name: {
        'ablation_calendar_advanced': True,
        'timer_polled': True,
        'exact_restore': True,
        'clean_exit': route['clean_exit'],
        'held_poll_count': route['held_dialogue_poll_count']}
        for name, route in route_receipts.items()},
}, ensure_ascii=False, indent=2))
