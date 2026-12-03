<!-- re-plan {"cycle_id":"RE-C548","revision":1,"status":"active","type":"bounded native hero-control observation","global_milestone":"G3","baseline_iteration":2659,"review_baseline":2659,"N":1,"latest_review":"reviews/review-RE-C547.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C546_retained_route_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2660,"review_by_iteration":2660,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"relaunch_allowed":false} -->
# RE-C548 r1/G3 — Bounded native hero-control observation

Both baselines 2659; N1 under hard max 10; sole authorized start and
review deadline **2660**, at most one disposable session in the
current bounded turn. The operator has already granted both in
`runs/c547-c548/assignment.md`; no new authorization or carry-over.

## Outcome and acceptance

In the loaded native `slot1` scene, prove one step by the same managed
hero relative to fixed scene landmarks after one ground click. Record
numeric AP before and after only if both are readable for that hero;
otherwise record numeric AP as unmeasured, not inferred from strip pixels.
Only after a proven step, hover once over a companion located on a fresh
frame without clicking. Record the native cue that identifies that
specific actor, or record identity unconfirmed. Keep an unexecuted
branch distinct from an observed negative result.

## Single-pass checkpoints

1. **Entry and reuse.** Verify and bind the strategist bridge, verify
   `reviews/transitions/RE-C547-to-RE-C548.json`, align STATE and
   activate C548 (`reporting:null`). No C547 reporter or C546 redispatch.
   Check live STOP, owner, mode and accounting; durably
   `begin --iteration 2660` before substantive work. Reuse the retained
   C546 preparation in `runs/iteration2659-c546/` without repeating it
   or rewriting its artifacts. Qualify the exact C548 build and the
   branches it will use against retained inputs, pin artifacts and
   retain its launch self-check. Predeclare action/settle and handoff
   bounds before launch. If preflight fails, no launch.
2. **Foreground gate.** Require the verified owned disposable game,
   window and fresh client geometry, foreground and physical idle.
   If normal activation is not confirmed, send no automated input or
   capture. Ask once for the operator to activate that same owned
   window in the existing session and step away; ask for no gameplay.
   Hand the desktop back to automation only after fresh matching
   HWND/PID, foreground, client geometry, and the unchanged unattended
   idle gate pass. No latch clearing, suppression or bypass. On refusal,
   timeout, unrelated activity or failed revalidation, stop without
   input; no second activation request, game launch or session.
3. **Load and qualify entry.** Use the C546 route and fresh geometry:
   confirm selection and load of the disposable copy of `slot1`
   independently, including live identity of the actual managed hero,
   not a menu preview or presumed slot key. Keep in-game panels closed.
   Issue one Space with confirmed release. Require the C544 combat AP
   bar and the same hero's 66→2114 transition before a ground click.
   Both are entry conditions, not proof of a hero turn, turn pass,
   step, or numeric AP.
4. **One step then one hover.** On a fresh frame, select clear ground
   away from actors, UI and edges; if no unambiguous point, stop. Retain
   the before frame and click once. Use the paired settled after frame
   to show the same hero has moved relative to stationary scene
   landmarks in the direction of the clicked ground, ruling out camera
   motion, cursor motion and idle animation. Report AP readings
   separately if readable; C546's relative sprite motion and strip
   difference are diagnostic only. Withhold hover unless the step is
   proven. Then locate the companion on a fresh owned frame and hover
   once, without clicking; retain the before/after and the actor-bound
   in-game cue if present. A template match, generic highlight or
   tooltip/portrait pixel delta is not identification by itself.
5. **Preserve and close.** Snapshot and compare the save census and
   `slot1` source/work/backup, checked game/DXWnd settings and scoped
   HKCU; verify any restoration and owned game/DXWnd exit. Retain
   actual evidence or the first refusal and last safe sample. Finish
   2660 by its actual outcome, review and close C548 with no carry-over,
   verify and acknowledge exactly one C548 result, then pause.

## Boundaries and sources

Stop on an unmet gate; preserve mode, STOP, ownership and roles. Only
`runtime/disposable/work` is executable/writable game runtime.
No retry, relaunch, `/loop`, second Space, attack, turn pass, actor
click, save write, port change or successor RE in this turn. No new
playable/admitted or PORT_ONLY behavior, native/port parity or measured
optimization is claimed. G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked;
`project_complete:false`. No user action unless the same-session
foreground fallback is triggered; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C547.md`. Retained admission route:
`reviews/review-RE-C544.md`; retained preparation/refusal:
`reviews/review-RE-C546.md`, `evidence/product-iteration-2659.json`.
