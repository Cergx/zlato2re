<!-- re-plan {"cycle_id":"RE-C602","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training NPC-response feedback","global_milestone":"G4","baseline_iteration":2753,"review_baseline":2753,"N":6,"latest_review":"reviews/review-RE-C601-r3.md","cycle_hard_max":10,"next_iteration":2754,"review_by_iteration":2760,"review_by_exclusive":true,"review_due_after_iteration":2759,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C602 r1/G4 — Keep the shot result through the NPC response

[Previous final review](reviews/review-RE-C601-r3.md) · [Archived plan](reviews/archive/RE-C601/task-plan-r3.md) · [Archived reports](reviews/archive/RE-C601/iteration-reports.md) · [Closure](reviews/archive/RE-C601/closure.json)

**Decision: `close_partial` of RE-C601, then a new G4 outcome.** RE-C601
verified single-order completion, matched continuation after a refused cast,
structural Training rollback and re-entry projection in the withdrawn viewer,
all as deterministic PORT_ONLY comparisons. Two player-visible edges stayed
open and are the target here: the NPC announcement replaces the hero's shot
result and pools, and a busy refusal promises a return even when the pending
response can end the battle.

**What is established.** The last five reports cover 2749–2753: one order
runs once with summed debits and no residual work; the captured NPC turn
keeps its token/run, finishes normally and the next ground order equals a
quiet branch on full sampled state; Training off rolls the movement snapshot
back except the bounded clock phase; a re-entered cast matches an independent
projection. None of it is a native draw or native turn, and the second cast
in the matched runs is a refusal.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**.
Keep separate traces by run, size, branch and seed under `runs/`.

1. **Reproduce first.** On a hero shot followed by the NPC response, record
   the compact line and details text at every stage: the shot's own result,
   then each [NPC stage line](replay/skirmish_ui.py#L1030-L1073) (approach,
   decision, hit/miss, DOWN) and the final [finish](replay/skirmish_ui.py#L1161-L1172).
   A test that fails on the current behavior must show the shot result
   disappearing from both the compact line and the details while the NPC
   turn runs. Retain the failing case.
2. **Keep the result readable.** Change the shared publication
   ([`_show`](replay/skirmish_ui.py#L134-L155), [`_show_wait`](replay/skirmish_ui.py#L157-L181))
   so the last hero shot line (actor, outcome, damage, LIFE/AP) stays in the details
   above or below the current NPC line for every stage, while the compact line
   keeps naming the current stage. The pool readout may follow the live model;
   the last published shot text may not be silently replaced. No rules, costs,
   turns or RNG change.
3. **Stop promising a return that may not happen.** In
   [`_busy`](replay/skirmish_ui.py#L438-L455) the pending NPC branch currently
   says control returns to the hero. Drive one non-lethal and one lethal seeded
   response and require that the pending label never asserts an unconditional
   return: it names the condition or the possible end (for example that the
   response may end the battle), and the existing battle-over held-result
   message stays for the already resolved defeat. The non-lethal case must
   still lead back to the hero.
4. **End to end.** In matched busy/quiet runs at both sizes, after the change
   require equal final model (round, current, AP, LIFE, positions, both RNG
   states), equal ordered NPC events and equal transition counts, so the
   feedback change adds no roll, debit, turn or duplicate presentation.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect retain a failing consumer case, fix the
cause and show it green at both sizes with focused viewer, skirmish UI and
Training movement checks as affected. A fixture or model test cannot replace
the registered controls and their settled results. The presentation journal is
value-level, so exactly-once claims stay bounded by its sampling.

No seeding beyond the documented deterministic runs, forced turns, invented
targets, changes to spell rules, costs or RNG. The deterministic projection is
not a native draw, general spellbook support or save persistence. Keep C8
parked without a sourced Client idle draw. No Journey, inventory, wear or
unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs and
unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

New cycle baseline **2753**, review baseline **2753**. No starts yet; N =
min(6, 10) = **6**. First possible start **2754**; review after **2759** or
earlier on acceptance, material invalidation, a necessary protected change or
repeated equivalent failures without a useful alternative.
Count failed and interrupted starts against the hard maximum of 10.
These are dependencies, not a quota. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

After the transition is verified and activated and the RE-C601 reporter is
acknowledged, record `begin` before substantive work; retain evidence, clean
up, update STATE/NEXT, finish and commit locally.
