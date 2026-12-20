<!-- re-plan {"cycle_id":"RE-C607","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training cast ledger aging","global_milestone":"G4","baseline_iteration":2766,"review_baseline":2767,"N":6,"latest_review":"reviews/review-RE-C607-r1.md","cycle_hard_max":10,"next_iteration":2768,"review_by_iteration":2774,"review_by_exclusive":true,"review_due_after_iteration":2773,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C607 r2/G4 — The live cast ledger ages and expires on the Training round clock

[Prior review](reviews/review-RE-C607-r1.md) · [r1 plan](reviews/archive/RE-C607/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C607/iteration-reports-r1.md)

**r1 was qualified at one start (2767).** The round-2 live record is real and
asserted at both sizes (`(19, 16, 1104, 0x100, -1)`, provenance aligned,
`demo_cast_effect_totals {19: 16}`, combined equal to the direct clocked
`hero_card.effect_totals` call), the model with that record repacks at elapsed 1
and removes at elapsed 2, and Training off/on restores/starts empty. The primary
acceptance - the live round-3 removal - is NOT observed: 149 preview-admitted
retreat cells were clicked and none started a walk, moved the hero or changed AP
(38), with no `route_error` and an unchanged `turn=hero` label. A click route
that executes nothing is a harness/product inconsistency, not an exhausted
admitted route, so the recorded boundary is not yet supported. Item 3 (a second
live record) was never attempted.

## The observable gap

`SkirmishUI._tick_demo_effects` ages every applied cast record by its own round
delta and rebuilds the totals. In the consumer the round-3 removal has never
been asserted: the hidden test's live assertions are guarded by
`if live is not None and live['training'] and live['hero_alive']`, so a retreat
that does nothing silently degrades the acceptance to "boundary recorded". The
same guard also hides whether the second response is lethal or the retreat
merely failed to execute.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, in one Training session:

- **Retreat route executes or is refused with a reason.** Every attempted cell
  records the product's own preview, the click result and either a started walk
  (`walk_command` non-null) or the exact refusal (route error, label, AP). A
  preview-admitted cell that produces no command is a finding to diagnose
  (coordinate mapping, stale widget, product guard), never a boundary.
- **Round 3, hero alive, Training still on** (after a survived second
  response): the round tick removes the record - `demo_cast_effects == []`,
  the provenance list is empty and aligned, `demo_cast_effect_totals == {}` and
  `combined_effect_totals` equals the direct clocked call over the worn rows and
  no records (the worn-only value).
- **A lethal second response is a boundary only after real attempts**: at least
  one retreat that actually started and settled a walk, and the recorded
  response damage/LIFE. The model proof with the real record stays.
- **Second record, when the run admits it**: a second effect-declaring cast
  (the same entry re-selected is acceptable) at a later round gives two records
  with different `ticked_round`; one tick later the earlier record is removed
  while the later is repacked, the totals equal the direct call over the kept
  records, and provenance stays aligned element by element.
- Training off restores the pre-ON snapshot and a fresh ON starts empty.

## Work

1. **Diagnose first.** Instrument the no-op click: record `lmb_ground_point`'s
   result, `skirmish_owns_ground`, the `run_skirmish_move` refusal and
   `movement.route_error`, and compare the real `holder['image_rect']` with the
   test's `widget_map_view` geometry. Fix the test's mapping if it is wrong; if
   the product refuses, record the exact reason. Do not edit pools or battle
   rules to make a route possible.
2. **Make the route deterministic and honest.** The retreat cells are tried in
   order and the attempt list is recorded; a refused cell is an attempt, not
   success. Assert a walk actually started and settled before any round-3
   observation, and assert `round == 3`, Training on, `records == []`,
   `sources == []`, `totals == {}` and `combined == direct worn-only clocked
   call` when the hero survived.
3. **Second record through the real controls** (only if an effect-declaring
   second cast is admitted after the first response): assert both records with
   distinct `ticked_round`, then the per-record aging and alignment after the
   next tick. Never seed records into product state.
4. **Keep the lifecycle check**: off restores the pre-ON values, on starts empty.
5. **No competing source.** Do not edit pools, mutate save data, add a second
   record store or hand-write ledger rows.

## Verification and limits

Keep failures, skips, callback errors and actual observations. A demonstrated
defect gets a failing case first, a cause fix and a green focused check
(`per_entry_cast_chain` at both sizes, plus `test_effect_rows`, `test_skirmish_ui`
or the cast tests as affected by any product change). A no-op retreat must fail
the test, not pass it as a boundary.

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

Cycle baseline **2766**; review baseline **2767** (the factual STATE high-water
after the r1 review). One start consumed (2767); the hard maximum of 10 applies.
N = **6** (min(6, 10 - 1)). First possible start **2768**; six starts are
2768-2773, so review after **2773** (exclusive 2774) or earlier on acceptance,
material invalidation, a necessary protected change or repeated equivalent
failures without a useful alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
