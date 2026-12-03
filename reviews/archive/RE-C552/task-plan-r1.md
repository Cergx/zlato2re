<!-- re-plan {"cycle_id":"RE-C552","revision":1,"status":"active","type":"bounded native hero-step observation","global_milestone":"G3","baseline_iteration":2661,"review_baseline":2661,"N":1,"latest_review":"reviews/review-RE-C551.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C552_same_driver_retained_scene_positive_and_wrong_scene_pre_Space_refusal_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2662,"review_by_iteration":2662,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C552 r1/G3 — Bounded native hero-step observation

Both baselines 2661; N1 under hard max 10. Only iteration 2662 and at most
one disposable session in this operator turn are already authorized.
The session is conditional and may go unused. C551 was superseded with
zero starts, sessions and reports, no carry-over and no reporter. C550
is already acknowledged; do not redispatch.

## Outcome and acceptance

Observe one native step by the same controlled hero after a verified
`slot1` load and confirmed combat entry. `slot1` picker ACCEPT is not a
load verdict. Require the loaded scene and managed hero, then one
released Space, the AP bar and the same hero's flags 66→2114. Neither
the AP bar nor the flags prove a hero turn or turn pass.

At most one direct click on unambiguously clear ground in a fresh
frame, with hero identity, occupancy, edge and landmark checks intact.
Require settled displacement of that same hero against stationary
landmarks; a click or camera motion alone is not a step. Keep AP
before/after separate and report numeric values or spend only where
the digits are reliably legible. Retain the frames and result.

## Required work and checkpoints

1. Verify and bind the specialist result, verify the transition, align
   the sole STATE NEXT at 2661 and activate. Recheck live mode, STOP,
   owner and accounting with `/loop` off. Durably begin 2662 before
   any substantive work.
2. Copy `runs/iteration2661-c550/drive.py` into a new run. Restore
   `game_landmarks` for the actual `scene_frame` call, using the C548
   helper and pins as references. Add only the minimal capture/input
   substitution seam for offline execution; no change to default
   launch behavior or live gates. Retain C550's decoupled ground
   evaluation without weakening actor, occupancy or clearance checks.
3. Before launch, drive the same driver foreground-free on saved
   frames from its load-confirmation stage through ground selection
   and writing its step result. Use retained observations as inputs,
   not predetermined verdicts. Separately feed a wrong-scene frame
   and require scene refusal with zero Space emitted. A direct `delta`
   check does not exercise the caller. Offline evidence does not
   establish a native step. Require both controls and exact-build
   preflight for the corrected copy before using the session.
4. If the live unattended, ownership, foreground, physical-idle
   and geometry gates also pass, use the sole disposable session to
   exercise the acceptance path. If any gate refuses or the driver
   crashes, stop; preserve the first failing stage, last safe frame
   if available, and traceback on exception. Verify saves, checked
   settings, scoped HKCU and owned exit; record any cleanup unknown.
5. Finish 2662 by its observed outcome, then require review and one
   verified C552 reporter with fresh parent-clock `recorded_utc`.
   Acknowledge it before administrative pause; no further RE in
   this turn, including if native acceptance was not reached.

## Boundaries

Only the copied driver and its bounded verification. No companion
action, attack, turn pass, retry, relaunch, `/loop`, port change or
protected-root write. Use only `runtime/disposable/work` as writable
runtime. Preserve mode, STOP, ownership, roles and factual history.
No new playable/admitted or PORT_ONLY behavior, native/port parity or
measured optimization is claimed. G3/G4 stay PARTIAL; RL_24/P55/Diary
stay parked; `project_complete:false`. No user action is required;
`UA-C023-ATTACH` remains optional.

Latest review: `reviews/review-RE-C551.md`.
Sources: `runs/c551-c552/assignment.md`, `reviews/review-RE-C550.md`,
`evidence/product-iteration-2661.json`, `evidence/product-iteration-2660.json`.
