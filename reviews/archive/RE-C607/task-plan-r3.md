<!-- re-plan {"cycle_id":"RE-C607","revision":3,"status":"active","type":"offline PORT_ONLY RL_5 Training cast ledger aging","global_milestone":"G4","baseline_iteration":2766,"review_baseline":2768,"N":4,"latest_review":"reviews/review-RE-C607-r2.md","cycle_hard_max":10,"next_iteration":2769,"review_by_iteration":2773,"review_by_exclusive":true,"review_due_after_iteration":2772,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C607 r3/G4 — The live cast ledger ages each record by its own round delta

[Prior review](reviews/review-RE-C607-r2.md) · [r2 plan](reviews/archive/RE-C607/task-plan-r2.md) · [r2 reports](reviews/archive/RE-C607/iteration-reports-r2.md)

**r2 was accepted on its primary outcome and qualified on two edges (one start,
2768).** The live round-3 removal is observed at both sizes and asserted
unconditionally after a registered retreat that executed (AP 38->17) and settled, so a
no-op retreat fails. NOT established: a second live record with a distinct age (one
record existed at round 3 and the run did not survive another round), and the recorded
630 diagnosis of r1's no-op is unsupported - only the successful cell was instrumented,
and on the observed mapping (`source_y = cell_y*9 - 290`) a ring-10 cell lies well
above the 630 band; r1's per-row artifact was overwritten, so that cause remains
UNKNOWN.

## The observable gap

`SkirmishUI._tick_demo_effects` ages every applied cast record by its own round delta
and rebuilds the totals. With one live record only a repack and a removal have been
seen live; the case that distinguishes per-record aging from one global age - two
records with different ages, the older removed while the newer repacks, provenance
aligned element by element and totals equal to the direct call over the kept records -
is model-proven only.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, in one Training session:

- **A survives one round and repacks live.** After the round-3 return cast A is
  admitted (`ticked_round 3`, packed `0x200`). End turn; if the hero survives to
  round 4: A is present, repacked to `0x100` (elapsed 1), provenance aligned,
  `demo_cast_effect_totals` and `combined_effect_totals` equal the direct clocked
  `hero_card.effect_totals` call over `[A]`.
- **Two records with distinct ages.** Cast B at round 4: two records with distinct
  `ticked_round` (3, 4) and distinct packed times (`0x100`, `0x200`), provenance
  aligned element by element, totals equal to the direct call over both.
- **If one more round survives:** A is removed while B repacks, totals equal to the
  direct call over `[B]`, provenance aligned.
- **A death is asserted, not absorbed.** If the hero dies at any step, the held
  "hero down" result, exactly one restore and Training off are asserted and the
  boundary is recorded with the actual damage/LIFE. A round tick that happens
  without the expected aging fails the test.
- **The retreat route is honest.** Each attempt records the product's preview, the
  click result and the started/settled walk or the exact refusal. A no-op click is a
  finding to diagnose from its row data, never a boundary.
- Training off restores the pre-ON snapshot and a fresh ON starts empty.

## Work

1. **Correct the record.** Do not repeat the 630 diagnosis as fact; the r3 evidence
   records it as unsupported/unknown (r1's per-row data no longer exists).
2. **Make the extra round deterministic.** Retreat through an executed, settled route
   (rings to 14, per-row click result recorded), then End turn and wait for the NPC
   turn with a real timeout; assert the round only if it advanced.
3. **Two records through the real controls.** Cast A, tick, cast B; assert each
   record's packed time and `ticked_round`, element-wise provenance alignment and the
   totals against the direct combined call at every stage. Never seed records into
   product state.
4. **A lethal round keeps its boundary.** Assert the held result, one restore and
   Training off; record damage/LIFE. Never weaken the test to pass a no-op or a
   silent non-tick.
5. **Keep the lifecycle check**: off restores the pre-ON values, on starts empty.
6. **No competing source.** Do not edit pools, mutate save data, add a second record
   store or hand-write ledger rows.

## Verification and limits

Keep failures, skips, callback errors and actual observations. A demonstrated defect
gets a failing case first, a cause fix and a green focused check
(`per_entry_cast_chain` at both sizes, plus `test_effect_rows`, `test_skirmish_ui` or
the cast tests as affected by any product change).

PORT_ONLY, value-level sampling, no pixel capture; the demo record is not a save
record; the elapsed convention is the port's one minute per round, not native
wall-clock timing; the projection shares `resolve_entry_cast` with the product.
Clock-gated rows stay model-level (no castable entry carries a gate bit). One
admitted save fixture. The gated save clock is the same source at cast append and
round tick. Keep C8 parked without a sourced draw. No Journey, inventory, wear or
unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes, visible
windows, focus, dialogs, audio, desktop probes, input or capture, gate bypass, legacy
access or push. No night window is open; none is assumed. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2766**; review baseline **2768** (the factual STATE high-water
after the r2 review). Two starts consumed (2767, 2768); the hard maximum of 10
applies. N = **4**: a focused interval for the concrete survival risk - if four
starts with executed retreats cannot survive the extra round, the cycle closes
honestly at the recorded boundary (min(6, 10 - 2) = 6 was available). First possible
start **2769**; four starts are 2769-2772, so review after **2772** (exclusive 2773)
or earlier on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
