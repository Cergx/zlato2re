<!-- re-plan {"cycle_id":"RE-C546","revision":1,"status":"active","type":"bounded native hero-control observation","global_milestone":"G3","baseline_iteration":2658,"review_baseline":2658,"N":1,"latest_review":"reviews/review-RE-C545.md","execution_status":"paused","operator_session_authorization_required":true,"authorized_starts":0,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":1,"next_iteration":2659,"review_by_iteration":2659,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C546 r1/G3 — Bounded native hero-control observation

Both baselines 2658, schema-only N1 under hard max 10. Only iteration
2659 is planned, covering preparation plus at most one unattended
disposable game session. No start, preparation or session is currently
authorized. Schema `active`, administrative activation and a computed
`execute` or next ID are not authorization. Wait for explicit operator
session authorization; then pass the live STATE, STOP, ownership and
workflow gates and record the single durable start before substantive work.

## Outcome and acceptance

Show whether one ground click moves the managed hero and changes that
hero's current AP after the proven C544 entry route. Only after a
confirmed step, identify one companion by a specific native hover cue.
Keep the entry, ground-step and hover verdicts separate:

1. Reuse the qualified C544 exact-build, disposable `slot1` copy and
   fresh same-window load route. Independently confirm the loaded scene
   and managed hero, not just row selection. Open no in-game panel.
   Send one Space with guaranteed, verified release. Wait for both the
   AP bar and C544's same-hero flags 66→2114. Neither is proof of a
   hero turn or turn pass; if either is missing, stop before a world click.
2. From a fresh owned frame, pick one nearby ground point clearly free
   of actors and obstacles and away from screen edges. No fixed
   coordinate or guessed point. Record that frame, the selected point,
   managed hero position and current hero AP before input. A visible
   ruler or changed pixels are not an AP value. If any prerequisite
   cannot be established, stop without clicking.
3. Send one direct left ground click. Record a settled post-click
   frame and matching hero-position and AP observations. Require both
   hero displacement in the world and an AP change; distinguish
   displacement from cursor motion, camera motion and idle animation.
   Input insertion alone is not delivery. If either delta is absent
   or ambiguous, retain the evidence and stop without hover or retry.
4. On a fresh frame after a confirmed step, select one companion seen
   in that frame. Hover once without clicking or reusing a fixed point;
   record which game cue ties the hover target to that actor and the
   actor's identity. If the cue does not bind the actor, record
   unconfirmed; do not retarget.

## Boundaries and close

Keep the unattended foreground, physical-idle and fresh-geometry gates
for the owned window. Stop on gate loss or operator activity. No actor
clicks, attacks, turn pass, second Space, exploratory input, relaunch,
replacement session or `/loop`. The one ground click excludes the
qualified load-menu inputs. Original and legacy inputs are read-only;
use only `runtime/disposable/work`. Compare the save census and checked
settings against preimages, verify scoped HKCU restoration and owned
teardown. Keep before/after frames, readings, input counts, the first
refusal if any and cleanup evidence under `runs/`.

Finish and review the sole started iteration at 2659 even if blocked
before launch; after closure acknowledge one C546 result and stay paused.
No carry-over. C545 has no reporter; C544's result is already acknowledged.
This plan adds no playable/admitted or PORT_ONLY behavior, native/port
parity or measured optimization. G3/G4 stay PARTIAL; RL_24/P55/Diary
stay parked; `project_complete:false`. Preserve mode, STOP, owner and
roles. `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C545.md`. Entry route and review limits:
`reviews/review-RE-C544.md`; `evidence/product-iteration-2658.json`.
