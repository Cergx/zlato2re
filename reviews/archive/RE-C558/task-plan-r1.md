<!-- re-plan {"cycle_id":"RE-C558","revision":1,"status":"active","type":"bounded background native actor picking investigation","global_milestone":"G3","baseline_iteration":2664,"review_baseline":2664,"N":1,"latest_review":"reviews/review-RE-C557.md","execution_status":"bounded","background_only":true,"operator_session_authorization_required":true,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"next_iteration":2665,"review_by_iteration":2665,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C558 r1/G3 — Resolve native actor picking from game state

Both baselines 2664. The operator authorized one background start, 2665
(N1, hard max 10), zero game sessions, no carry-over and no `/loop`.
C557 was superseded without a start or reporter; C556 reporting is settled.
This plan does not authorize any future session or further RE start.

## Outcome and acceptance

Produce one evidence-backed chain for `slot1`: live Zemfira record/key →
current client actor position → camera and viewport → client-space hover
point → key read by the native cursor-target consumer. Label every link
`confirmed in the original` or `hypothesis`, citing exact-build code or
retained original captures and their limits. An actor row, a port formula,
a projected point or displayed text alone does not establish a native pick.

Check projection against an independent retained native point or pick
with matching actor, scene, camera/viewport and sample time. Give predicted
and observed client coordinates or key, the coordinate convention, and
the residual or match. If the retained inputs or reference are incomplete,
name the first missing value (field and owning producer/reader) and specify
one future no-click live control; retain a partial verdict rather than
fitting unmatched frames. Separately report whether original, mouse-free
bindings/commands can select an actor or attack and under what conditions.

## Required work and checkpoints

1. Default verifies the strategist bridge and transition, aligns STATE
   without advancing Iteration, and activates C558 (no C557 reporter).
   Recheck STOP, ownership, pause and workflow gates; durably begin only
   2665 before substantive work.
2. Reuse C520/C528 native `slot1` identity (Zemfira key 2 in those sessions;
   distinguish hero key 1 and companion key 3). Pin the original build and
   retained samples. Bind actor identity through the live record/client
   proxy and the actual position reader: units, origin and current versus
   saved or desired position. Trace the native camera and viewport owners,
   transform, clipping and coordinate space used by the cursor path. Follow
   the real picking-result producer to the actual hovered-key consumer;
   distinguish no hit, stale key and a different actor. Do not equate
   viewport geometry with desktop or screenshot geometry.
3. Perform the retained-data comparison above or document the first missing
   value. Specify one deferred control: in a separately authorized `slot1`
   session, sample the actor position and camera/viewport together, then
   observe the native key at the predicted hover point and at clear ground
   in the same scene. Expected: the same Zemfira key only at the predicted
   point; stale or different keys fail. No click, attack, handler call or
   state write. Do not run this control in C558.
4. Separately trace shipped binding/resource or command registration through
   original dispatch to the selection/attack consumer. Separate party or
   portrait focus, target selection and attack; note mode gates and any
   cursor dependency. Give a source-bounded negative or `unproven` if the
   route cannot be bound; do not infer absence from a port or one failed key.
5. Finish 2665 at its observed outcome and review at N1. Report the actual
   limits and zero sessions. No second start, retry, relaunch or `/loop`.

## Boundaries

Background only: no game/DXWnd launch, attach, desktop capture, focus or
input, internal-handler invocation, request substitution or game-state
mutation. No color locator, full-screen scan or unverified port formula.
No gameplay implementation, new admission, PORT_ONLY behavior, native/port
parity or measured optimization. G3/G4 stay PARTIAL; RL_24/P55/Diary stay
parked; `project_complete:false`. No operator action now; `UA-C023-ATTACH`
stays optional.

Latest review: `reviews/review-RE-C557.md`.
Sources: `runs/c557-c558/assignment.md`, `evidence/product-iteration-2646.json`,
`evidence/product-iteration-2650.json`, `evidence/product-iteration-2664.json`.
