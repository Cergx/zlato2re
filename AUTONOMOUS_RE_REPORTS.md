<!-- re-reports {"cycle_id":"RE-C144","revision":1,"review_baseline":1617,"N":3} -->

# Active autonomous RE iteration reports

C144 r1/G6/N3 (DARE short-stream slot-clear -- find the code that ends short streams early), baseline 1617, review baseline 1617; counted 0/10, interval 0/3, next 1618/review by 1621, hard 10. r1 inputs of C143 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C143/task-plan-r1.md`, all three reports `reviews/archive/RE-C143/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C143/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C143-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1615 COMPLETED, 1616 COMPLETED, 1617 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C143 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1615 names the -1 read with bytes and fixes the location defect — suite 790 OK; 1616 re-measures the corpus through the fix — 61/7 unchanged, no product change; 1617 joins finished-vs-aborted to the consumer — suite 790 OK; seven ceiling starts unused).
Review: reviews/review-RE-C143-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C143/.
Recovery: `reviews/transitions/RE-C143-r1-to-RE-C144.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C143-r1-to-RE-C144.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1617 preserving 1615-1617/1411/history/lessons/all accounting, activates, then ONE verified existing @task C143 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1618. No reviewer activation/dispatch.
C142 CLOSED COMPLETED finalr1 at 3/10 preserved; C141 CLOSED COMPLETED finalr2 preserved; C140 CLOSED COMPLETED finalr1 preserved; C139 CLOSED PARTIAL finalr1 preserved; C138 CLOSED COMPLETED finalr1 preserved; C137 CLOSED COMPLETED finalr1 preserved; C136 CLOSED COMPLETED finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr1 preserved; C113 CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL finalr1 preserved; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2 preserved; C109/C108/C107/C106/C105 PARTIAL preserved; C104 COMPLETED preserved; C103 PARTIAL preserved; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1618, "iteration_id": "Iteration1618", "cycle_id": "RE-C144", "started_utc": "2026-11-03T22:40:52.664073+00:00"} -->

<!-- re-report {"iteration": 1618, "iteration_id": "Iteration1618", "cycle_id": "RE-C144", "outcome": "completed", "body_sha256": "6bd882ed6ae6bbfca4174ea6f9f1481fe9a2f24f6d4d2eddc5e33a9f53ab076f"} -->
# Iteration1618 — RE-C144 r1 (the slot teardown located; the cursor demoted)

Intended: find the code that clears a stream slot.

Actual:
- **Static**: the clearing site is `0x100017C0–0x10001819` — a **teardown** routine. It calls
  vtable slot `+8` on the objects at `+0x1002F08C`, `+0x1002F094` and `+0x1002F090`, zeroes those
  fields, then `mov [esi+0x1002F030], 0` and `mov [esi+0x1002F034], 0`. That is exactly the slot
  `_DARE_StreamGetFilePosition@8` tests for emptiness, which is why a torn-down stream yields `-1`
  with error 5.
- **Measured, immediate polling** (0/5/10/20/40/80/160/320 ms):
  - `Canceler\vy_po_delu.ogg` — 0 at every sample, never nonzero (`-1` later);
  - `Ra_Town_Smith\a2.ogg` — **46508** at 0 ms, then **0** for every later sample;
  - `Canceler\togda_izvinite.ogg` — 88200 at 0 ms, **176400** from 5 ms on.
- So the file cursor is a decoder-internal quantity that can **reset or disappear**. The 61/7 split
  of 1613/1616 is a split of **cursor behaviour**, not of audibility, and the seven files are those
  that never report a stable position.

Consequence, applied honestly: the port's floor message said "expected to abort", which implied a
failure mode the data does not support. It now says **"expected not to report a stable position"**,
and the constant's docstring states what was measured instead of implying silence. No claim of
audible playback exists anywhere in this path.

Verification: suite **790 OK**, `--slice` unchanged, evaluator splits unchanged.
<!-- /re-report -->
