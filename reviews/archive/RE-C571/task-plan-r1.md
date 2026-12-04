<!-- re-plan {"cycle_id":"RE-C571","revision":1,"status":"active","type":"paused administrative handoff","global_milestone":"G3","baseline_iteration":2671,"review_baseline":2671,"N":1,"latest_review":"reviews/review-RE-C570.md","execution_status":"paused","operator_session_authorization_required":true,"authorized_starts":0,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"next_iteration":null,"review_by_iteration":null,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":false,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false,"successor_execution_allowed":false} -->
# RE-C571 r1/G3 — Paused administrative handoff

Both baselines 2671; schema-only N1 under hard max 10. Zero authorized
or counted starts and zero authorized or planned sessions. No next
iteration, review deadline, carry-over or C571 reporter. Administrative
activation, schema `active` and any helper-computed `execute` or next
iteration ID do not authorize execution.

## Outcome and acceptance

Preserve the C570 closure and settle exactly one verified C570 result.
No gameplay acceptance target. Iteration 2671 finished `partial`:
the fresh authoritative `slot1.sav` and disposable overlay matched, but
prelaunch qualification lacked an independent managed-hero active-turn
gate. The retained AP helper measures pixel x, not shot affordability.
Zero sessions consumed; no launch, input, live observation or retaliation
binding. The unused conditional session allowance does not carry over.

## Required work and checkpoints

1. Default verifies and binds the strategist bridge, verifies
   `reviews/transitions/RE-C570-to-RE-C571.json`, aligns the sole STATE NEXT
   at 2671, and activates C571 for accounting only. Do not finish 2671 again.
2. Use `reviews/archive/RE-C570/reporter-inputs.json` and fresh
   parent-clock `recorded_utc` for one C570 result. Verify the bridge
   and unique complete result before `reported --cycle RE-C570`.
   Keep unresolved reporting pending. No C571 or C569 result; do not
   redispatch the acknowledged C568 report.
3. Stay paused. Preserve the C570 run, mode, STOP, owner, roles and factual
   STATE history/high-water. Do not begin, prepare, launch, retry, relaunch,
   watch the desktop or enable `/loop`.

## Boundaries

Only under a separate future grant could native work resume. Qualify an
independent managed-hero active-turn predicate and live numeric AP versus
ordinary shot cost in the exact launch build. Keep the existing independent
load/scene, separation, wear/READY, relation, motion and hit-key gates and the
same-call retaliation acceptance. The retained C568 combat and null-hit samples
do not establish those missing gates; dwell is not a diagnosis.

The permanent graceful-close exception in `AUTONOMOUS_RE_USER_ACTIONS.md`
is unchanged. It does not grant a launch or relax stable 120 s idle, foreground,
ownership, STOP or protected-input gates. No new playable/admitted or PORT_ONLY
behavior, general projection, parity or measured optimization. G3/G4 stay
PARTIAL; RL_24/P55/Diary stay parked; `project_complete:false`. No user action
is required while paused; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C570.md`.
Evidence/reuse: `evidence/product-iteration-2671.json`,
`reviews/archive/RE-C570/`, `runs/iteration2671-c570/`.
