<!-- re-plan {"cycle_id":"RE-C607","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training cast ledger aging","global_milestone":"G4","baseline_iteration":2766,"review_baseline":2766,"N":6,"latest_review":"reviews/review-RE-C606.md","cycle_hard_max":10,"next_iteration":2767,"review_by_iteration":2773,"review_by_exclusive":true,"review_due_after_iteration":2772,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C607 r1/G4 — The live cast ledger ages and expires on the Training round clock

[Prior review](reviews/review-RE-C606.md) · [r1 plan](reviews/archive/RE-C606/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C606/iteration-reports.md) · [closure](reviews/archive/RE-C606/closure.json)

**RE-C606 closed completed at one start (2766).** The combined worn+status total
now applies the same save clock as the hero card, with day-only, night-only,
hour-window and ungated rows pinned at the model level. Its review kept one
qualification (the hour-window pin drives `effect_totals` directly) and named the
live aging as the next coherent outcome.

## The observable gap

`SkirmishUI._tick_demo_effects` ages every applied cast record by its own round
delta (`elapsed = sk['round'] - source['ticked_round']`,
`tick_timed_durations([record], elapsed)`) and rebuilds the totals from the kept
records. The model already proves, with the real record, that elapsed 1 repacks
`0x200 -> 0x100` and elapsed 2 removes it. In the consumer the round-3 removal has
never been asserted: the existing hidden test records `live_expiry` only
conditionally (`if the retreat survived and Training is still on`) and checks only
`records == []` and `totals == {}`. The combined total at removal, the provenance
alignment and any second record's distinct delta are unobserved. This is the
boundary named by every review since C602.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, in one Training session:

- **Round 2** (after the first NPC response): the live record is present with
  the repacked flags (`0x100`), `demo_cast_effect_totals == {19: 16}`, and
  `combined_effect_totals` equals the direct clocked `effect_totals` call over
  the worn rows and that record.
- **Round 3, hero alive, Training still on** (after a survived second response):
  the round tick removes the record - `demo_cast_effects == []`, the provenance
  list is empty and aligned, `demo_cast_effect_totals == {}` and
  `combined_effect_totals` equals the direct clocked call over the worn rows and
  no records (the worn-only value).
- **Second record, when the run admits it**: a second castable entry cast at a
  later round gives two records with different `ticked_round` values; one tick
  later the earlier record is removed while the later is repacked, the totals
  equal the direct call over the kept records, and provenance stays aligned
  element by element.
- Training off restores the pre-ON snapshot and a fresh ON starts empty.

## Work

1. **Observe first.** Drive the existing cast + busy-turn route and record the
   actual ledger, provenance and both totals at rounds 2 and 3. If the record is
   not removed although the hero survived to round 3, that observation is the
   failing case: fix the cause (round delta, removal or totals refresh) and
   re-check.
2. **Make the route deterministic.** The retreat cells are tried in order and
   the attempt list is recorded; a refused cell is an attempt, not success.
   Assert `round == 3`, Training on, `records == []`, `sources == []`,
   `totals == {}` and `combined == direct worn-only clocked call`.
3. **Second record through the real controls** (only if the selector admits an
   affordable second entry after the first response): assert both records exist
   with distinct `ticked_round`, then the per-record aging and alignment after
   the next tick. Never seed records into product state.
4. **Keep the lifecycle check**: off restores the pre-ON values, on starts empty.
5. **No competing source.** Do not edit pools, mutate save data, add a second
   record store or hand-write ledger rows.

## Verification and limits

Keep failures, skips, callback errors and actual observations. A demonstrated
defect gets a failing case first, a cause fix and a green focused check
(`per_entry_cast_chain` at both sizes, plus `test_effect_rows`, `test_skirmish_ui`
or the cast tests as affected by any product change).

PORT_ONLY, value-level sampling, no pixel capture; the demo record is not a save
record; the elapsed convention is the port's one minute per round, not native
wall-clock timing; the projection shares `resolve_entry_cast` with the product.
Clock-gated rows stay model-level (no castable entry carries a gate bit). One
admitted save fixture. The gated save clock is the same source at cast append and
round tick. Keep C8 parked without a sourced draw. No Journey, inventory, wear or
unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. No night window is open; none is assumed.
Protect immutable inputs and unrelated changes. No game data, PNGs, dumps or
saves in commits.

## Accounting

Cycle baseline **2766**; review baseline **2766** (the RE-C606 high water).
Zero starts consumed; the hard maximum of 10 applies. N = **6**
(min(6, 10)). First possible start **2767**; six starts are 2767-2772, so review
after **2772** (exclusive 2773) or earlier on acceptance, material invalidation,
a necessary protected change or repeated equivalent failures without a useful
alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
