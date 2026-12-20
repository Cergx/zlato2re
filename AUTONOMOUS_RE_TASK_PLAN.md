<!-- re-plan {"cycle_id":"RE-C603","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect application","global_milestone":"G4","baseline_iteration":2760,"review_baseline":2760,"N":6,"latest_review":"reviews/review-RE-C602-r3.md","cycle_hard_max":10,"next_iteration":2761,"review_by_iteration":2767,"review_by_exclusive":true,"review_due_after_iteration":2766,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C603 r1/G4 — Apply an executed cast's effect, not only its pools

[Previous final review](reviews/review-RE-C602-r3.md) · [Archived plan](reviews/archive/RE-C602/task-plan-r3.md) · [Archived reports](reviews/archive/RE-C602/iteration-reports-r3-final.md) · [Closure](reviews/archive/RE-C602/closure.json)

**Decision: `close_completed` of RE-C602, then a new G4 outcome.** RE-C602 made
the spellbook entry a real player choice and showed, at the value level, that
the selector drives the cast, a refused entry keeps the choice, a busy refusal
changes nothing and an executed cast changes only its projected fields. It did
not show that the cast's EFFECT is applied: the demo consumer applies only
pools/LIFE, and `spell_cast_projection` drops the resolver's `effect_row`,
`side_row` and `result_flags`. For a buff entry such as `elem_brick_wall` the
resolver appends a declared row (`magic_cost._append_row`, `IDSPEC_BUFF`
families) yet the consumer state never receives it. This cycle closes that
consumer gap.

**What is established.** The last five reports cover 2756-2760: entries
`[dark_boiling_blood, dark_control_last, elem_brick_wall]` enumerated; entry 1
executed per projection, entry 2 an explicit unaffordable refusal with
unchanged state, entry 3 unreachable before a selector existed; idle ticks
inert and the executed cast isolated; the busy refusal on the admitted entry
equal to a quiet NPC turn; then a real Listbox selector, entry 3 selected and
executed, the selected-entry busy refusal inert, and a second executed selected
cast isolated. None of it is a native draw or native turn, and no executed
cast's declared effect was observed.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**. Keep
separate traces by run, size, entry and branch under `runs/`.

1. **Reproduce first.** Select `elem_brick_wall` through the registered
   selector event and cast it. Record the resolver outcome
   (`effect_row`, `side_row`, `result_flags`) beside the consumer state before
   and after. A failing case today: the cast is reported and the pools move,
   but the declared effect row is absent from every consumer field. Retain
   that case; do not treat a success label as an applied effect.
2. **Carry the effect to the consumer.** Extend the projection subset
   (`scenario_demo.spell_cast_projection`) with the resolver's effect fields
   and apply them in the shared demo state as an effect ledger (entry, idspec,
   amount, flags, packed duration, source), not just pools/LIFE. Compare the
   applied records with the entry's declared specials/idspec resolved
   independently - not with a second call of the same helper.
3. **Lifecycle.** Training off clears or restores the ledger per the product's
   snapshot semantics; re-entering Training and repeating idle ticks does not
   duplicate the effect; if the packed duration defines expiry or consumption,
   observe it or record the exact boundary instead of asserting it.
4. **Refusal and isolation stay.** A busy or unaffordable cast changes no
   effect, pool, LIFE, mirror or index and keeps the selection. An executed
   cast changes only the projected fields plus the declared effect records;
   the matched busy/quiet NPC turn remains equal.
5. **Update tests honestly.** The model-level magic-entry test stays as it is;
   the viewer consumer test asserts the applied effect ledger and its
   lifecycle. Entry 2 stays an explicit refusal unless its own projection
   admits it - a refusal is a boundary, never a passed cast.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect retain a failing consumer case, fix the
cause and show it green at both sizes with focused viewer, skirmish UI, magic
entry and Training movement checks as affected. A fixture or model test cannot
replace the registered controls and their settled results.

No seeding, forced turns, invented targets, pool edits to make a refused entry
affordable, changes to spell rules, costs or RNG. The projection shares
`resolve_entry_cast` with the product and draw 0 is deterministic: applying the
effect row is a wiring proof, not independent spell math, a native draw,
general spellbook support or save persistence. Value-level sampling, no pixel
capture. Keep C8 parked without a sourced Client idle draw. No Journey,
inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs and
unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

New cycle baseline **2760**, review baseline **2760**. No starts yet; N =
min(6, 10) = **6**. First possible start **2761**; review after **2766** or
earlier on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.
Count failed and interrupted starts against the hard maximum of 10.
These are dependencies, not a quota. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

After the transition is verified and activated and the RE-C602 reporter is
acknowledged, record `begin` before substantive work; retain evidence, clean
up, update STATE/NEXT, finish and commit locally.
