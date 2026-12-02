<!-- re-plan {"cycle_id":"RE-C500","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2635,"review_baseline":2635,"N":1,"latest_review":"reviews/review-RE-C499.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C500 r1/G3 — One fully automatic slot0 session, factor-term capture

Both baselines 2635; N1, sole authorized start and review deadline **2636**.
No carry-over. C499 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2636 before substantive prep.
Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

Run one operator-authorized fully automatic game session in the disposable
runtime only, per `runs/c499-c500/assignment.md` and
`runs/c499-capture-plan/capture-plan.md`:

1. Preflight on an isolated test process before any launch: the extended
   point schedule (12 established + 13 factor-internal points), including
   the empty-resource-row path, must fire in order with controlled values.
   Refuse the launch if any point or row is missing.
2. One launch from `runtime/disposable/work` with idle/foreground/STOP
   gates. The driver loads slot0 by itself (no manual acknowledgement)
   and records the loaded-scene confirmation (`SCENE_SNAPSHOT`) and
   separately READY before any input. A single load command is not
   enough. If load, scene, target or READY is not confirmed, finish
   without attack: no READY means no strike.
3. One attack: Space + one LMB (the gesture the operator used in the
   C490 authorization), no turn pass, no second strike. No INT3, game
   code/data writes, product change or `/loop`.
4. Factor forecast: compute the percentage from the captured terms of
   one invocation, persist it, then read `FACTOR_RETURN` of the same
   call and compare; do not tune to 22. The independent forecast must
   use only new points and pinned constants. Record every intermediate
   (`S`, the three terms, `X`, `H`, `P`) against its captured sample.
5. Cleanup: clear breakpoints with readback, verify `slot0.sav`
   SHA-256 unchanged and no owned process, then finish/review/report
   and remain paused. No gameplay, admission, parity or optimisation
   claim beyond the captured numbers.

## 2636 checkpoints

1. Before any game launch, qualify the extended observer schedule on an
   isolated test process: all 25 points in order with controlled
   `a,b,u3,u4,L` and expected percent, plus the empty-resource-row path
   and the C496 ack-gate/12-point re-verification. Refuse launch on any
   miss.
2. Run once from `runtime/disposable/work`. The driver loads slot0
   itself; record `SCENE_SNAPSHOT` and the separate READY confirmation.
   Only on READY, emit the one Space+LMB attack without ending the turn.
   On any unconfirmed gate, finish without attack.
3. Retain artifacts, verify observer cleanup and the unchanged save
   digest, then finish and review at 2636 regardless of outcome. Close
   and report, then remain paused. One verified C500 reporter is
   required after the C500 close; C499 has no reporter.

## Boundaries

Exactly one game launch, exactly one attack in that one live session.
Explicitly forbidden: retry of the launch, a second launch, a second
strike, turn pass, synthetic input beyond the single authorized gesture,
INT3, game code/data writes, product changes, `/loop`. Only the
validated hardware-breakpoint observer path. All protected roots and
the baseline remain read-only; outputs stay under `runs/`.
`UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay
parked; G3/G4 remain PARTIAL, `project_complete:false`. No new gameplay,
native combat proof beyond the captured invocation, native/port parity
or measured optimization. Latest review: `reviews/review-RE-C499.md`.
