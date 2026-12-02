<!-- re-plan {"cycle_id":"RE-C494","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2632,"review_baseline":2632,"N":1,"latest_review":"reviews/review-RE-C493.md","execution_status":"bounded","authorized_starts":1} -->
# RE-C494 r1/G3 — One ack-bound slot0 session, at most one manual strike

Both baselines 2632; N1, sole authorized start and review deadline **2633**.
No carry-over. C493 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2633 before substantive prep.
Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

Run one operator-authorized game session with two strictly ordered phases:

1. Phase A (new per-check observer): log distinct `LOAD_ALLOWED` (manual
   load permitted) and `ATTACK_ALLOWED` (capture ready for the strike).
   Before the acknowledgement, do not evaluate READY as a window. Bind the
   operator acknowledgement to the session by a nonce written into the run
   directory; reject a mismatched acknowledgement. On acceptance, record
   `SCENE_SNAPSHOT` (world/table/bitmap pointers, full occupancy bitmap
   hex, rows 22/2 keys/flags/LIFE) and start the READY window only then.
   If READY is not reached in that window, record the first unconfirmed
   condition with its row and finish without attack.
2. Phase B only after Phase A READY, same live session: attach the already
   validated C490 observer binary (`runs/iteration2631-c490/Observe.exe`,
   pinned by its preflight SHA `f3e713120d29520a8d3b5abe5f9387a085144eea597c6c5170e6ee2aa48e637c`
   in `runs/iteration2631-c490/preflight.json`, re-verified before attach),
   wait for its own armed `ready.json`, and only then emit the single
   attack signal. One manual strike by the operator, without ending the
   turn; capture the calculator inputs named by C490 (low/high, RNG
   state/return, factor, pre-add operands, event dwords) and compare the
   forecast with event[3]. No second strike, no re-arm beyond that schedule.
3. Cleanup: clear DRs with readback, verify `slot0.sav` SHA-256 unchanged
   and no owned process, then finish/review/report and remain paused. No
   gameplay, admission, parity or optimisation claim beyond the captured
   numbers.

## 2633 checkpoints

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
   the single attack signal for the one manual strike.
3. Retain artifacts, verify observer cleanup and the unchanged save digest,
   then finish and review at 2633 regardless of outcome. Close and report,
   then remain paused. One verified C494 reporter is required after the
   C494 close; C493 has no reporter.

## Boundaries

Exactly one game launch. Explicitly forbidden: retry, a second launch,
synthetic input, INT3, game code/data writes, product changes, `/loop`.
Only the validated hardware-breakpoint observer path; no INT3 patching at
any point. All protected roots and the baseline remain read-only; outputs
stay under `runs/`. `UA-C023-ATTACH` stays optional and unchanged. RL_24,
P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. No new gameplay, native combat proof beyond the
captured event, native/port parity or measured optimization. Latest
review: `reviews/review-RE-C493.md`.
