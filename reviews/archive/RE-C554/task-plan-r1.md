<!-- re-plan {"cycle_id":"RE-C554","revision":1,"status":"active","type":"bounded native actor-hover identification","global_milestone":"G3","baseline_iteration":2662,"review_baseline":2662,"N":1,"latest_review":"reviews/review-RE-C553.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C554_retained_C552_status_name_positive_and_nameless_refusal_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2663,"review_by_iteration":2663,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C554 r1/G3 — Bounded native actor-hover identification

Both baselines 2662; N1 under hard max 10. Only iteration 2663 and
at most one conditional disposable session in this operator turn are
already authorized. C553 was superseded with zero starts, sessions
and reports; no carry-over or reporter. C552 reporting is acknowledged.

## Outcome and acceptance

Determine whether the native game identifies a visible companion
under the cursor in combat. Require a fresh frame, a direct hover
with no click and a name other than `Cergx` attributable to the
companion, or another game cue that independently identifies that
companion at the hovered location. Sprite appearance, tint, a
generic cursor change or a leftover name alone is not identity.
After moving to verified clear ground, show that the old cue no
longer confirms the current target even if the UI retains it.
Retain the source frames, pointer positions and both verdicts.

## Required work and checkpoints

1. Verify and bind the specialist result, verify the transition,
   align sole STATE NEXT at 2662 and activate. Recheck mode, STOP,
   ownership and accounting; keep `/loop` off. Durably begin 2663
   before any substantive work.
2. Before launch, use the same status-line reader intended live on
   retained C552 frames: read `Cergx` on the post-step frame
   (`runs/iteration2662-c552/live/09-step-post.png`; a post-click
   capture, not a confirmed step) and refuse a separately labelled
   frame without a name. Save the input paths/hashes, status crops
   and verdicts. If either control fails, finish with no launch.
   The offline pair qualifies name reading, not live target identity.
3. Use the qualified C552 load/combat route, not its ground-click
   or step verifier. Require exact-build and live unattended,
   owned-foreground, physical-idle and fresh client-geometry gates.
   In the sole session, independently confirm the loaded disposable
   `slot1` copy and managed hero, then combat after one released Space
   (AP bar and the same hero's flags 66→2114, not a turn verdict).
4. Locate a visible companion in a fresh combat frame. If it moved
   before input, use a fresh frame or refuse; never reuse stale
   coordinates. Hover directly once with no click; pin a fresh
   result frame, cue and target position. If the companion has
   moved out of the hovered point or identity is ambiguous, record
   refusal rather than re-hover. Move only the cursor to clear
   ground and capture a fresh ground control; reject the former
   cue as proof of the current target. Report unresolved cues and
   any UI persistence rather than turning them into a positive.
5. On refusal or success, retain stages, frames and actual result;
   verify save census, checked settings, scoped HKCU restoration
   and owned exit. Finish 2663 with the observed outcome. Review
   at 1/1 and verify/acknowledge one C554 report, with fresh
   parent-clock `recorded_utc`, then enter administrative pause.

## Boundaries

No repeat of C552's hero step, no sprite threshold increase, in-world
clicks, attacks, turn passes, retries, relaunches, port changes or
`/loop`. The one session may go unused. A gate refusal or operator
activity stops runtime; preserve mode, STOP, ownership and roles.
No new playable/admitted or PORT_ONLY behavior, native/port parity
or measured optimization. G3/G4 stay PARTIAL; RL_24/P55/Diary stay
parked; `project_complete:false`. `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C553.md`.
Sources: `runs/c553-c554/assignment.md`, `reviews/review-RE-C552.md`,
`evidence/product-iteration-2662.json`.
