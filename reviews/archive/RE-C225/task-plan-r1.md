<!-- re-plan {"cycle_id":"RE-C225","revision":1,"status":"active","type":"resumed Save contract recovery","global_milestone":"G5","baseline_iteration":1976,"review_baseline":1976,"N":2,"latest_review":"reviews/review-RE-C224-r2.md"} -->

# RE-C225 — Restore the recorded resumed/Save contract and re-green the terminal file

## Coherent outcome and budget

The terminal test file is green again at a recorded exact count/time, and the
`resumed` contract is coherent: either product `save()` sets `resumed=True`
with a recorded semantic justification and held consumer evidence, or the four
C224-flipped assertions at `tests/test_placed_terminal.py:521,1140,2726,3142`
revert to `assertFalse` with recorded evidence that save/checkpoint-info/
restart/refused-load must not set `resumed`. One semantic, one suite run, no
new behavior. This is a RED-contract repair, not C224 proof completion or
native scope.

G5, baseline/review1976; cycle0/10; N2 permits1977–1978, review by1978/before1979.
N is a maximum, not a quota; all failed/research/interrupted starts count; hard10.
Begin BEFORE substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the current product `save()`/`resume()`/`restart()` paths, the four
failing test bodies and `runs/iteration1975-c224/tests.log` as the failing
baseline. The failing arithmetic is established: C223 base201/201 with
assertFalse; HEAD198/202 after the r1 flips. Do not invent a new semantic
without reading the actual resume/load writers and restart's clearing write.

Concrete defect: `PlacedSession.save()` sets only `checkpoint_path`
(`replay/placed_session.py:1359`); `resumed=True` is written only on
resume/load/adopt paths and cleared by `restart()`; the four tests now assert
True where the C223 semantics were False.

## Dependent work/checkpoints

1. Decide the ONE semantic from the actual writers and held consumer evidence:
   which transitions must set, preserve or clear `resumed`, and why. Record the
   decision with exact file/line references in the iteration evidence.
2. Apply the coherent fix: revert the four assertions, or change product
   `save()` plus any dependent held-consumer adjustment. No other test
   expectation changes; no new schema, profile, declaration rewrite or feature.
3. Rerun the FULL `tests/test_placed_terminal.py` file foreground-free and
   record the exact count/time/result. A focused subset is not acceptance.

## Observable acceptance — all required for COMPLETED

1. The terminal file is fully green at a recorded exact count/time, or every
   remaining failure is a named red defect with its own executable diagnosis,
   not a "pre-existing" label without provenance.
2. The chosen `resumed` semantic is recorded with exact writer evidence and
   held consumer behavior; no test asserts against the product's actual
   writes without a recorded justification.
3. Product behavior outside the decided semantic is unchanged: ordinary
   Save/Load/Restart/checkpoint-info routes from C223/C224 keep their recorded
   held-consumer contracts.

## Boundaries and review

BACKGROUND ONLY; desktop terminally paused: no Tk/game/DXWnd/focus/input/capture/
native-memory/debugger/audio. Project-root writes only; no protected resource or
runtime mutation/copies/swaps/external deletion. No new save schema, companion
travel/AI, movement/go/route-exit, radius/fallback/landing exception, new level,
combat/commerce/equipment, native-world save or P72 access. No C215/C219/C220/
C223/C224 retrospective acceptance, proof-only interval or count/pin-only finalizer.

Rerun the entire terminal file once for this red-contract repair; this is the
exception, not a standing broad-suite habit. Optimization UNMEASURED absent a
like-for-like baseline. Review at N or achieved outcome, materially invalidated
scope, protected-file need or equivalent failures with no useful alternative;
local repairs/dependencies need no review. STOP/mode/pause/owner/roles unchanged;
operator alone clears STOP. No new driver/user gate.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C224-r2.md; C224 archived before C225.
