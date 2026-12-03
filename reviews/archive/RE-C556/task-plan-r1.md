<!-- re-plan {"cycle_id":"RE-C556","revision":1,"status":"active","type":"bounded native actor-hover identification","global_milestone":"G3","baseline_iteration":2663,"review_baseline":2663,"N":1,"latest_review":"reviews/review-RE-C555.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C556_same_driver_two_positions_absent_ambiguous_offline_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2664,"review_by_iteration":2664,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C556 r1/G3 — Bounded native actor-hover identification

Both baselines 2663; N1 under hard max 10. Only iteration 2664 and
at most one conditional disposable game session in the current operator
turn are already authorized. No carry-over, retry, relaunch or `/loop`.

## Outcome and acceptance

Correct the C554 hover path once: find one eligible companion candidate
on a fresh client frame using the visible playfield, excluding HUD,
minimap and scroll edges. Do not bind search to the C552 formation
rectangle or substitute a new formation-specific crop. C554 confirmed
`slot1` load and combat entry, but refused before hover because that
rectangle excluded most of the stable visible blouse. Mask color is a
location cue, not proof of identity.

Acceptance requires both offline qualification through the actual driver
and a native no-click hover with the correct legible companion name
followed by verified disappearance of that name on clear ground.

## Required work and checkpoints

1. Default verifies/binds the bridge, verifies and activates the
   transition, and aligns sole STATE NEXT at 2663. C555 owes no result;
   the C554 result is already acknowledged. Re-read mode, STOP, ownership
   and accounting. Durably begin only 2664 before correction or
   qualification.
2. Run the actual changed driver offline on retained C552
   `runs/iteration2662-c552/live/08-step-pre.png` and C554
   `runs/iteration2663-c554/live/10-hover-pre.png`: both must select one
   point on the visible candidate in its respective placement. On aligned
   no-target and multiple-indistinguishable-candidate controls it must
   refuse before gameplay pointer delivery. Retain the source frames,
   points and refusal verdicts. The retained C552 `Cergx` line is a
   wrong-identity control, not a companion positive. Neither a pixel
   count nor arbitrary new text proves a name. If qualification,
   exact-build preflight or a live unattended gate fails, do not launch.
3. In the sole session, reuse the independent loaded-scene/managed-hero
   check for disposable `slot1` and the confirmed combat-entry gate after
   one released Space (no turn claim). Reconfirm owned foreground and
   client geometry; select the candidate on a fresh frame, then directly
   hover without a click. Capture the actual delivered pointer position
   and a fresh frame: the same target must be under the cursor. Retain
   the status line and transcribe the actual legible name, tied to the
   intended companion rather than inferred from blouse color. `Cergx`,
   another wrong name, stale text, missing or unreadable text all fail.
   Then move once onto visibly free ground and retain a fresh frame
   showing that the name is gone; a stale name or a merely different
   status strip does not pass.
4. Preserve frames, status crops, delivery/cleanup records and the
   first refusal if any. Verify save census, checked settings, scoped
   HKCU and owned exit. Finish 2664 at its observed outcome, review at
   N1 or an earlier material/safety stop, and verify and acknowledge
   one C556 result after closure. Then enter administrative pause; unused
   session authorization expires and there is no successor RE.

## Boundaries

Stop safely on physical activity, lost ownership, foreground/geometry
mismatch, unresolved target or failed observation; no in-session retry.
Only existing `slot1` menu navigation is permitted to click; no scene or
actor clicks, attacks, step, turn pass, second Space, restart or second
session. Do not change saves, mode, STOP, ownership or roles. Authoritative
and legacy roots remain read-only; game runtime only under
`runtime/disposable/work`.

This is native harness evidence, not new playable/admitted or PORT_ONLY
behavior, native/port parity or measured optimization. G3/G4 stay
PARTIAL; RL_24/P55/Diary stay parked; `project_complete:false`.
No user action required; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C555.md`.
Sources: `runs/c555-c556/assignment.md`, `reviews/review-RE-C554.md`,
`evidence/product-iteration-2662.json`, `evidence/product-iteration-2663.json`.
