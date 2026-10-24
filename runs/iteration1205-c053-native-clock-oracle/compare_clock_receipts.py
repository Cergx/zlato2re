"""Compare retained live hold/resume receipts to native Server clock bytes."""
from datetime import date
import hashlib
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / 'runs' / 'iteration1204-c053-live-mainloop'
OUT = Path(__file__).resolve().parent
native = runpy.run_path(str(ROOT / 'runs/iteration926-integration/native_clock_oracle.py'),
                        run_name='iteration1205_native_clock_oracle')
NativeClock = native['NativeClock']

def elapsed_start_ticks(initial, target):
    initial_day = date(*initial[:3]).toordinal()
    target_day = date(*target[:3]).toordinal()
    initial_ms = (((initial[4] * 60 + initial[5]) * 60 + initial[6]) * 1000
                  + initial[7])
    target_ms = (((target[4] * 60 + target[5]) * 60 + target[6]) * 1000
                 + target[7])
    game_ms = (target_day - initial_day) * 86_400_000 + target_ms - initial_ms
    if game_ms < 0 or game_ms % 60:
        raise AssertionError('captured start cannot align to the native 60ms/tick scale')
    return game_ms // 60

results = []
for scale, folder in ((1, 'scale1-final'), (2, 'scale2-serial')):
    result_path = RUNS / folder / 'result.json'
    result = json.loads(result_path.read_text(encoding='utf-8'))
    actions = result['clock_command_receipts']
    if len(actions) != 4:
        raise AssertionError(f'scale{scale}: expected four action receipts')
    start_target = actions[0]['snapshot']
    seed = NativeClock(variant=0)
    native_initial = seed.snapshot()
    ticks_to_first_hold = elapsed_start_ticks(native_initial, start_target)
    aligned = NativeClock(variant=0)
    native_at_hold1 = aligned.advance(ticks_to_first_hold)
    if native_at_hold1 != start_target:
        raise AssertionError(f'scale{scale}: native oracle could not match live first-hold state')
    held1_polls = [p for p in result['clock_poll_receipts']
                   if actions[0]['tick_after_ns'] <= p['tick_ns'] <= actions[1]['tick_before_ns']]
    held2_polls = [p for p in result['clock_poll_receipts']
                   if actions[2]['tick_after_ns'] <= p['tick_ns'] <= actions[3]['tick_before_ns']]
    if not held1_polls or not held2_polls:
        raise AssertionError(f'scale{scale}: held live poll window missing')
    if any(p['snapshot'] != start_target for p in held1_polls):
        raise AssertionError(f'scale{scale}: first held live snapshots changed')
    if any(p['snapshot'] != actions[2]['snapshot'] for p in held2_polls):
        raise AssertionError(f'scale{scale}: second held live snapshots changed')
    if actions[1]['snapshot'] != start_target or actions[1]['active'] is not True:
        raise AssertionError(f'scale{scale}: first resume boundary changed')
    running_ticks = (actions[2]['last_tick'] - actions[1]['last_tick']) & 0xffffffff
    if running_ticks == 0:
        raise AssertionError(f'scale{scale}: no measured running ticks between cycles')
    native_at_hold2 = aligned.advance(running_ticks)
    if native_at_hold2 != actions[2]['snapshot']:
        raise AssertionError(f'scale{scale}: native clock differs at second hold')
    if actions[3]['snapshot'] != native_at_hold2 or actions[3]['active'] is not True:
        raise AssertionError(f'scale{scale}: second resume did not preserve native boundary')
    results.append({
        'scale': scale,
        'source_result_sha256': hashlib.sha256(result_path.read_bytes()).hexdigest(),
        'native_server_sha256': native['IMAGE'].sha256 if hasattr(native['IMAGE'], 'sha256') else hashlib.sha256(native['SERVER'].read_bytes()).hexdigest(),
        'native_initial_snapshot': native_initial,
        'calibration_ticks_from_initial_to_first_hold': ticks_to_first_hold,
        'first_hold_live_snapshot': start_target,
        'first_held_polls': len(held1_polls),
        'first_held_snapshots_stable': True,
        'first_resume_boundary_preserved': True,
        'measured_running_ticks_between_resume1_and_hold2': running_ticks,
        'native_expected_second_hold': native_at_hold2,
        'live_second_hold_snapshot': actions[2]['snapshot'],
        'second_held_polls': len(held2_polls),
        'second_held_snapshots_stable': True,
        'second_resume_boundary_preserved': True,
        'native_oracle_matches_both_hold_boundaries': True,
    })

out = {
    'schema': 'zlato2re.iteration1205.native-clock-receipt-comparison.v1',
    'method': 'NativeClock executes original Server.dll clock instructions with controlled timeGetTime; initial live hold snapshot calibrates the starting point, then measured active tick delta predicts the second hold. Held intervals are intentionally excluded.',
    'limit': 'This is native instruction/calculated-clock arithmetic comparison, not native game execution or scheduling/cadence parity.',
    'scales': results,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'comparison.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
print(json.dumps(out, indent=2))
