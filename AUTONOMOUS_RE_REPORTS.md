<!-- re-reports {"cycle_id":"RE-C601","revision":3,"baseline_iteration":2743,"review_baseline":2748,"N":5} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2744, "iteration_id": "Iteration2744", "cycle_id": "RE-C601", "started_utc": "2026-12-20T12:43:02.247255+00:00"} -->

<!-- re-report {"iteration": 2744, "iteration_id": "Iteration2744", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "b6d68eb50149e921222a37fe59477f1eeb3cd78e846ed5077aff7dfde340f1fe"} -->
## Iteration2744 (RE-C601 r1/G4): one known self-spell, one debit, then a move

- In the withdrawn RL_5 viewer at 1280x720 and 1440x1040 (--training-mode full): the Cast control is laid out and reachable in the details pane; the loaded spellbook holds dark_boiling_blood first; one invocation debits exactly the projection's EP and AP ((80,50,30) pools -> LIFE 60, EP 37, AP 18), applies the LIFE effect (80 -> 60, alive true), the installed line names the spell and the new LIFE, and the saved cast mirror equals (LIFE, EP, AP).
- A nearby ground order is accepted and settles on a different cell; at every walk sample the movement AP equals the battle pool and never exceeds the reduced AP (no stale credit).
- Limits: the deterministic projection uses draw 0, not a native draw; the movement combat object is not bound before the first order (recorded), so the AP agreement is measured during the walk.
- tests/test_skirmish_viewer_path.py -k self_cast 1 OK. evidence/rl5-self-cast-then-move-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2745, "iteration_id": "Iteration2745", "cycle_id": "RE-C601", "started_utc": "2026-12-20T12:47:22.643989+00:00"} -->

<!-- re-report {"iteration": 2745, "iteration_id": "Iteration2745", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "a6842bdf21d1405f1016cf293f0b621222dda683d7baf413c5bf926fcba93d3a"} -->
## Iteration2745 (RE-C601 r1/G4): a busy cast is refused, Training restores

- RED first: during the NPC turn the Cast button was not refused - run_demo_cast had no busy admission and wrote pools, LIFE and the saved mirror while the NPC owned the turn.
- Fix: run_demo_cast asks the same busy admission as attack/order/End turn; during the NPC turn or any hero presentation it refuses with an installed reason and keeps the spellbook choice. At both sizes pools, LIFE, mirror, cast index, RNG state and the turn object are unchanged by the refusal.
- Training off restores the pre-Training mirror, cell and pools; a re-entered cast is fresh (one LIFE effect from the restored pools).
- test_skirmish_viewer_path -k cast_refusal 1 OK, test_skirmish_ui 18 OK, test_training_walk 94 OK. evidence/rl5-cast-busy-refusal-and-restore-20261220.json.
- Remaining r1 items: the unaffordable cast on an idle hero turn; details-scrolling reachability is asserted (the Cast control is laid out).
<!-- /re-report -->

<!-- re-start {"iteration": 2746, "iteration_id": "Iteration2746", "cycle_id": "RE-C601", "started_utc": "2026-12-20T13:04:04.097831+00:00"} -->

<!-- re-report {"iteration": 2746, "iteration_id": "Iteration2746", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "905e9203dda5cca6a54581213c3b9c8541325676e870049e5202830bacadf4cf"} -->
## Iteration2746 (RE-C601 r1/G4): an unaffordable cast keeps the choice

- Found while writing the test (the cast loop never terminated): run_demo_cast advanced the spellbook index BEFORE the projection, so every refused attempt consumed the next entry; a projection exception was also swallowed with no installed reason.
- Fix: the index advances only when the cast is admitted, and an exception is shown as 'Demo cast <tech> failed: <reason>'.
- Measured at both sizes: one successful dark_boiling_blood cast (pools [37,18], LIFE 60), then dark_control_last refused as unaffordable with pools, LIFE, mirror, cast index (1) and RNG unchanged; a matched quiet run with the same one cast and no refused attempt is equal before the next move and settles identically (final pools [37,17], moved true, equal RNG).
- test_skirmish_viewer_path -k unaffordable 1 OK. evidence/rl5-unaffordable-cast-keeps-choice-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2747, "iteration_id": "Iteration2747", "cycle_id": "RE-C601", "started_utc": "2026-12-20T13:19:41.990609+00:00"} -->

