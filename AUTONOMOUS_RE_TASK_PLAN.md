<!-- re-plan {"cycle_id":"RE-C606","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect aggregation","global_milestone":"G4","baseline_iteration":2765,"review_baseline":2765,"N":6,"latest_review":"reviews/review-RE-C605-r2.md","cycle_hard_max":10,"next_iteration":2766,"review_by_iteration":2771,"review_by_exclusive":true,"review_due_after_iteration":2770,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C606 r1/G4 — The combined total applies the same save clock as the hero card

[Prior review](reviews/review-RE-C605-r2.md) · [r1 plan](reviews/archive/RE-C605/task-plan-r2.md) · [r1 reports](reviews/archive/RE-C605/iteration-reports-r2.md) · [closure](reviews/archive/RE-C605/closure.json)

**RE-C605 closed completed at two starts (2764-2765).** The combined total is
one native `hero_card.effect_totals` call over the retained worn rows and the
live records, and the multi-record walk is pinned by hand-computed native
expectations. The review's one remaining behavior gap is the clock: the
combined entry point passes no `phase`/`hour`/`minute`, while
`hero_card.hero_card` passes the save clock.

## The observable gap

`effect_rows.combined_totals` (and `active_totals`) call `effect_totals` with
its defaults `phase=0.0, hour=0, minute=0`. `hero_card.hero_card` computes
`_phase, _hour, _minute` from `load_info_clock(world)` and `day_night` and
passes them. `modifier_value`'s row gate (`_row_gate`) rejects a `0x02`
day-only row unless phase is 1.0, a `0x04` night-only row unless phase is 0.0,
and evaluates a `0x08` hour window against hour/minute. So for a status row
carrying a gate bit the consumer's combined total can disagree with the hero
card: a day-only row is always dropped, a night-only row always kept, and an
hour-window row is judged at hour 0.

## Outcome

The combined worn+status total is computed with the SAME clock inputs the hero
card uses: `combined_totals`/`active_totals` accept `phase`, `hour`, `minute`
(defaults unchanged), the consumer derives them once from the save clock and
passes them, and at the model level a gated row is included or excluded
exactly as `effect_totals` with the same clock decides. At 1280x720 and
1440x1040 in the [withdrawn production viewer](tests/test_skirmish_viewer_path.py)
the consumer's combined value equals the direct clocked `effect_totals` call,
and the clock it used equals the save's `load_info_clock`/`day_night` values.
Ungated values, including the live `0x450` record `{19: 16}`, are unchanged.

## Work

1. **RED first at the model level.** With explicit clocks, show the current
   call disagrees for a gated row: a `0x42` (day-only) row is excluded at day
   under the default inputs but included by `effect_totals(..., phase=1.0)`,
   and a `0x44` (night-only) row is the reverse. Retain the observation.
2. **Thread the clock, one source.** `combined_totals(worn, records, *,
   phase=0.0, hour=0, minute=0)` and `active_totals(records, *, ...)` forward
   the values to the single `effect_totals` call. In the consumer read the
   clock once from the world (`load_info_clock` + `day_night`) and pass the
   same triple to the combined total; do not add a second clock source or
   re-derive it per tick.
3. **Model pins with the real entry point.** A day-only row: included at
   phase 1.0, excluded at 0.0. A night-only row: the reverse. An hour-window
   `0x08` row: inside the window included, outside excluded, boundary minutes
   respected. An ungated row is identical under every clock.
4. **Consumer acceptance at both sizes.** Assert the consumer's
   `combined_effect_totals` equals
   `hero_card.effect_totals(worn, status_records=kept, phase=..., hour=...,
   minute=...)` with the clock observed from the consumer, and that the
   observed clock equals the save's `load_info_clock`/`day_night`. The live
   `0x450` record stays `{19: 16}`.
5. **Lifecycle.** The clock inputs (or the recomputed total) are captured and
   restored with the Training snapshot and cleared with the ledger on save
   load, discard or a snapshot-less end; a re-entry recomputes from the same
   clock.
6. **No competing source or ledger.** Do not seed records into product state,
   edit pools, mutate save data or add a second record store. A gated row that
   no castable entry can produce is a recorded model-level case, not a reason
   to invent one.

## Verification and limits

Keep failures, skips, callback errors and actual observations. A demonstrated
defect gets a failing case first, a cause fix and a green focused check at both
sizes as affected (`per_entry_cast_chain`, `test_effect_rows`,
`test_hero_card`, `test_skirmish_ui`, the cast tests). A fixture or model test
cannot replace the registered controls and their settled results.

PORT_ONLY, value-level sampling, no pixel capture; the demo record is not a
save record; the elapsed convention is the port's one minute per round, not
native wall-clock timing; the live round-3 removal and a second live record
remain boundaries. The projection shares `resolve_entry_cast` with the
product: this is a wiring proof, not independent spell math. Keep C8 parked
without a sourced draw. No Journey, inventory, wear or unrelated feedback
expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. No night window is open; none is assumed.
Protect immutable inputs and unrelated changes. No game data, PNGs, dumps or
saves in commits.

## Accounting

Cycle baseline **2765**; review baseline **2765** (the closed RE-C605 high
water). Zero starts consumed; the hard maximum of 10 applies. N = **6**
(min(6, 10)). First possible start **2766**; review after **2770** or earlier
on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
