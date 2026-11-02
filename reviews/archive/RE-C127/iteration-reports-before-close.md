<!-- re-reports {"cycle_id":"RE-C127","revision":1,"review_baseline":1566,"N":3} -->

# Active autonomous RE iteration reports

C127 r1/G2/N3 (svet_tipmoney_time_now call-result target — tipograf timer), baseline 1566, review baseline 1566; counted 0/10, interval 0/3, next 1567/review by 1569, hard 10. r1 inputs of C126 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C126/task-plan-r1.md`, all three reports `reviews/archive/RE-C126/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C126/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C126-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1564 COMPLETED, 1565 COMPLETED, 1566 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C126 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1564 random reader with caller-seed arm and observing regression, suite 741 OK; 1565 full-corpus consumer join with pinned l8.p633_totalizgmur 16950 and l5_male2 2671 plus tipograf residual on svet_tipmoney_time_now, placement 20 OK, suite 742 OK; 1566 viewer seed contract with 16950 plus refusal pinned, viewer 7 OK, suite 743 OK; seven ceiling starts unused).
Review: reviews/review-RE-C126-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C126/.
Recovery: `reviews/transitions/RE-C126-r1-to-RE-C127.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C126-r1-to-RE-C127.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1566 preserving 1564-1566/1411/history/lessons/all accounting, activates, then ONE verified existing @task C126 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1567. No reviewer activation/dispatch.
C125 CLOSED PARTIAL finalr2 at 4/10 preserved; C124 CLOSED PARTIAL finalr5 at 9/10 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1567, "iteration_id": "Iteration1567", "cycle_id": "RE-C127", "started_utc": "2026-11-02T19:31:06.439003+00:00"} -->

<!-- re-report {"iteration": 1567, "iteration_id": "Iteration1567", "cycle_id": "RE-C127", "outcome": "completed", "body_sha256": "d27a51645f0f097a1032e26388d59744af0c52c6177e3a68e900a7aaabf4afdc"} -->
# Iteration1567 — RE-C127 r1 (days-from-beginning reader)

Intended: bind the `svet_tipmoney_time_now` call-result target with handler
addresses, packaged anchors, and a port join, or record the exact reason it is
unobservable.

Actual (static RE + product change + tests):
- the target is `RS_GetDaysFromBeginningI` **0x06000002** -> handler **0x14040DE8**:
  no arguments (gate 0x14038C6C with -1, failure 0.0 from 0x14091420); it reads
  the clock object `[0x14088E14]` through vtable **+0x18** with a stack out-param
  and calls **0x1405B140**, returning the day count as a double. Siblings
  `RS_GetDayOrNight` 0x06000000 and `RS_GetCurrentTimeOfDayI` 0x06000001 stay out
  of scope.
- packaged anchors: `l1_2.p396_tipograf_leader.d396.age.cs` nodes **466**
  (`svet_tipmoney_time`) and **855** (`svet_tipmoney_time_now`), both with no
  arguments.
- product: the evaluator writes a caller-supplied `days_from_beginning` (refusing
  with `no clock source for the day count` otherwise); `placed_dialogue_page` and
  `open_placed_dialogue` forward it. The count is clock/session state, so it is an
  input, not a save field — the save carries `svet_tipmoney_time`, not the day
  counter.
- observing: the tipograf graph clears node 855 once the count is supplied and
  then stops on a **different** named limit: node 858 stores `item` from a tag-15
  comparison (`svet_tipmoney_time_now` vs `svet_tipmoney_time`) ->
  `unsupported tag-50 operation 23/15`. That limit is out of this cycle.
- verification: 56 targeted tests OK, full suite **746 OK** (was 743), floors
  33->35 and 20->21.

Next (1568): the `item = (a < b)` tag-15 store is the measured successor blocker;
within this cycle it can be verified as out of scope, or the cycle can close on
the bound timer target.
<!-- /re-report -->

<!-- re-start {"iteration": 1568, "iteration_id": "Iteration1568", "cycle_id": "RE-C127", "started_utc": "2026-11-02T19:42:09.874655+00:00"} -->

<!-- re-report {"iteration": 1568, "iteration_id": "Iteration1568", "cycle_id": "RE-C127", "outcome": "completed", "body_sha256": "81ab1ee1d485dbfec467522f76247a55ae13fb6033d2e307522dd6b8aefce638"} -->
# Iteration1568 — RE-C127 r1 (day-count surface verification)

Intended: verify the 1567 day-count arm against the packaged surface and the
placed corpus, and pin what it actually moves.

Actual:
- `RS_GetDaysFromBeginningI` 0x06000002 occurs in **49** call nodes across **12**
  members; the largest are `l9_2_1.p450_sailor_leader` (12), then
  `l10.p543_anarchists_agent`, `l7_nap\inter_slut1`, `l8_3.p497_gmur_mechanic_team_leader` (5 each).
- exactly **one** of those members is reachable from a placed entry — the tipograf
  leader — so supplying the clock moves exactly one corpus row, from
  `no clock source for the day count` to `unsupported tag-50 operation 23/15`.
- product: one census test pinning 49/12 and the single placed-reachable member,
  so a repack or constructor change is visible; floor 21 -> 22.
- verification: placement file 22 tests OK, full suite **747 OK** (was 746).

The cycle's own target (`svet_tipmoney_time_now`) is bound; the measured next
blocker is the tag-15 comparison stored into a variable, which is out of this
cycle's scope. Interval now 2/3; one more start reaches the review boundary.
<!-- /re-report -->
