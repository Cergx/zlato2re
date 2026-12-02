<!-- re-plan {"cycle_id":"RE-C504","revision":1,"status":"active","type":"bounded static observation","global_milestone":"G3","baseline_iteration":2637,"review_baseline":2637,"N":1,"latest_review":"reviews/review-RE-C503.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C504 r1/G3 — One no-game iteration: C502 path uniqueness test plus capture-means repair

Both baselines 2637; N1, sole authorized start and review deadline **2638**.
No carry-over. C503 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2638 before substantive work
(including the static test and any synthetic preflight). Recheck live
STOP, pause, mode, owner and accounting gates. No target-game launch at
all in C504 — synthetic test processes only. No `/loop`.

## Outcome and acceptance

Run one operator-authorized no-game-launch iteration, per
`runs/c503-c504/assignment.md`, in two parts:

1. Static uniqueness test, from retained C502/C496 artifacts only
   (`evidence/product-iteration-2637.json`, `runs/iteration2637-c502/`,
   `runs/iteration2634-c496/phaseb1/`, `evidence/product-iteration-2634.json`):
   test whether the saved C502 path from `DRAW_RETURN`=7 to
   `FACTOR_ROUND` f32 5.46 uniquely yields the 22% coefficient given the
   recorded conditions (a=15, b=20, u3=u4=l=-1, row3=0, mask 0x40, key 2,
   draw/round pair). Compare against C496 (draw=6 → f32 4.68). State
   explicitly that no direct `FACTOR_RETURN` exists in the C502 record.
   Report a uniqueness verdict with arithmetic.
2. Repair only the capture means: the schedule must not stall on the
   empty-row branch. After `F_ROW3`, branch on the row pointer (`EAX==0`
   skips the term chain), and arm `FACTOR_RETURN` on an independent
   hardware slot at `FACTOR_CALL` so it is obtained even if the interior
   chain stalls. Preflight synthetically on two paths — row3=0
   (`F_TERM3` really skipped, `FACTOR_RETURN` obtained) and non-empty
   (`F_TERM3` executes, `FACTOR_RETURN` obtained) — plus the existing
   flat/early controls; max 4 slots; no target-game launch.

Capture constraints: hardware execution breakpoints only on the
synthetic target; no INT3, code/data writes or WriteProcessMemory; no
product change; save hash untouched; single start. Evidence
`evidence/product-iteration-2638.json`. Close and review at 2638, one
reporter only on genuine closure, then remain paused.

Acceptance: an explicit uniqueness verdict with arithmetic for the C502
path versus C496 (including the no-direct-`FACTOR_RETURN` statement),
plus a branch-aware schedule whose both-branches synthetic preflight and
flat/early controls all pass with `FACTOR_RETURN` obtained on each path —
or an honest documented miss/refusal. No gameplay, admission, parity or
optimisation claim beyond the retained numbers and the preflight.

## 2638 checkpoints

1. After activation and durable begin 2638, run the static uniqueness
   test from the retained artifacts only and record the verdict with
   arithmetic.
2. Repair the schedule as above and preflight it synthetically on both
   row paths plus the flat/early controls, max 4 slots, with no
   target-game launch. Refuse any launch-shaped step on any miss.
3. Retain artifacts, then finish and review at 2638 regardless of
   outcome. Close and report, then remain paused. One verified C504
   reporter is required after the genuine C504 close; C503 has no
   reporter. After closure the successor is a paused administrative
   handoff with both baselines 2638, zero starts, no reporter and no
   carry-over.

## Boundaries

No target-game launch, no debugger attach to any game process, no game
input, no second start, no retry of the start, no INT3, no game
code/data writes, no product changes, no `/loop`. Synthetic test
processes only, and only for the two-path plus flat/early preflight.
All protected roots and the baseline remain read-only; outputs stay
under `runs/`. `UA-C023-ATTACH` stays optional and unchanged. RL_24, P55
and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.
No new gameplay, native combat proof beyond the retained invocations,
native/port parity or measured optimization. Latest review:
`reviews/review-RE-C503.md`.
