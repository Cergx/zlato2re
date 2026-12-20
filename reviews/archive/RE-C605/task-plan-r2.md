<!-- re-plan {"cycle_id":"RE-C605","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect aggregation","global_milestone":"G4","baseline_iteration":2763,"review_baseline":2764,"N":6,"latest_review":"reviews/review-RE-C605-r1.md","cycle_hard_max":10,"next_iteration":2765,"review_by_iteration":2770,"review_by_exclusive":true,"review_due_after_iteration":2769,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C605 r2/G4 — Several live records age through the native loop and the combined total follows each one

[Prior review](reviews/review-RE-C605-r1.md) · [r1 plan](reviews/archive/RE-C605/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C605/iteration-reports-r1.md)

**RE-C605 r1 was accepted with qualifications at one start (2764).** The
combined total is now the single native `hero_card.effect_totals` call over the
retained worn rows and the live record, exposed at cast append and after every
round tick. The untested edge is the native multi-record aging loop: the port
ticks the whole record list, but the consumer only ever holds one record, and
the model pins bypass the combined entry point.

## The observable gap

`tick_timed_durations` walks the native list with an in-branch index adjustment
after a deletion (the shifted successor must be processed next, never skipped)
and two duration shapes for `0x20` records (a zero low word uses
`(field3 >> 24) + ((field3 >> 16) & 0xFF) * 0x3C`; a non-zero low word uses
`_packed_low_duration`). No current test places two records of different shapes
in one list, and the consumer wrapper only sees a one-element list, so a wrong
index step or branch choice would go unnoticed. The combined total is asserted
only as equality with the same function, and its busy-branch value is recorded
but never compared.

## Outcome

At the model level, and in the [withdrawn production viewer](tests/test_skirmish_viewer_path.py)
at 1280x720 and 1440x1040 wherever a second record is reachable without editing
pools or inventing product records: a mixed list of live records ages exactly as
the documented native walk (explicit expected list per round, no skipped
successor, both `0x20` duration branches, `0x10` low-duration records), and
after every step `combined_effect_totals` equals the single
`hero_card.effect_totals(worn_mods, kept_records)` call. A refused cast leaves
the combined value unchanged. Replace, no-mode and max-absolute are pinned
through `effect_totals` itself, and the base-10 relative pin is captioned as a
`modifier_value` property (the combined call uses base 0).

## Work

1. **RED first, explicit native expectations.** Hand-compute the expected list
   for each round of the documented walk:
   - `[A(0x20, 2 min), B(0x10, 1 min)]` at elapsed 1 -> `[A(1 min)]` (B deleted,
     A not skipped);
   - deletion at index 0 with a successor: `[B(0x10, 1 min), A(0x20, 2 min)]`
     at 1 -> `[A(1 min)]`;
   - a `0x20` record with a non-zero low word taking the `_packed_low_duration`
     branch, and one with a zero low word taking the minute/hour branch;
   - an expired `0x20` record followed by another record.
   Retain any mismatch; fix `tick_timed_durations` RED-first if the port
   diverges from the documented walk.
2. **Combined total at every step.** After each tick assert
   `combined_totals(worn, kept)` equals
   `hero_card.effect_totals(worn, status_records=kept)`, and pin at least one
   exact number where a replace row in the list discards an additive
   predecessor.
3. **Consumer wrapper.** Feed the real `SkirmishUI` tick path a mixed list if
   the admitted save and pools can produce a second record without pool edits;
   otherwise state the one-record boundary and keep the model proof. Assert the
   busy-branch `combined_after_turn` is unchanged by the refused cast.
4. **Live expiry.** If the retreat survives the second NPC turn, assert the
   live round-3 removal clears both partial totals and the combined total;
   otherwise record the boundary.
5. **Pin the entry point.** Move or duplicate the replace/no-mode/max-absolute
   pins to `effect_totals(worn, status_records=rows)` and caption the base-10
   relative pin as `modifier_value`-only.
6. **No competing ledger.** Keep the partial totals as provenance; do not
   mutate save data, add a second record store, seed records into product
   state, or edit pools to make a refused entry affordable.

## Verification and limits

Keep failures, skips, callback errors and actual observations. A demonstrated
defect gets a failing case first, a cause fix and a green focused check at both
sizes as affected (`per_entry_cast_chain`, `test_effect_rows`, `test_hero_card`,
`test_skirmish_ui`, the cast tests). A fixture or model test cannot replace the
registered controls and their settled results.

PORT_ONLY, value-level sampling, no pixel capture; the demo record is not a save
record; the elapsed convention is the port's one minute per round, not native
wall-clock timing; clock-gated rows stay outside the combined call (a recorded
narrow gap). The projection shares `resolve_entry_cast` with the product: this
is a wiring proof, not independent spell math. Keep C8 parked without a sourced
draw. No Journey, inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. No night window is open; none is assumed. Protect
immutable inputs and unrelated changes. No game data, PNGs, dumps or saves in
commits.

## Accounting

Cycle baseline **2763**; review baseline **2764** (r1's start is preserved and
covered by this review). One start is consumed; the hard maximum of 10 applies
with nine remaining. N = **6**. First possible start **2765**; review after
**2769** or earlier on acceptance, material invalidation, a necessary protected
change or repeated equivalent failures without a useful alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
