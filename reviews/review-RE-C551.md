# RE-C551 r1/G3 review — superseded before iteration

**Decision: `close_superseded` → RE-C552 r1/G3.** C551 was an administrative accounting handoff, not an experiment. Both baselines were 2661, with schema-only N1. Zero starts, sessions and canonical reports; no iteration range, carry-over or C551 reporter. Final plan and REPORTS are archived byte-for-byte. The C550 result is acknowledged; no redispatch.

## Retained behavior and bottleneck

C550 closed blocked at 1/1; its canonical iteration 2661 outcome was `failed`. The sole disposable session reached slot1 picker ACCEPT and delivered three menu clicks, then `drive.py:524` raised `NameError` for `game_landmarks` in `scene_frame`. No confirmed load, hero, Space, combat, step or numeric AP; the picker did not establish load. The retained-scene control called `delta` directly and bypassed the failed driver stage even though exact-build preflight passed. C548 separately confirmed same-hero combat entry on `slot1` after one released Space (AP bar and hero flags 66→2114); its companion mask refused before ground evaluation or a click. Neither is evidence of a step, a hero turn, or numeric AP spend. The bottleneck is driver branch coverage, not a measured performance problem or a game refusal.

## Bounded successor

One already-authorized start, 2662 (both baselines 2661, N1), and at most one disposable session in this turn. Copy C550's driver into a new run; restore the `game_landmarks` path used by `scene_frame` and add only the substitution needed at capture/input boundaries. Leave the unshimmed launch behavior unchanged. Before launch, the same driver must pass a foreground-free retained-frame control from load confirmation through ground selection and a written step result; separately a wrong-scene frame must hit the scene refusal and send no Space. A direct `delta` call, injected verdict or written fixture result does not qualify. Offline results do not prove live movement. Require exact-build and normal live ownership, STOP, foreground, physical-idle and geometry gates.

In the one session, independently confirm `slot1` and the managed hero, then confirm combat entry after one released Space. Send at most one click on clear, fresh ground; accept only displacement of that same hero against stationary landmarks. Record numeric AP separately, only when reliably legible. No companion action, attack, turn pass, retry, relaunch, port change or `/loop`. On a crash retain the stage and traceback, verify saves/settings and owned teardown, and pause without repeating. Close at review, verify and acknowledge one C552 result with fresh parent-clock `recorded_utc`, then stay administratively paused.

No new playable/admitted or PORT_ONLY behavior, native/port parity or measured optimization. G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked; `project_complete:false`. No user action is required; `UA-C023-ATTACH` remains optional.

Sources: `runs/c551-c552/assignment.md`, `reviews/review-RE-C550.md`, `evidence/product-iteration-2661.json`, `runs/iteration2661-c550/live/console-crash.txt`, `reviews/review-RE-C549.md`.
