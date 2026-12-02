<!-- re-plan {"cycle_id":"RE-C496","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2633,"review_baseline":2633,"N":1,"latest_review":"reviews/review-RE-C495.md","execution_status":"bounded","authorized_starts":1} -->
# RE-C496 r1/G3 — One ack-bound slot0 session, up to three manual strikes

Both baselines 2633; N1, sole authorized start and review deadline **2634**.
No carry-over. C495 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2634 before substantive prep.
Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

Run one operator-authorized game session with two strictly ordered phases:

1. Phase A (pinned per-check observer, unchanged): log distinct
   `LOAD_ALLOWED` (manual load permitted) and `ATTACK_ALLOWED` (capture
   ready for the strike). Before the acknowledgement, do not evaluate
   READY as a window. Bind the operator acknowledgement to the session
   by a nonce written into the run directory; reject a mismatched
   acknowledgement. On acceptance, record `SCENE_SNAPSHOT` (world/table/
   bitmap pointers, full occupancy bitmap hex, rows 22/2 keys/flags/LIFE)
   and start the READY window only then. If READY is not reached in that
   window, record the first unconfirmed condition with its row and finish
   without attack: no READY means no strike.
2. Phase B only after Phase A READY, same live session: attach the already
   validated C490 observer binary (`runs/iteration2631-c490/Observe.exe`,
   pinned by its preflight SHA `f3e713120d29520a8d3b5abe5f9387a085144eea597c6c5170e6ee2aa48e637c`
   in `runs/iteration2631-c490/preflight.json`, re-verified before attach),
   wait for its own armed `ready.json`, and only then emit the strike
   signal. One manual strike by the operator, without ending the turn;
   capture the calculator inputs named by C490 (low/high, RNG state/return,
   factor, pre-add operands, event dwords) and compare the forecast with
   event[3]. If the captured invocation is a miss (no `DRAW_BEGIN`,
   null forecast), re-attach for the next attempt in the same live game
   session, up to three attempts total; stop immediately on the first
   capture whose forecast is non-null and whose event carries the `0x400`
   damage branch. No second launch, no fourth attempt.
3. Record every attempt's event, flags, draw presence and comparison
   separately; never merge attempts or predict from a miss. If all three
   miss, close partial with that fact. Cleanup: clear DRs with readback,
   verify `slot0.sav` SHA-256 unchanged and no owned process, then
   finish/review/report and remain paused. No gameplay, admission, parity
   or optimisation claim beyond the captured numbers.

## 2634 checkpoints

1. Before any game launch, qualify the Phase A observer on an isolated test
   process: distinct `LOAD_ALLOWED`/`ATTACK_ALLOWED` signals, nonce
   bind/accept/reject, `SCENE_SNAPSHOT` fields, one attributable row per
   READY check with short-read versus failed-read distinct and dependent
   skips marked, never passed. Refuse launch if any row cannot be qualified.
2. Run once from `runtime/disposable/work`. The operator loads the Quick
   Save manually; no synthetic input, no focus actions, no INT3, no game
   code/data writes, no driver change. Record the acknowledgement,
   snapshot and per-check rows until READY or the window ends; only on
   READY attach the C490 observer, wait for armed `ready.json`, and emit
   the strike signal for the manual strike. On a miss, re-attach in the
   same session for attempt two, then three at most, stopping at the first
   `DRAW_BEGIN` capture.
3. Retain artifacts, verify observer cleanup and the unchanged save digest,
   then finish and review at 2634 regardless of outcome. Close and report,
   then remain paused. One verified C496 reporter is required after the
   C496 close; C495 has no reporter.

## Boundaries

Exactly one game launch, at most three manual strikes in that one live
session. Explicitly forbidden: retry of the launch, a second launch, a
fourth attempt, synthetic input, INT3, game code/data writes, product
changes, `/loop`. Only the validated hardware-breakpoint observer path;
no INT3 patching at any point. All protected roots and the baseline remain
read-only; outputs stay under `runs/`. `UA-C023-ATTACH` stays optional and
unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. No new gameplay, native combat proof beyond the
captured events, native/port parity or measured optimization. Latest
review: `reviews/review-RE-C495.md`.
