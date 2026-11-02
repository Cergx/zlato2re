<!-- re-reports {"cycle_id":"RE-C129","revision":1,"review_baseline":1570,"N":3} -->

# Active autonomous RE iteration reports

C129 r1/G2/N3 (unsupported predicate-operand/tag-8 hold-outs via small-tag dispatch to D_Say), baseline 1570, review baseline 1570; counted 0/10, interval 0/3, next 1571/review by 1574, hard 10. r1 inputs of C128 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C128/task-plan-r1.md`, both reports `reviews/archive/RE-C128/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C128/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C128-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1569 COMPLETED, 1570 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C128 CLOSED PARTIAL finalr1 at 2/10, acceptance_met:false (1569 tag-15 selector scope with negative-contract guard, suite 748 OK; 1570 tag provenance with honest unverified-query caveat, suite 748 OK; eight ceiling starts unused).
Review: reviews/review-RE-C128-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C128/.
Recovery: `reviews/transitions/RE-C128-r1-to-RE-C129.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C128-r1-to-RE-C129.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1570 preserving 1569-1570/1411/history/lessons/all accounting, activates, then ONE verified existing @task C128 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1571. No reviewer activation/dispatch.
C127 CLOSED PARTIAL finalr1 at 2/10 preserved; C126 CLOSED PARTIAL finalr1 at 3/10 preserved; C125 CLOSED PARTIAL finalr2 at 4/10 preserved; C124 CLOSED PARTIAL finalr5 at 9/10 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1571, "iteration_id": "Iteration1571", "cycle_id": "RE-C129", "started_utc": "2026-11-02T20:19:58.474085+00:00"} -->

<!-- re-report {"iteration": 1571, "iteration_id": "Iteration1571", "cycle_id": "RE-C129", "outcome": "completed", "body_sha256": "ba4e8971c91965f30bfa06eb0904be7940dab8e938a43b3dc812e0d0b7dec84d"} -->
# Iteration1571 — RE-C129 r1 (call operands in predicates)

Intended: bind the unsupported predicate-operand hold-outs that are decidable
from packaging, or record the exact reason they stay refused.

Actual (product change + tests):
- operand census: predicate operands that are not name/number/predicate are
  tag 15 (217), tag 21 (24), tag 6 (11), **tag 48 (8)**, tag 8 (1).
- the tag-48 class is a **command call used as a comparison operand**: six rows in
  `l11.p522_desperados` compare `RS_GetPersonParameterI("Hero","REPUTATION")`
  inline; two rows in `l4_2.p312_near_vine_guardian` carry command id 0 and stay
  refused; the single tag-8 operand (`l1_2.p402_sister_of_mercy_leader`, node
  459) also stays refused.
- product: `_operand_value` resolves 23 (state name), 24 (number), 15 (second
  child) and 48 (call); only `RS_GetPersonParameterI` may be an inline call, any
  other id raises `unsupported predicate call <id>`. The person-parameter rule is
  now one shared helper (`_person_parameter_value`), so the tag-50 arm and the
  operand path cannot drift.
- packaged effect: desperados now evaluates — page **10001**, replies
  (10003, 10004, 10006).
- measured corpus: with full inputs 334 -> **335** graphs / 832 -> **833** pages
  and unsupported 19 -> 18; with person parameters only 290 -> **291** / 829 ->
  **830**; without them the counts stay 252/730 and the reputation hold-out moves
  57 -> 58 (the desperados row changed class). Those pins were updated with the
  cause recorded.
- verification: 62 targeted tests OK, full suite **752 OK** (was 748); floors
  36->39 and 22->23.

Next (1572): the remaining tag-8 / tag-21 / tag-6 operand classes, each needing
its own evidence; none of them is guessed here.
<!-- /re-report -->
