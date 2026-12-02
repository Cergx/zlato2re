<!-- re-plan {"cycle_id":"RE-C530","revision":1,"status":"active","type":"bounded attended native capture","global_milestone":"G3","baseline_iteration":2650,"review_baseline":2650,"N":1,"latest_review":"reviews/review-RE-C529.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"pinned_c528_observer_and_live_workflow_gates","planned_game_sessions":1,"next_iteration":2651,"review_by_iteration":2651,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C530 r1/G3 — One attended slot1 return-strike capture

Both baselines 2650; N1. **2651 is the sole durable start and review deadline.
At most one attended disposable slot1-copy session; no retry or `/loop`.**
Authorization: `runs/c529-c530/assignment.md`. C529 was superseded with zero
starts or sessions, no carry-over and no C529 reporter. C528 reporting is settled.

## Outcome and acceptance

Observe at most one ordinary inbound return strike on the equipped managed
hero in the original game. Accept only if the same invocation binds the
attacker, actual hero target, equipment handle, populated resource row and
computed term. Wear tooltips are not a handle/row join; neither READY nor
confirmed combat alone is a strike capture. No product integration is in scope.

## Preconditions and one session

1. Default independently verifies and binds the strategist execution, verifies
   the transition, aligns STATE at 2650 and activates C530 without a C529
   reporter. Pass live STOP, mode, ownership, accounting and reporting gates.
   Durably begin 2651 before substantive setup.
2. Before launch, re-hash the retained PE32/i386
   `runs/iteration2650-c528/Observe.exe`: SHA-256
   `eeafbd702c0e44bce1157943859f254245985295285c7d745f611a6fe998d386`.
   Reuse C528's five shared READY controls and six target-1 synthetic factor
   preflights for this exact build. No rebuild or observer game-mode change.
   Predeclare bounded observation windows, refusal conditions and separate
   visual and game-state combat indicators. A missing pin or failed
   prerequisite means no launch.
3. Use only `runtime/disposable/work`, a content-identified copy of
   `slot1.sav` and verified owned processes. Record the source save digest
   before staging. Default loads the copy itself via the known second-row
   route within the live foreground/input gates; do not inject while the
   operator is using the desktop. Independently confirm the scene, actual
   managed hero (expected key 1), live worn gear and the unchanged observer's
   live READY for this same scene, hero and session. Record the noncombat
   baseline and a pre-Space screenshot. No READY bypass or item manipulation.
4. Only then record a distinct, session-bound `SPACE_ALLOWED` signal and
   hand control to the operator for **one manual Space**. No scripted Space
   or combat click. Default decides combat entry from paired pre/post
   screenshots and corroborating game-state reads. Operator confirmation,
   input events, actor movement or HUD imagery without agreeing game state
   do not suffice. Retain the observed manual action and the combat verdict
   separately; do not infer delivery from input telemetry alone. If entry
   is unconfirmed or ambiguous, stop before any provocation.
5. Only with confirmed combat and same-session factor READY, Default suggests
   exactly one provocation action, and only if needed one turn-pass moment.
   The operator performs these manually; the harness only observes. Retain
   at most one ordinary inbound return strike within the declared window.
   Stop on that strike even if the row is empty; if it is missing, unjoined
   or empty, record the actual outcome and first failed predicate. No further
   action, strike attempt or session. Do not reuse the C528 scripted combat branch.

## Close

Keep raw screenshots, game-state reads, signal and trace provenance under
`runs/`. Verify the original save SHA-256 and owned observer/game/DXWnd
cleanup after any session, successful or not. Use read-only game observation
and hardware breakpoints only; no INT3, `WriteProcessMemory`, target code/data
writes, cheats or changes to protected inputs. Keep mode, STOP, owner and
role mappings unchanged.

Finish 2651 with exact start/session counts and the actual outcome. Review
once; the expected successor is paused administrative C531 (zero starts,
sessions, carry-over or own reporter). After the verified close and successor
activation, dispatch and acknowledge exactly one genuine C530 Russian result
using a fresh parent-clock `recorded_utc`, then stay paused. No retry.

No new playable/admitted or PORT_ONLY behavior, product change, native/port
parity or measured optimization. G3/G4 stay PARTIAL; RL_24, P55 and Diary
stay parked. `UA-C023-ATTACH` remains optional; `project_complete:false`.
