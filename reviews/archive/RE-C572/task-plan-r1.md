<!-- re-plan {"cycle_id":"RE-C572","revision":1,"status":"active","type":"bounded offline native ordinary-shot admission","global_milestone":"G3","baseline_iteration":2671,"review_baseline":2671,"N":1,"latest_review":"reviews/review-RE-C571.md","execution_status":"bounded","offline_only":true,"operator_session_authorization_required":true,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"game_sessions_max":0,"technical_search_limit_minutes":10,"next_iteration":2672,"review_by_iteration":2672,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false,"successor_execution_allowed":false} -->
# RE-C572 r1/G3 — Offline qualification of native ordinary-shot admission

Both baselines 2671; N1 under hard max 10; only start and review deadline
2672. Zero authorized, planned or possible game sessions. Nothing carries
over. This plan is dormant until verified activation. Default verifies
and binds the strategist bridge, verifies the transition, aligns factual
STATE at 2671 and activates, then rechecks STOP, ownership, mode, pause
scope and workflow before `begin --iteration 2672`. C571 has no reporter;
C570's acknowledged result is not repeated.

## Outcome and acceptance

Recover the original game's managed-hero ordinary-shot admission: an
independently attributable current-turn marker and the game-side numeric
AP affordability comparison on the same ordinary-shot request. Bind the
marker to the queried managed actor and the admission reader. Bind the
available-AP field, shot-cost producer, comparison direction and
early-refusal branch in the same dispatch path. Combat tint, bar presence,
flags 2114 alone or `ap_window_x()` do not qualify. A comparison in an
unmapped dispatch arm or a numeric match alone does not qualify.

## Required work and checkpoints

1. Start with `reviews/review-RE-C570.md`, retained C530
   `runs/iteration2651-c530/` and C568 `runs/iteration2670-c568/drive.py`.
   Keep independent actor identity and turn separate from combat entry.
   The C568 gate checks AP window geometry and a matching target hit, not
   numeric affordability. Do not repair or run the live driver.
2. Follow the candidate Server dispatch comparisons in
   `evidence/native-server-full-disassembly-20260916.txt`:
   `FUN_1400a014` output compared to actor `+0x1504`,
   `cmpl 0x1504(%ebp), %eax; jg REFUSE` at `0x140177cb` → `0x140178cb`
   and `0x14017afc` → `0x14017e88`. Establish which path serves the
   ordinary shot; `+0x1504 == 38` matching C552's numeric 38 is a lead only.
3. Check against retained data only. Keep the original C530 evidence
   (accepted under flags 2114, bolt 50→49; Space pass followed by combat
   end at flags 66) separate from offline controls. For a qualified
   static rule, distinguish managed hero vs another or unbound current
   actor, and available AP below, equal to or above cost. Report which
   controls are offline or unavailable; C530's combat end is not a
   matched in-combat off-turn sample and establishes no shot-cost
   threshold. No new native observation or retaliation claim.
4. Preserve the first blocker. If ten minutes of technical search produce
   no usable source, record the first gap and one minimal live-observation
   proposal identifying the missing read and a discriminating comparison.
   The proposal requires separate authorization; do not execute it.
   Record the actual outcome, evidence paths, elapsed time and available
   usage. Finish once, close C572 with one review and one verified result,
   then pause. No retry, relaunch, `/loop`, or successor execution.

## Boundaries

Static/retained-data work only. No game/DXWnd launch, input, live process
sampling, desktop capture, save/settings/HKCU mutation or product change.
Protected roots remain immutable. The existing graceful-close exception
does not apply. No new playable/admitted or PORT_ONLY behavior, general
projection, parity, measured optimization or project completion. G3/G4
stay PARTIAL; RL_24/P55/Diary stay parked. No user action needed for the
offline work; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C571.md` (administrative supersession).
Grant: `runs/c571-c572/assignment.md`. Prior first refusal:
`evidence/product-iteration-2671.json`.
