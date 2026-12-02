<!-- re-plan {"cycle_id":"RE-C502","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2636,"review_baseline":2636,"N":1,"latest_review":"reviews/review-RE-C501.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C502 r1/G3 — One attended factor capture, manual load and strike

Both baselines 2636; N1, sole authorized start and review deadline **2637**.
No carry-over. C501 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2637 before substantive prep
(including any preflight or launch prep). Recheck live STOP, pause, mode,
owner and accounting gates. No target-game launch before activation and
begin 2637. No `/loop`.

## Outcome and acceptance

Run one operator-authorized attended factor-capture session in the
disposable runtime only, per `runs/c501-c502/assignment.md`, exactly
like C496:

1. Observer reuse and preflight before any launch: reuse the verified
   C500 extended schedule and observer only after hash pinning
   (`runs/iteration2636-c500/c500.py` `65f25468…`,
   `runs/iteration2636-c500/Observe.cs` `5e906f17…`). Its preflight
   artifact must match: 16 factor-path rows in order (`FACTOR_CALL` +
   14 `F_*` + `FACTOR_RETURN`), max 4 slots, empty-resource row
   (`row_index=-1` / `range_mode=0x40`). Any new capture driver gets
   a synthetic-target preflight first. Refuse the launch on any miss.
2. One launch from `runtime/disposable/work`. The operator loads Quick
   Save manually. Signals: Phase A prints `LOAD_ALLOWED`; the operator
   loads and confirms Kotar. Only after the scene gate from memory AND
   Phase A READY may the driver emit `ATTACK_ALLOWED`; the operator
   then presses Space and one LMB on Kotar (no turn pass, no other
   input).
3. Phase B (extended 12+15-point schedule) must be attached and armed
   before `ATTACK_ALLOWED`. Factor forecast: compute the percentage
   from that same invocation's captured inputs and persist it BEFORE
   reading `FACTOR_RETURN`; no tuning toward 22. Single attempt; a
   miss is reported as a miss.
4. Capture constraints: hardware execution breakpoints only; no INT3,
   code/data writes or WriteProcessMemory; no product change; save
   hash unchanged; no retry; clean teardown with readback. Evidence
   `evidence/product-iteration-2637.json`. Close and report, then
   remain paused. One reporter only on genuine closure.

Acceptance: the same-invocation 12-point chain plus the 14
factor-internal samples, with the forecast computed from the captured
inputs equal to the observed `FACTOR_RETURN` — or an honest
documented miss/refusal. No gameplay, admission, parity or
optimisation claim beyond the captured numbers.

## 2637 checkpoints

1. After activation and durable begin 2637, and before any game launch,
   pin and preflight the observer on the synthetic target as above.
   Refuse launch on any miss.
2. Run once from `runtime/disposable/work` with the attended signals:
   `LOAD_ALLOWED`, manual operator load with Kotar confirmation, scene
   gate plus Phase A READY, then `ATTACK_ALLOWED` for the one manual
   Space+LMB strike. On any unconfirmed gate, finish without attack.
3. Retain artifacts, verify observer cleanup and the unchanged save
   digest, then finish and review at 2637 regardless of outcome. Close
   and report, then remain paused. One verified C502 reporter is
   required after the genuine C502 close; C501 has no reporter.

## Boundaries

Exactly one game launch, exactly one manual strike in that one live
session. Explicitly forbidden: a second launch, a second strike, turn
pass, any other input, retry of the launch, INT3, game code/data
writes, product changes, `/loop`. Only the validated
hardware-breakpoint observer path. All protected roots and the
baseline remain read-only; outputs stay under `runs/`.
`UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay
parked; G3/G4 remain PARTIAL, `project_complete:false`. No new gameplay,
native combat proof beyond the captured invocation, native/port parity
or measured optimization. Latest review: `reviews/review-RE-C501.md`.
