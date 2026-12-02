<!-- re-plan {"cycle_id":"RE-C508","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2639,"review_baseline":2639,"N":1,"latest_review":"reviews/review-RE-C507.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C508 r1/G3 — One attended guard capture with the C506 observer

Both baselines 2639; N1, sole authorized start and review deadline **2640**.
No carry-over. C507 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2640 before substantive prep
(including any preflight, separation proof or launch prep). Recheck live
STOP, pause, mode, owner and accounting gates. No target-game launch
before activation and begin 2640. No `/loop`.

## Outcome and acceptance

Run one operator-authorized attended guard-capture session in the
disposable runtime only, per `runs/c507-c508/assignment.md`, reusing the
slot0 copy and the C506 observer:

1. Pre-launch gate, both parts mandatory: (a) a fresh synthetic
   preflight of the C506 observer with a non-2 target on both branches
   (full/empty), explicit-key/wrong-key and ctx-mismatch controls, max
   4 slots; (b) an explicit static separation proof: source-scene
   readiness (actors 22,2, Phase A gate) is distinct from
   attack-target confirmation; the call target is bound
   key-agnostically at `CALL_CALC`/`FACTOR_CALL`; readiness checks
   stay enabled. If either fails, no launch.
2. One launch from `runtime/disposable/work`. Phase A prints
   `LOAD_ALLOWED`; the operator loads Quick Save manually, approaches
   the first guard at legacy tile (267,86) out of combat and confirms
   the guard is in front. After the approach, re-check scene +
   readiness + enumerate alive targets; then a separate
   `ATTACK_ALLOWED`. The operator then presses Space and one LMB on
   the guard (no turn pass, no other input).
3. Bind the actual target key to the call; compute the target's
   percentage from that invocation's captured inputs and persist it
   BEFORE reading `FACTOR_RETURN` of the same call; no tuning.
   Contrast classification: target key 2 (Kotar) or an unconfirmed
   target => NOT counted as a contrast; a candidate from the
   post-approach alive-target list with key != 22 counts only if the
   key is bound and the forecast comparison is honest.
4. Capture constraints: hardware execution breakpoints only; no INT3,
   code/data writes or WriteProcessMemory; no product change; save
   hash unchanged; one attempt, no retry without new authorization;
   clean teardown with readback. Legacy tile (267,86) is an approach
   marker only; no key-1 or different-coefficient assumption. Evidence
   `evidence/product-iteration-2640.json`. Close and report, then
   remain paused. One reporter only on genuine closure.

Acceptance: both pre-launch gates pass and the one live session binds
the actual guard key with the forecast persisted before same-call
`FACTOR_RETURN` — or an honest documented refusal/miss. No gameplay,
admission, parity or optimisation claim beyond the captured numbers.

## 2640 checkpoints

1. After activation and durable begin 2640, and before any game launch,
   run the fresh synthetic preflight and write the static separation
   proof as above. Refuse launch unless both pass.
2. Run once from `runtime/disposable/work` with the attended signals:
   `LOAD_ALLOWED`, manual operator load, out-of-combat approach to
   the first guard with the guard confirmed in front, scene/readiness/
   alive-target re-check, then separate `ATTACK_ALLOWED` for the one
   manual Space+LMB strike. On any unconfirmed gate, finish without
   attack.
3. Retain artifacts, verify observer cleanup and the unchanged save
   digest, then finish and review at 2640 regardless of outcome. Close
   and report, then remain paused. One verified C508 reporter is
   required after the genuine C508 close; C507 has no reporter.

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
or measured optimization. Latest review: `reviews/review-RE-C507.md`.
