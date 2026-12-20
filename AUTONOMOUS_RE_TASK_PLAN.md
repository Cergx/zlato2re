<!-- re-plan {"cycle_id":"RE-C604","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect duration","global_milestone":"G4","baseline_iteration":2761,"review_baseline":2761,"N":6,"latest_review":"reviews/review-RE-C603-r1.md","cycle_hard_max":10,"next_iteration":2762,"review_by_iteration":2768,"review_by_exclusive":true,"review_due_after_iteration":2767,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C604 r1/G4 — Consume the cast effect: a live status record with expiry

[Previous final review](reviews/review-RE-C603-r1.md) · [Archived plan](reviews/archive/RE-C603/task-plan-r1.md) · [Archived reports](reviews/archive/RE-C603/iteration-reports.md) · [Closure](reviews/archive/RE-C603/closure.json)

**Decision: `close_completed` of RE-C603, then a new G4 outcome.** RE-C603 made
an executed cast's declared effect row reach the consumer: the projection
carries `effect_row`/`side_row`/`result_flags`, and the demo consumer stores a
copy-on-write record with the Training snapshot lifecycle. It did not make the
record live: the ledger is a bespoke dict, nothing reads or ages it, and the
packed duration is stored but never consumed. The port already owns the native
record model (`effect_rows.status_append` = FUN_1401792c with the hard cap 50,
`status_remove_at`, `tick_timed_durations` = FUN_1405719c, `ctx_effect_records`
and `modifier_value` used by `hero_card`). This cycle joins the applied cast row
to that model so the effect has a duration, a consumed record and an honest end.

**What is established.** Start 2761: at both sizes `elem_brick_wall` appends one
record with idspec 19, amount 16, flags `0x450` and packed `0x200`, equal to the
independently loaded declaration for idspec and flags (`flags | 0x400`); the
other two entries append nothing; a busy attempt after the effect keeps the
record and the selection while the NPC turn completes; Training off restores
`None` and on starts empty. Row flags `0x450` include the `0x10` duration bit,
so the ported tick reads the packed low halfword as minutes: `0x200` is two
minutes.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**. Keep
separate traces by run, size, entry and branch under `runs/`.

1. **Reproduce first.** Cast `elem_brick_wall` and advance the elapsed time the
   ported tick would use. A failing case today: the record is unchanged and
   never removed - no tick consumes it and no reader sees it. Retain the
   failing case; a stored field is not a consumed effect.
2. **Enter the native record model.** Apply the row through
   `effect_rows.status_append` with the target's capacity so the five-dword
   record `(id, amount, flags, packed, -1)` is the stored state, and keep the
   entry provenance the ledger already provides (a parallel side table if the
   native record cannot carry it) without changing the record's native shape.
   Do not keep two competing ledgers.
3. **Expiry is observed, not asserted.** Advance the elapsed input through
   `tick_timed_durations` at the existing clock/round boundary and record the
   boundary: one step below two minutes the record stays with the repacked
   low halfword, at or above it the record is removed exactly per the `0x10`
   branch (whole field3 repacked while alive). State the elapsed convention
   the port uses (combat rounds use an elapsed 1 per round) instead of claiming
   native wall-clock timing.
4. **Readers and gate.** Flags `0x450` carry `0x400`, so the resolver's resist
   pre-gate is skipped - keep that. If a ported reader consumes the HACKING
   resistance id for an observable stat, show the value while the record lives
   and its reversion at expiry. If no such reader exists, record that exact
   boundary; do not invent stat semantics to make the test look complete.
5. **Lifecycle and refusals stay.** The Training snapshot captures/restores the
   record list, and a save load, a discard or a snapshot-less Training end
   clears it. Busy and unaffordable casts change no record, pool, LIFE, mirror
   or index and keep the selection; the matched busy/quiet NPC turn remains
   equal.
6. **Update tests honestly.** Keep the model-level magic tests; the viewer
   consumer test asserts the stored record, its repack and its expiry boundary,
   comparing idspec and flags with the entry's independent declaration. An
   assertion that the field merely exists is not enough.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect retain a failing consumer case, fix the
cause and show it green at both sizes with focused viewer, skirmish UI, magic
entry and Training movement checks as affected. A fixture or model test cannot
replace the registered controls and their settled results.

No seeding, forced turns, invented targets, pool edits to make a refused entry
affordable, changes to spell rules, costs or RNG. The projection shares
`resolve_entry_cast` with the product: this is still a wiring proof, not
independent spell math, a native draw or general spellbook support. The
duration tick is the ported model with an explicit elapsed convention, not a
native clock measurement. Value-level sampling, no pixel capture. Keep C8
parked without a sourced Client idle draw. No Journey, inventory, wear or
unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs and
unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

New cycle baseline **2761**, review baseline **2761**. No starts yet; N =
min(6, 10) = **6**. First possible start **2762**; review after **2767** or
earlier on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.
Count failed and interrupted starts against the hard maximum of 10.
These are dependencies, not a quota. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

After the transition is verified and activated and the RE-C603 reporter is
acknowledged, record `begin` before substantive work; retain evidence, clean
up, update STATE/NEXT, finish and commit locally.