<!-- re-report {"iteration": 2747, "iteration_id": "Iteration2747", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "06e962ccab96973608139cc3aa840fce7bbfae6e13b4f44c21d709d68d54ade3"} -->
## Iteration2747 (RE-C601 r2/G4): exact settlement of the order with the AP left

- Start recorded LATE after the work (counted normally, no new number).
- The self-cast drive now forecasts the ground order on the product's own isolated copy (preview_command with the live pool AP) BEFORE the real click, then executes it: the forecast accepts, reaches the target and is not bounded; the settled cell equals both the requested cell and the forecast cell; the real AP after equals the forecast AP after, the first walk sample equals the forecast AP before, and the forecast cost equals before minus after and is positive. Movement AP equals the battle pool at every sample and never exceeds the reduced budget.
- tests/test_skirmish_viewer_path.py -k self_cast 1 OK (7 s). evidence/rl5-self-cast-then-move-20261220.json (extended).
<!-- /re-report -->

<!-- re-start {"iteration": 2748, "iteration_id": "Iteration2748", "cycle_id": "RE-C601", "started_utc": "2026-12-20T13:21:15.347605+00:00"} -->

<!-- re-report {"iteration": 2748, "iteration_id": "Iteration2748", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "9c87eb62a8b264ae9a3c62c31072d2eb9b0a02f647f893dd1451efb423f24a29"} -->
## Iteration2748 (RE-C601 r2/G4): the refused cast interrupts nothing; Training restores every field

- During the NPC turn the Cast is refused with the installed reason and the NPC turn COMPLETES: its event list stays intact (5 events) and control returns to the hero in round 2 - the refusal interrupted no action.
- After Training off the product's own snapshot is restored field by field: saved cast mirror, cast index and control cell equal the snapshot values; the skirmish exists exactly when the snapshot had one; the movement combat object IS the snapshot object (identity). The mirror while Training was on differed, so the restore is a real change, not a no-op.
- tests/test_skirmish_viewer_path.py -k cast_refusal 1 OK (12 s). evidence/rl5-busy-cast-turn-continuity-restore-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2749, "iteration_id": "Iteration2749", "cycle_id": "RE-C601", "started_utc": "2026-12-20T14:53:41.109011+00:00"} -->

<!-- re-report {"iteration": 2749, "iteration_id": "Iteration2749", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "4c45d13ce41983a11981e5bdb560e70d6319a24d11bead63723d6382b2d670d9"} -->
## Iteration2749 (RE-C601 r3/G4): the accepted order runs once

- After the self-cast one ground click starts exactly one running order: the walk_command journal is one contiguous True run to settlement (no restart), every AP change is a debit, the debits sum exactly to the forecast cost, and for 20 updates after settlement nothing runs and AP stays at the settled value - at 1280x720 and 1440x1040.
- tests/test_skirmish_viewer_path.py -k self_cast 1 OK. evidence/rl5-single-order-completion-20261220.json.
- Limit: sample-level (two runs inside one Tk update would be invisible).
<!-- /re-report -->

<!-- re-start {"iteration": 2750, "iteration_id": "Iteration2750", "cycle_id": "RE-C601", "started_utc": "2026-12-20T14:55:03.735379+00:00"} -->

<!-- re-report {"iteration": 2750, "iteration_id": "Iteration2750", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "d788d02a5df95eb9deed0059d13e33fc1447ac296b2cc436e883eafe2f892a7e"} -->
## Iteration2750 (RE-C601 r3/G4): the battle continues exactly as without the refused cast

- Two matched hidden runs per size (1280x720, 1440x1040): one presses Cast during the NPC turn (refused), one does not. After the turn, the return state (round, current actor), the NPC executed events, the pools/LIFE/AP and the next legal cast's resulting state and installed label are identical between the runs - no reset or re-entry was used.
- tests/test_skirmish_viewer_path.py -k cast_refusal 1 OK (23 s). evidence/rl5-uninterrupted-continuation-20261220.json.
- Limit: the process-local turn id is excluded from the cross-run comparison; the next legal action is a cast.
<!-- /re-report -->

