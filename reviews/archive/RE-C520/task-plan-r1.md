<!-- re-plan {"cycle_id":"RE-C520","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2645,"review_baseline":2645,"N":1,"latest_review":"reviews/review-RE-C519.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"next_iteration":2646,"review_by_iteration":2646,"reporter_required":true} -->
# RE-C520 r1/G3 — Prepare a reproducible native combat scene

Both baselines 2645; N1; sole authorized start and review deadline **2646**.
Authorization: `runs/c519-c520/assignment.md`. C519 stayed administrative
and was superseded with zero starts, reports, carry-over or own reporter.
C518 reporting is settled. Default independently verifies the specialist
execution and `reviews/transitions/RE-C519-to-RE-C520.json`, aligns STATE,
activates, passes live STOP/ownership/accounting gates, and runs
`python tools/re_workflow.py begin --iteration 2646` before preparation.
At most one disposable game session; no `/loop`.

## Outcome and acceptance

Produce a separate native test save that, when loaded in the same session,
reproduces the confirmed scene with the actual managed hero wearing the
needed item. Retain the live scene/hero and direct worn-item observations
before and after, provenance and SHA-256 of the test save, and proof the
original `slot1.sav` remained unchanged. This is a scene fixture, not a
strike, populated-row or combat-factor capture; no port or parity claim.

## Hard gates and one-session order

1. Use only `runtime/disposable/work`. Resolve the original source through
   the configured paths and protect it. Identify a disposable copy of
   `slot1.sav` by content; pin source/copy hashes and choose an unused,
   separate test slot. Require live focus/idle/STOP and process ownership
   gates before launch and throughout input; abort on operator activity or
   a lost gate. No second launch or retry.
2. Load the copy yourself in the game. Journal positive live scene and
   managed-hero confirmation independently of observer READY: resolve the
   actual client-proxy key (1 in C518 is a comparison, not a predicate).
   Menu selection or save contents alone do not prove the scene loaded.
3. Before any grant, verify **already-worn** equipment on that hero with the
   known container reader and/or a tooltip over a specific equipment slot.
   Record the exact reader/selector and item result or the slot, tooltip
   text/image and measured hover wait **greater than 3 s**. Tooltip silence
   at three seconds is not absence; neither save base UIDs nor a raw UID
   scan establish worn gear. If the required live state is unconfirmed,
   stop rather than guessing what is equipped.
4. If the confirmed gear does not meet the scene requirement, validate the
   built-in console against the local repository instruction and record its
   path. Grant **only** the needed item, then equip it through the ordinary
   game UI. Record every console command and resulting inventory/equipment;
   verify wear directly. If already suitable, make no grant and record that
   no console commands were used. No skill or invulnerability changes.
5. Use the normal in-game Save to the separate test slot, never slot1. Pin
   its path/slot and SHA-256. Load it back in the same session and confirm
   the scene, actual client-proxy hero and needed worn item live. Retain
   the scene journal, exact reader/slot proof, commands and resulting
   state, test-save hash, load-back confirmation, source/copy preservation
   hashes and owned-process cleanup.

No binary save editor, debugger, INT3, direct code/data writes or combat
probe. Memory observation is read-only; state changes use only authorized
normal game actions, console and Save. On the first required condition
that cannot be created or confirmed, record exactly which gate blocked
and stop the attempt; no relaunch or retry. A saved file without a live
load-back confirmation does not meet acceptance.

## Close and handoff

Report actual outcomes and limits, including failures, and close/review
at 2646. Activate RE-C521 r1/G3 as paused administrative: both baselines
2646, schema-only N1, zero authorized/counted starts and sessions, no
carry-over or own reporter. After activation dispatch and acknowledge
exactly one verified C520 reporter using the archived close inputs and
fresh parent-clock `recorded_utc`, then remain paused. No C518 redispatch,
C519/C521 reporter, second start or `/loop`. Keep mode, STOP, owner and
roles unchanged. G3/G4 remain PARTIAL; RL_24, P55 and Diary stay parked.
`UA-C023-ATTACH` stays optional; `project_complete:false`.
