<!-- re-plan {"cycle_id":"RE-C528","revision":1,"status":"active","type":"bounded observer qualification and conditional runtime diagnostic","global_milestone":"G3","baseline_iteration":2649,"review_baseline":2649,"N":1,"latest_review":"reviews/review-RE-C527.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"full_offline_qualification_pass","planned_game_sessions":1,"next_iteration":2650,"review_by_iteration":2650,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C528 r1/G3 — Exact-build READY qualification and one conditional native diagnostic

Both baselines 2649; N1. **One authorized durable start, 2650, also the
review deadline. At most one unattended disposable game session, only
after full offline qualification.** No carry-over, retry or `/loop`.
Authorization: `runs/c527-c528/assignment.md`. C527 was superseded with zero
starts or sessions and no reporter; C526 reporting is settled.

## Outcome and acceptance

Qualify one retained x86 `Observe.exe` for actual game-mode READY and its
target-1 factor path. If fully qualified, use that same binary to determine
whether one hybrid Space press/release reaches the loaded game and whether
the game enters combat. Only on confirmed combat and factor READY, attempt
one ordinary inbound strike on the equipped hero; accept a populated-row
capture only when attacker, hero target, equipment handle, populated resource
row and term join in the same factor invocation. A passed offline gate is
not live READY; delivery is not combat; an attempted strike is not a capture.

## Before launch — inside the sole durable iteration

1. Default independently verifies and binds the strategist execution, verifies
   the transition, aligns STATE at 2649 and activates C528. Pass live STOP,
   mode, ownership, accounting and reporting gates. Durably begin 2650
   **before** substantive setup or qualification.
2. Use the isolated C526 observer and retained x86 fixture/preflight as a
   basis, not as passing evidence. Retain the final PE32/i386 `Observe.exe`
   and pin its full SHA-256 before qualification. The offline READY cases
   must call the same **stateful decision** as game mode, not merely the
   same sample reader; a fixture supplies inputs, never accept/refuse
   outcomes. Show the real boundary with fresh decision state per case:
   - Hero key 1, own occupancy bit set and legacy slots 22/2 empty:
     exactly two equal valid snapshots publish READY, not the first alone.
   - One valid snapshot alone does not publish READY.
   - Two distinct, independently valid snapshots do not publish READY.
   - A literal zero managed-proxy pointer refuses; proxy key zero is not
     a substitute.
   - Valid/refused/valid does not publish READY; the refusal clears
     consecutive-sample state.
   Record the reached values, first refusal and read failures per sample.
3. With the **same executable hash**, pass all six retained factor cases
   in `runs/iteration2649-c526/preflight.json`: full/empty 7→1 and 3→1
   with branch-appropriate terms and same-call return, wrong-context 3→1
   and wrong-pair 1→3 refusals. Preserve raw case logs and hash checks; the
   earlier-build PASS does not count. A failed, missing or ambiguous
   predicate ends qualification: **zero launches, no retry**.
4. Bind and predeclare separate delivery and normal-to-combat predicates,
   baseline, settle and strike windows and abort rules before launch.
   Reuse C524's load/wear route, not its `sign.json`/`target.txt` waits.
   Require observed action-specific game-side delivery (matched action
   handler or validated action-state change) and an independent combat-state
   transition corroborated by the paired UI. A Win32 insertion count, an
   initialized client configuration object or incidental UI change is not
   an acceptance sign. No launch with unresolved preconditions or without
   a bounded unattended path.

## At most one unattended session

1. Use only `runtime/disposable/work`, a content-identified copy of
   `slot1.sav` and verified owned processes. Record the original save SHA-256
   before staging; never change the source. Recheck the retained observer
   hash before the session. Use the known second-row load route; independently
   confirm scene, actual managed hero (expected key 1) and live worn gear.
   Require READY tied to that scene, hero and owned session, and a verified
   noncombat baseline before Space. No READY bypass or item manipulation.
2. With the operator away, verify idle/input ownership and foreground.
   Send exactly one hybrid `VK_SPACE` + scan `0x39` press/release pair;
   ensure the authorized release is not skipped after an inserted down
   even if sampling fails. Log ownership, event fields, insertion results,
   game-side delivery and combat indicators separately. Stop on the first
   failed or ambiguous predicate or user activity; no second Space.
3. No target action without confirmed delivery, combat and same-session
   factor READY. If all gates hold, allow one gated provocation on one live
   companion and observe at most one ordinary inbound strike on the hero
   within the declared window. Join attacker, actual hero target, equipment
   handle, populated row and term in one invocation. A miss, empty row,
   timeout, unrelated call or incomplete join is not acceptance. No
   repeated click, turn advance or second session.

## Close

Retain first-failure values/read errors and raw evidence in `runs/`;
after any session verify original save SHA-256 and owned observer/game/DXWnd
cleanup, even on refusal. No INT3, `WriteProcessMemory`, code/data writes,
cheats, changes to authoritative inputs or product changes. Use read-only
observation and hardware breakpoints only for instrumentation.

Finish 2650 and review by actual outcome and exact start/session counts.
Close C528, prepare and activate paused administrative C529 (both baselines
2650, schema-only N1, zero starts/sessions, no carry-over/own reporter);
verify and acknowledge one genuine C528 Russian report with a fresh
parent-clock `recorded_utc`, then stay paused. No C527 reporter or C526
redispatch. Keep mode, STOP, owner and roles unchanged. No new playable,
admitted or PORT_ONLY behavior, native/port parity or measured optimization.
G3/G4 stay PARTIAL; RL_24, P55 and Diary stay parked.
`UA-C023-ATTACH` stays optional; `project_complete:false`.