<!-- re-start {"iteration": 2751, "iteration_id": "Iteration2751", "cycle_id": "RE-C601", "started_utc": "2026-12-20T14:57:08.855877+00:00"} -->

<!-- re-report {"iteration": 2751, "iteration_id": "Iteration2751", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "b0e196ec198ac826c799d122a9bb213f4a8c4e3c823505bbe07bb8fcce465f17"} -->
## Iteration2751 (RE-C601 r3/G4): structural rollback at Training off

- Read immediately after the toggle and before the next update, at 1280x720 and 1440x1040: every movement snapshot field equals its recorded value except `_last_tick`; the controlled float, route-world occupancy, control cell, combat object identity and every combat field (ap, max_ap, accumulator, turn_active, reach, stopped) are equal.
- `_last_tick` is the mover's processed clock phase: it never rewinds below the snapshot (recorded values snapshot/after toggle/after update) and advances again with the next update, so its exact restored value is not separable from outside - bounded, not claimed exact.
- tests/test_skirmish_viewer_path.py -k cast_refusal 1 OK (23 s). evidence/rl5-structural-rollback-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2752, "iteration_id": "Iteration2752", "cycle_id": "RE-C601", "started_utc": "2026-12-20T15:30:40.671065+00:00"} -->

<!-- re-report {"iteration": 2752, "iteration_id": "Iteration2752", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "c0858f7fe78a226f41cfb65037d01fad37694726d68b71a305296b6833176587"} -->
## Iteration2752 (RE-C601 r3/G4): a re-entered cast matches an independent projection

- Test-only: the cast-refusal drive now records the post-restore refresh (stale walk command, NPC turn, hero attack, walking) and, after re-entering Training, the restored pools, cast index and the independently computed `spell_cast_projection` of exactly those inputs. The old fresh check repeated the cast's own delta; it now compares against that projection.
- Measured at 1280x720 and 1440x1040: no stale work after the refresh; pools restored to the pre-Training [80,50,38]; `dark_boiling_blood` from index 0 gives EP cost 13 / AP cost 20, LIFE 80->60, caster EP 37 / AP 18, alive, saved mirror (60,37,18), index 0->1, and the installed line names the spell and the new LIFE.
- Limit: the projection shares `resolve_entry_cast` with the product, so this proves the wiring (restored inputs, index, mirror, pools), not the resolver's arithmetic; draw 0 is deterministic, not a native draw.
- tests/test_skirmish_viewer_path.py -k cast_refusal 1 OK (23 s). No product code changed. evidence/rl5-reentry-fresh-cast-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2753, "iteration_id": "Iteration2753", "cycle_id": "RE-C601", "started_utc": "2026-12-20T15:41:59.474777+00:00"} -->

<!-- re-report {"iteration": 2753, "iteration_id": "Iteration2753", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "7ab4d21b75dd6ac494075a3e0dd88e9b5b3da83de6f3b38896941d301890e2fc"} -->
## Iteration2753 (RE-C601 r3/G4): the refused cast's turn finishes normally and the next legal move matches a quiet branch on full state

- Start recorded LATE after the work (counted normally, no new number).
- Test-only extension of the cast-refusal drive: the captured NPC turn records its token/run identity and post-completion status; the sample now carries owner, round, alive, positions, hero cell, pending work, both `rng` and `arm_rng`; the ground order after the idle unaffordable cast is followed to settlement.
- At 1280x720 and 1440x1040: token and run unchanged, not cancelled, run closed, slot empty, five ordered events equal to the quiet branch; `dark_control_last` refused with no state change including `arm_rng`; the ground order settles (73,81)->(73,82) for AP 38->35, leaves no pending walk/NPC/attack, and every sampled field equals the quiet run before and after settlement.
- Limit: the process-local turn id is excluded from cross-run comparison; one ground step; the second cast is refused, so no second spell effect is compared.
- tests/test_skirmish_viewer_path.py -k cast_refusal 1 OK (25 s). No product code changed. evidence/rl5-matched-continuation-full-state-20261220.json.
<!-- /re-report -->
