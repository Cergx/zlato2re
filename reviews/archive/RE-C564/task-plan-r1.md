<!-- re-plan {"cycle_id":"RE-C564","revision":1,"status":"active","type":"bounded native moving-actor hover","global_milestone":"G3","baseline_iteration":2667,"review_baseline":2667,"N":1,"latest_review":"reviews/review-RE-C563.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C564_exact_driver_peaceful_motion_replay_and_refusal_controls_pass_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"authorized_space_events":0,"next_iteration":2668,"review_by_iteration":2668,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C564 r1/G3 — Bounded native moving-actor hover

Both baselines 2667; N1, hard cycle max 10. Only start 2668, with at most
one conditional disposable game session and zero Space events. No budget
carried from C563. This is a one-off authorization, not `/loop` or a
successor start. Activation does not start the iteration or the game.

## Outcome and acceptance

In the loaded peaceful `slot1` scene, determine whether the driver can
discard a memory-derived hover point after Zemfira moves, then identify
the same native record with one cursor-only hover at a fresh point. A
pass requires two distinct recorded points, a stale-point refusal before
input, and a fresh same-record hit at the second point in the unchanged
post-motion snapshot. No movement in a full valid observation window is
a bounded observation, not acceptance. Refusal or incomplete observation
is not evidence that native peaceful picking fails.

## Checkpoints within 2668

1. **Enter and pin.** Verify the strategist bridge and transition, align
   factual STATE/NEXT, and activate C564 without a C563 reporter. Recheck
   STOP, pause, mode, primary ownership and workflow; durably begin only
   2668 before substantive driver preparation. Keep the C562 result and
   hover/ground frames pinned as an unchanged combat-scene control:
   `(658,528)` matched the same Client ID2 pointer and `(560,440)` read
   fresh null. Use `evidence/product-iteration-2667.json` for digests and
   provenance. Do not copy its pointer across sessions or replay its
   Space action as part of the C564 route.
2. **Qualify the actual driver offline before any launch.** Bind the
   exact entry path, dependencies and retained inputs to the launch
   preflight. Run the menu-to-peaceful-hover path with an offline input
   recorder and coherent snapshots. Count matching Client IDs before
   testing the CP1251 name `Земфира`; refuse a same-ID different-name
   twin, a wrong/missing name or row, and duplicate or missing Server
   key2. Retain the bounded pre-filter rows/counts and read failures so
   the identity verdict can be audited. Exercise separate changes to
   position, grid, camera, and viewport (including change without a
   different projected coordinate): each invalidates the old candidate.
   Prove the moved positive sends exactly one hover at the fresh point,
   never the stale point, with zero Space down/up, scene clicks or combat
   entry calls. Prove the stationary deadline and second pre-input drift
   send no hover, and that post-input drift or a null/wrong/replaced hit
   cannot publish acceptance or a second hover. Offline failure means no
   launch; no alternate live route.
3. **Observe in the sole conditional session.** Use the disposable
   `slot1` copy and independently confirm load and the peaceful scene.
   Use normal gated menu input only for load. Under the existing
   ownership, operator-away, idle and foreground gates, obtain a coherent
   baseline of Client/Server identities, position/grid, camera, client
   viewport and frame. Observe without scene input for up to 20 monotonic
   seconds from the qualified baseline. Record the actual elapsed time
   and sample count. Count actor movement only from the same record's
   coordinates, not camera/viewport drift alone.
4. **Consume once or refuse.** After movement, retain the old and new
   snapshots and computed client points with timestamps before input.
   Mark the old point invalid. Validate a distinct new point in bounds
   against fresh owned geometry and the same record and projection inputs
   immediately before the single direct hover; no pixel-derived
   correction. Verify cursor landing and read the native hover pointer
   afresh; join it to the exact same live Client record used to calculate
   the new point and the unique Server key. Preserve the post-hover
   snapshot and frame. If the record, position, grid, camera or viewport
   changes again through verification, record refusal; no re-aim or
   second hover. On timeout without motion, record `no_movement_observed`
   and send no hover. On lost gates, unreadable/incoherent samples or an
   unsafe point, record the first refusal, not a no-movement result.
5. **Close once.** Verify zero Space, actor clicks and attacks; preserve
   artifacts, save/settings checks, applicable scoped HKCU verification
   and cleanup of owned processes. Finish 2668 at the observed outcome
   and review at N1. Do not retry, relaunch, or begin a successor.

## Boundaries

No Space (including key-up), in-world clicks, attacks, handler calls,
request substitution, color search, whole-screen scan, repeat launch,
or `/loop`. Read-only game observation; no process writes. No change to
product behavior, general projection or parity claim. G3/G4 stay PARTIAL;
RL_24/P55/Diary stay parked; `project_complete:false`. No new user action;
`UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C563.md`.
Authorization: `runs/c563-c564/assignment.md`.
