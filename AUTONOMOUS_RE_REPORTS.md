<!-- re-reports {"cycle_id":"RE-C128","revision":1,"review_baseline":1568,"N":3} -->

# Active autonomous RE iteration reports

C128 r1/G2/N3 (tag-15 comparison stored into a variable — tipograf item = now < time), baseline 1568, review baseline 1568; counted 0/10, interval 0/3, next 1569/review by 1571, hard 10. r1 inputs of C127 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C127/task-plan-r1.md`, both reports `reviews/archive/RE-C127/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C127/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C127-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1567 COMPLETED, 1568 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C127 CLOSED PARTIAL finalr1 at 2/10, acceptance_met:false (1567 timer reader with caller-supplied day-count arm and observing regression, suite 746 OK; 1568 packaged-surface pin with 49 nodes/12 members and one placed-reachable member, placement 22 OK, suite 747 OK; eight ceiling starts unused).
Review: reviews/review-RE-C127-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C127/.
Recovery: `reviews/transitions/RE-C127-r1-to-RE-C128.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C127-r1-to-RE-C128.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1568 preserving 1567-1568/1411/history/lessons/all accounting, activates, then ONE verified existing @task C127 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1569. No reviewer activation/dispatch.
C126 CLOSED PARTIAL finalr1 at 3/10 preserved; C125 CLOSED PARTIAL finalr2 at 4/10 preserved; C124 CLOSED PARTIAL finalr5 at 9/10 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1569, "iteration_id": "Iteration1569", "cycle_id": "RE-C128", "started_utc": "2026-11-02T19:59:42.799342+00:00"} -->

<!-- re-report {"iteration": 1569, "iteration_id": "Iteration1569", "cycle_id": "RE-C128", "outcome": "completed", "body_sha256": "096d307b80a98c180d1e4debc412637fac926f9dc941f012d10d32b1f8956b6c"} -->
# Iteration1569 — RE-C128 r1 (tag-15 selector, refused with reason)

Intended: bind tag 15 statically or keep it fail-closed with the exact reason.

Actual (static reads + one guard test, no behaviour change):
- the packaged tag-15 record (tipograf node **860**) carries only the operand
  links `0x10`/`0x14`; the store node **858** is `tag 50 {0x10: "item",
  0x14: node 860}` — there is **no comparator selector in the file**.
- natively the comparator is installed at `node+0x3C` as a **function pointer**:
  the constructor path shows `mov edi,[ebx+0x3C]; jmp edi`, and `FUN_1403A010`
  switches on `*(param_1+0x3C)`; its case bodies recurse into the children and
  return FPU flag words (below / equal / unordered), so the sense is fixed by
  which pointer the loader installed, not by anything the port can read from the
  package.
- prior evidence: iteration 1527 validated only the tag 10/11 sense and left tag
  15 unimplemented; C123 withdrew the earlier `0x1201BC7F` provenance claim.
  Implementing `a < b` here would be a guess no observation could check, so the
  port keeps failing closed.
- product: one **negative-contract** test
  (`TestTag15StaysRefused`) asserting the named refusal
  `unsupported tag-50 operation 23/15`, so a later refactor cannot silently turn
  an unverified tag into behaviour; floor 35 -> 36.
- verification: subset file 36 tests OK, full suite **748 OK** (was 747).

Next (1570): either trace the loader's pointer installation to bind the selector
(follows the constructor that writes +0x3C, which the direct-store scan did not
find), or close the cycle on the recorded refusal.
<!-- /re-report -->
