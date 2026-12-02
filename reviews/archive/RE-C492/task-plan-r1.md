<!-- re-plan {"cycle_id":"RE-C492","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2631,"review_baseline":2631,"N":1,"latest_review":"reviews/review-RE-C491.md","execution_status":"bounded","authorized_starts":1} -->
# RE-C492 r1/G3 — One slot0 readiness diagnostic, no attack

Both baselines 2631; N1, sole authorized start and review deadline **2632**.
No carry-over. C491 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2632 before substantive prep.
Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

Determine why the C490 capture never recorded `READY`: log one individual
result for every existing readiness read/check, then stop at the first
unconfirmed condition. The checks are the ordered `ReadyActors` predicate
from `runs/iteration2631-c490/Observe.cs` plus arming stability: world
pointer at `0x14088dc4`, count at `+0x256c`, table/bitmap pointers, the two
bitmap flag bytes, source/target rows 22/2 with flag `0x14` bit 1, target
LIFE at `+0x14fc`, two-sample stability, and armed capture/readback state.
For each, retain actual value, expected predicate and address; record a
short Win32 read and a failed read as distinct outcomes; mark dependent
checks skipped, never passed, when a prerequisite fails.

Distinguish three facts: an observed request/read of slot0, confirmation of
the correct loaded scene, and capture `READY`. Do not label a load prompt
as a load attempt, or actor presence alone as the scene. Log an attempt
only from attributable runtime evidence or a clearly labeled operator
acknowledgement, and describe unknowns as unknowns. Stop immediately at
confirmed `READY` or at the bounded timeout; cite the first unconfirmed
condition with its actual log row and raw observation. Verify owned
teardown and the save SHA-256 afterwards. No retries.

## 2632 checkpoints

1. Before any game launch, qualify the diagnostic path on an isolated test
   process: prove the read/check schedule produces one attributable row per
   check, including short-read, failed-read and dependent-skip outcomes.
   Refuse launch if any row cannot be qualified.
2. Run once from `runtime/disposable/work`. Manual load only if needed to
   reach the load prompt; no attack, no input injection, no focus actions,
   no INT3, no game code/data writes, no driver change and no Procmon
   requirement. Record the per-check rows until `READY` or timeout.
3. Retain artifacts, verify observer cleanup and the unchanged save digest,
   then finish and review at 2632 regardless of outcome. Close and report,
   then remain paused.

## Boundaries

No product or implementation work, further target, second game run or
`/loop`. All protected roots and the baseline remain read-only; outputs
stay under `runs/`. `UA-C023-ATTACH` stays optional and unchanged. RL_24,
P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. No new gameplay, native combat proof, native/port
parity or measured optimization. Latest review: `reviews/review-RE-C491.md`.
