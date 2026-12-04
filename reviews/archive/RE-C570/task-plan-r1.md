<!-- re-plan {"cycle_id":"RE-C570","revision":1,"status":"active","type":"bounded native equipped-hero retaliation capture","global_milestone":"G3","baseline_iteration":2670,"review_baseline":2670,"N":1,"latest_review":"reviews/review-RE-C569.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C570_reverified_C566_build_fresh_slot1_pin_and_unattended_gates_pass","planned_game_sessions":1,"game_sessions_max":1,"stationary_hovers_max":1,"ordinary_shots_max":4,"friendly_turn_passes_max":1,"combat_reentries_max":1,"ilon_turns_max":1,"slot1_sha256":"52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b","next_iteration":2671,"review_by_iteration":2671,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false,"successor_execution_allowed":false} -->
# RE-C570 r1/G3 — Bounded native equipped-hero retaliation capture

Both baselines 2670; N1 under hard max 10. Only start 2671, at most
one conditional unattended disposable game session. Separate operator
grant, not carry-over. C569 had no starts, sessions or own reporter;
C568's result is acknowledged. No retry, relaunch or `/loop`.

## Outcome and acceptance

Capture at most one Ilon action. Accept only one ordinary native
retaliation call from live-identified Ilon (`Илон`) to the independently
confirmed equipped hero, joining the actual hero target, equipment handle,
populated resource string and actual consumed addend in that same call.
Retain call identity and the joined trace. An outbound shot, retained
wear names, another target, empty string, missing call or cross-call join
does not qualify and does not permit further provocation.

## Required work and checkpoints

1. Default verifies and binds the strategist bridge, verifies the dormant
   transition, aligns the sole STATE NEXT at high-water 2670, and activates
   C570 without C569 reporting or C568 redispatch. Recheck STOP, single
   ownership, mode, pause and workflow; durably begin only 2671 before
   substantive work. A pre-begin refusal means no start or launch.
2. Verify and preserve the original C566 build and its pins. In a fresh
   run directory bind C570/2671, current HEAD and actual OMP owner; pin and
   qualify the exact build to be launched. Apply the C568 review corrections
   to live wear, hero turn, friendliness, AP affordability and fresh motion/
   identity gates. Check the actual newly qualified path against retained
   controls, including fixed-dwell delayed match and bounded null/mismatch/
   drift refusals, disallowed input and single-call acceptance/refusals.
   Freeze logs before hashing. Offline controls are not live admission.
3. Before launch verify stable 120 s operator idle with the initialized
   live gate (not an old tick), no foreign game/DXWnd or unresolved ownership,
   and all other launch conditions. If a verified foreign game/DXWnd blocks
   this otherwise authorized unattended session, only the permanent
   graceful-close exception in `AUTONOMOUS_RE_USER_ACTIONS.md` applies:
   confirm each PID, executable path and absence of operator activity;
   close game and verify exit, then DXWnd and verify exit, and recheck census
   and idle. On a save prompt, failed close, ambiguity or activity, stop.
4. Use only `Saves/slot1.sav` under the configured authoritative game root,
   pinned to SHA-256 `52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b`.
   Verify the source and copy only into `runtime/disposable/work`, leaving
   the source immutable. Verify the destination pin before loading; do not
   substitute the C568 save or treat menu selection as a load verdict.
   Independently confirm the live slot load, separation from Ilon after
   combat entry, the hero's worn equipment and same-session observer READY,
   then the hero's turn and ordinary-shot AP affordability. Combat HUD or
   input delivery alone is not a turn verdict. Join the unique current Ilon
   Client record to its Server key and confirm the friendly relation.
5. Derive the point from fresh actor position/grid, camera and viewport.
   Move once and hold: one bounded stationary hover, with a dwell/deadline
   fixed before input. Poll the live under-cursor key immediately and across
   the dwell; no actor click before a current match to the same live Ilon
   and fresh validation of actor position/grid, camera/viewport, cursor and
   input gates. An initial null is not a pass; if it is still null at the
   verdict, or there is mismatch, ambiguity, movement or ownership/focus/
   idle failure, refuse. No click on a sprite/frame alone, no re-aim or
   second hover. Before any further shot recheck the same aim, hit key,
   turn, readiness, AP and relation; if another hover is needed, refuse.
6. Preserve C566's deadlines and caps: four delivered ordinary shots
   total, even if a delivered shot's outcome is unknown. Record the AP,
   hit/miss and relation from live signals; unknown does not establish a
   miss or continued friendliness. Cease all shooting on confirmed hostility.
   Only if AP is insufficient, Ilon remains confirmed friendly and the shot
   budget remains, allow one ordinary turn pass and at most one re-entry
   after confirmed peaceful mode in the same process, without resetting
   the cap. Requalify all pre-click gates without a second hover. When
   hostile, allow at most one Ilon action; yield the hero's turn once via
   normal input only if needed and that action has not already occurred.
7. End at the first refusal, deadline or the single-action verdict. Preserve
   the exact refusal or bounded outcome; no second run. Verify owned teardown,
   instrumentation restoration, immutable source save and work-copy/checked
   settings integrity (including scoped HKCU). Record elapsed time and
   available journal usage, or mark unavailable. Finish 2671 once at the
   observed outcome; close with one review and one verified C570 result,
   then pause with no successor execution.

## Boundaries

Observe STOP, stable 120 s idle, owned foreground and unattended gates
throughout; abort on operator activity. No save writes in game, equipment
changes, cheats, internal handler calls, request substitution, color search
or whole-screen scan. The graceful-close exception permits no force or
closure of other processes. No new playable/admitted or PORT_ONLY behavior,
general projection, parity or measured optimization claimed by this plan.
G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked; `project_complete:false`.
No operator action required; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C569.md`.
Reuse: `reviews/review-RE-C568.md`, `evidence/product-iteration-2670.json`,
`reviews/archive/RE-C566/task-plan-r1.md`, `evidence/product-iteration-2669.json`,
`runs/iteration2669-c566/`.
Authorization: `runs/c569-c570/assignment.md`.
