<!-- re-plan {"cycle_id":"RE-C604","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect duration","global_milestone":"G4","baseline_iteration":2761,"review_baseline":2762,"N":6,"latest_review":"reviews/review-RE-C604-r1.md","cycle_hard_max":10,"next_iteration":2763,"review_by_iteration":2769,"review_by_exclusive":true,"review_due_after_iteration":2768,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C604 r2/G4 — The live status record feeds the ported stat reader and expires

[Review r1](reviews/review-RE-C604-r1.md) · [Archived plan r1](reviews/archive/RE-C604/task-plan-r1.md) · [Archived reports](reviews/archive/RE-C604/iteration-reports-r1.md) · [Revision record](reviews/archive/RE-C604/revision-r1-to-r2.json)

**Decision: `revise_approach` after the r1 interval review.** Keep cycle RE-C604,
start 2762 and every count. The r1 result stands: the applied cast row is the
native five-dword status record stored through `effect_rows.status_append`, aged
by the battle round clock through `tick_timed_durations` at the port's stated
one elapsed minute per combat round, repacked live `0x200`→`0x100` (whole field3)
with provenance kept, removed at elapsed 2 on the ported model with the real
record, and restored by the Training snapshot. The review corrected one
boundary: the port DOES own a status-record stat reader.

**What is established.** Start 2762 at both sizes: `elem_brick_wall` stores
`(19, 16, 1104, 0x200, -1)`; after one NPC turn (round 2) the same record is
`(19, 16, 1104, 0x100, -1)`; the model with the real record keeps `0x100` at
elapsed 1 and removes it at 2. `hero_card.effect_totals`/`effective_stats` read
status rows through `ctx_effect_records` (FUN_14050dd0) and `modifier_value`
(FUN_14007fb0); `_BONUS_FIELDS` maps id 19 to `resist_chopping`, and flags `0x450`
pass `_row_gate` with an additive `+16`. The review checked directly that
`effect_totals([], status_records=[(19, 16, 1104, 0x200, -1)]) == {19: 16}`
(named `resist_chopping 16`), that the repacked `0x100` record still gives 16,
and that an empty list gives `{}`. The RL_5 consumer does not join the live
record to that reader, and the live removal is unobserved because the second NPC
turn is lethal.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L9538)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**. Keep
separate traces by run, size, entry and branch under `runs/`.

1. **Reproduce first.** With the record alive, the consumer's stat total for the
   applied id is absent or zero - the reader sees only worn rows. Retain the
   failing case; a stored record that no reader sees is not a consumed effect.
2. **Join at read time, no second ledger.** Compute the status-record
   contribution from `demo_cast_effects` through
   `hero_card.effect_totals` (empty worn rows) and expose it beside the
   existing `saved_effect_totals` as the named bonus. Do not merge sums the
   native REPLACE/RELATIVE semantics would not merge, do not mutate the save
   data, and do not add a competing record store.
3. **Expiry is observed.** While the record lives the named bonus is 16; after
   the round-2 `0x10` repack it is still 16 (flags unchanged); when the record is
   removed the bonus disappears and the total returns to the worn-only value.
   Prefer the live round-3 removal: if a retreat (the route already demonstrated
   at iterations 2739/2742) keeps the hero alive through the second NPC turn,
   observe it in the consumer. If no admitted route survives, record that exact
   boundary and prove the reader's reversion at elapsed 2 on the model with the
   real record. State the elapsed convention; do not claim native wall-clock
   timing.
4. **Reader and gate stay honest.** Keep the `0x400` pre-gate skip. Compare the
   record's `idspec` and `flags` with the entry's independent declaration and
   assert the named bonus while alive, after repack and at expiry. If the named
   bonus is not the one the native sheet would show, record that instead of
   inventing a stat.
5. **Lifecycle and refusals stay.** The Training snapshot captures/restores the
   record list and the derived total; a save load, a discard or a snapshot-less
   Training end clears them. Busy and unaffordable casts change no record,
   total, pool, LIFE, mirror or index and keep the selection; the matched
   busy/quiet NPC turn remains equal.
6. **Update tests honestly.** Extend the joined `per_entry_cast_chain` consumer
   test with the reader assertions; keep the model-level magic tests. An
   assertion that a field merely exists is not enough.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect retain a failing consumer case, fix the
cause and show it green at both sizes with focused viewer, skirmish UI, magic
entry, hero-card and Training movement checks as affected. A fixture or model
test cannot replace the registered controls and their settled results.

No seeding, forced turns, invented targets, pool edits to make a refused entry
affordable, changes to spell rules, costs or RNG. The projection shares
`resolve_entry_cast` with the product: this is still a wiring proof, not
independent spell math, a native draw or general spellbook support. The reader
join is the same aggregation the save-backed hero card uses, but the demo record
is not a save record; the per-record tick wrapper does not exercise the native
multi-record index dance. PORT_ONLY, value-level sampling, no pixel capture.
Keep C8 parked without a sourced Client idle draw. No Journey, inventory, wear
or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs and
unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2761** preserved; review baseline **2762**. One unique start
counted (2762, `completed`); nine starts remain under the hard maximum of 10.
N = min(6, 10 − 1) = **6**. First possible start **2763**; review after **2768**
or earlier on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.
Count failed and interrupted starts against the hard maximum of 10.
These are dependencies, not a quota. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

After the revision is verified and applied, record `begin` before substantive
work; retain evidence, clean up, update STATE/NEXT, finish and commit locally.
