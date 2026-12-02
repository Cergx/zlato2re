<!-- re-plan {"cycle_id":"RE-C506","revision":1,"status":"active","type":"bounded static observation","global_milestone":"G3","baseline_iteration":2638,"review_baseline":2638,"N":1,"latest_review":"reviews/review-RE-C505.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C506 r1/G3 — One no-game iteration: retarget-ready observer plus synthetic preflight

Both baselines 2638; N1, sole authorized start and review deadline **2639**.
No carry-over. C505 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2639 before substantive work
(including any synthetic preflight). Recheck live STOP, pause, mode,
owner and accounting gates. No target-game launch at all in C506 —
synthetic test processes only. No `/loop`.

## Outcome and acceptance

Run one operator-authorized no-game-launch iteration, per
`runs/c505-c506/assignment.md`: prepare the C504 observer for a
different target and preflight it synthetically.

1. Retarget-ready observer, on the C504 basis (C500 baseline stays
   untouched): stop assuming Server key 1 and the literal target key 2.
   `CALL_CALC` records source/target and caller actor keys;
   `FACTOR_CALL` records frame `-0xc` (target) and `-8` (source) and
   requires `[ctx+0x14] == target`; the factor-internal chain uses that
   captured target key, never the literal 2. Support a wildcard target
   mode (any valid target != source) plus an explicit-key mode. Keep the
   C504 means: `FACTOR_RETURN` on the independent slot armed at
   `FACTOR_CALL`, the branch-aware `F_ROW3` split on EAX, max 4 slots.
2. Synthetic preflight, both row branches, with a target key different
   from 2 (e.g. 7) and source 22: `full` (non-empty row, the term chain
   executes) and `empty` (row3=0, the term chain is genuinely skipped),
   with `FACTOR_RETURN` obtained on the independent slot in both and max
   4 slots. Add a negative control where the frame target key and
   `[ctx+0x14]` disagree, which the observer must refuse. Retain the
   flat/early controls. No target-game launch.
3. Legacy lead only, not proof: `L0.p744_oficer1` at tile (267,86) near
   Kotar and a second instance at (275,92). Assert neither key 1 nor a
   coefficient; the actual target key is bound at capture time.

Capture constraints: hardware execution breakpoints only on the
synthetic target; no INT3, code/data writes or WriteProcessMemory; no
product change; save hash untouched; single start. Evidence
`evidence/product-iteration-2639.json`. Close and review at 2639, one
reporter only on genuine closure, then remain paused.

Acceptance: a retarget-ready observer whose synthetic preflight passes
on both branches with a non-2 target (`FACTOR_RETURN` obtained on the
independent slot in both, max 4 slots), whose ctx-mismatch control
refuses, and whose flat/early controls pass — or an honest documented
miss/refusal. No gameplay, admission, parity or optimisation claim
beyond the preflight.

## 2639 checkpoints

1. After activation and durable begin 2639, rework the observer as above
   and record how the actual target key binds at `CALL_CALC`/
   `FACTOR_CALL`.
2. Preflight it synthetically on both row paths with a non-2 target plus
   the ctx-mismatch refusal control and the flat/early controls, max 4
   slots, with no target-game launch. Refuse any launch-shaped step on
   any miss.
3. Retain artifacts, then finish and review at 2639 regardless of
   outcome. Close and report, then remain paused. One verified C506
   reporter is required after the genuine C506 close; C505 has no
   reporter. After closure the successor is a paused administrative
   handoff with both baselines 2639, zero starts, no reporter and no
   carry-over.

## Boundaries

No target-game launch, no debugger attach to any game process, no game
input, no second start, no retry of the start, no INT3, no game
code/data writes, no product changes, no `/loop`. Synthetic test
processes only, and only for the two-branch plus ctx-mismatch and
flat/early preflight. All protected roots and the baseline remain
read-only; outputs stay under `runs/`. `UA-C023-ATTACH` stays optional
and unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. No new gameplay, native combat proof beyond
the retained invocations, native/port parity or measured optimization.
Latest review: `reviews/review-RE-C505.md`.

## Plan note for a future attended session (not scheduled)

When the operator later approaches a guard in an attended session, the
target is confirmed only after the approach and BEFORE `ATTACK_ALLOWED`:
scene gate plus READY, a read-only enumeration of alive person rows
(key/flags/LIFE/row pointer) in the loaded scene, and the operator's
visual confirmation of the intended guard. The actual key is bound only
at `CALL_CALC`; no position-to-key mapping is recovered — never
substitute the legacy tile for the bound key. This capture is not
scheduled here and no launch is authorized.
