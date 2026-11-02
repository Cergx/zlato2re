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

<!-- re-start {"iteration": 1572, "iteration_id": "Iteration1572", "cycle_id": "RE-C129", "started_utc": "2026-11-02T20:42:11.124536+00:00"} -->

<!-- re-report {"iteration": 1572, "iteration_id": "Iteration1572", "cycle_id": "RE-C129", "outcome": "completed", "body_sha256": "e15189b773ee6628d01be606cfdc47ed23e24f998dcfcfe798af0daf60d17822"} -->
# Iteration1572 — RE-C129 r1 (tag-21 literal operand)

Intended: bind the remaining decidable operand classes or record why they stay
refused.

Actual (product change + tests):
- **tag 21** is a numeric literal: 37 packaged nodes (36 × 0.0, one × 1.0) across
  20 members, and pass1 maps tags 21 and 24 to the same 8-byte numeric record.
  24 of them appear as predicate operands.
- the evaluator now accepts tag 21 exactly like tag 24 in `_operand_value` and in
  the tag-15 second-child rule; non-finite values still fail closed.
- measured corpus effect: no sources 252/730 -> **256/736**; person parameters
  291/779 -> **295/785**; parameters + item counts + persons 332/830 ->
  **337/837**; with dialog enabled 335/833 -> **340/840**, and the outcome split
  is now page 340 / no-page 5 / **unsupported 13** (was 18). The corpus pins were
  updated with this cause recorded.
- still refused, each for a measured reason: tag 6 (11 operand sites) and tag 8
  (1 site) are two-child operators whose sense is not established, and two
  `near_vine_guardian` predicates carry a tag-48 with command id 0.
- verification: one new synthetic test, 63 targeted tests OK, full suite
  **753 OK** (was 752), floor 39 -> 40. `tests/test_dialogue_placement.py` parses
  (AST: one class, 24 methods, 888 lines) and runs 23 tests OK; the reported
  truncation is not reproducible.

Next (1573): tag 6 / tag 8 operator senses need their own evidence, or the cycle
closes on the two classes bound so far (inline call operands, tag-21 literals).
<!-- /re-report -->

<!-- re-start {"iteration": 1573, "iteration_id": "Iteration1573", "cycle_id": "RE-C129", "started_utc": "2026-11-02T20:56:55.209315+00:00"} -->

<!-- re-report {"iteration": 1573, "iteration_id": "Iteration1573", "cycle_id": "RE-C129", "outcome": "completed", "body_sha256": "3856c252e7186616cd2bd96da9cbc1ec3f1c9ee0f40eb096ce930bf5cef5d056"} -->
# Iteration1573 — RE-C129 r1 (less-than operator nodes)

Intended: bind the remaining decidable operand classes or record why they stay
refused.

Actual (static binding + product change + tests):
- `FUN_1403A010` cases **0x6** and **0x8** evaluate both children and return the
  FPU flag word of `first < second` (below bit 8, unordered bit 10, equal bit 14);
  the capture is `runs/iteration1144-c045-node-exec/query-console.log`. A boolean
  consumer (tag-2 AND / tag-0 OR) reads that word as nonzero, so the port now
  yields 1.0 / 0.0 and refuses an unordered comparison rather than guessing.
- the packaged sites: the tag-8 node `l1_2.p402_sister_of_mercy_leader` 463
  (`monkleader_povtor < 1.0`, child of an AND) and 11 tag-6 operands of the same
  shape.
- effect: that leader graph now answers the game's own result — page **5714**
  (replies 5724, 10813, 5725) at `monkleader_povtor = 0`, and `NoDialoguePage` at
  1 or 2 — instead of stopping at `unsupported predicate tag 8`.
- measured corpus (full inputs): page 340 unchanged, **no-page 5 -> 6**,
  **unsupported 13 -> 12**; the pins were updated with that cause.
- verification: one synthetic test, 64 targeted tests OK, full suite **754 OK**
  (was 753), floor 40 -> 41.
- still refused: two `near_vine_guardian` predicates whose tag-48 carries command
  id 0 (an id the registry does not define), and the tag-15 store from C128.

Interval now 3/3: review due at this boundary.
<!-- /re-report -->
