<!-- re-reports {"cycle_id":"RE-C136","revision":1,"review_baseline":1591,"N":3} -->

# Active autonomous RE iteration reports

C136 r1/G2/N3 (reply-side unmodelled command arm joined), baseline 1591, review baseline 1591; counted 0/10, interval 0/3, next 1592/review by 1595, hard 10. r1 inputs of C135 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C135/task-plan-r1.md`, all three reports `reviews/archive/RE-C135/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C135/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C135-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1589 COMPLETED, 1590 COMPLETED, 1591 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C135 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1589 pinned the named reply re-entry without Tk focus with its real close outcome, suite 768 OK; 1590 measured the corpus with the name-first diagnostics and the trade-panel effect, 261/328/17/1, suite 771 OK; 1591 added the script-created-variable creation rule with five-graph proof, 263/334/9/1, placed 352 zero refusals, suite 773 OK; seven ceiling starts unused).
Review: reviews/review-RE-C135-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C135/.
Recovery: `reviews/transitions/RE-C135-r1-to-RE-C136.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C135-r1-to-RE-C136.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1591 preserving 1589-1591/1411/history/lessons/all accounting, activates, then ONE verified existing @task C135 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1592. No reviewer activation/dispatch.
C134 CLOSED COMPLETED finalr1 at 3/10 preserved; C133 CLOSED COMPLETED finalr1 at 3/10 preserved; C132 CLOSED COMPLETED finalr1 at 3/10 preserved; C131 CLOSED PARTIAL finalr1 at 3/10 preserved; C130 CLOSED COMPLETED finalr1 at 3/10 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1592, "iteration_id": "Iteration1592", "cycle_id": "RE-C136", "started_utc": "2026-11-03T08:14:14.700084+00:00"} -->

<!-- re-report {"iteration": 1592, "iteration_id": "Iteration1592", "cycle_id": "RE-C136", "outcome": "completed", "body_sha256": "08f60bf22c434b15199eb2639c3e7a69f8b686ff76273cccf8dca536444015d2"} -->
# Iteration1592 — RE-C136 r1 (`RS_SetPersonParameterI` joined)

Intended: bind and model one reply-side unmodelled command, with the handler verified
from the binary rather than assumed.

Actual (verified handler + measured shapes + product arm + tests):
- handler confirmed at **0x140409D4**: the gate is `push -1; push 0; push 3; push 3` into
  `0x14038C6C` (a failed gate returns the double at `0x140913F8` = 0.0), and the success
  path compares the parameter name against the same literal table the reader uses
  (`0x140917C8` and neighbours) and writes through the person manager.
- the packaged shapes decide the model: 234 calls — 223 `(string, string, NAME-variable)`,
  7 `(string, string, number)`, 2 `(string, string, tag-15)`, 2 `(string, string, tag-14)`.
  The third argument is an **operand**, so a first version that read it as a number was
  wrong and was corrected.
- the arm writes into the same caller-supplied table `RS_GetPersonParameterI` reads, so a
  later read in the same run sees the new value; a non-`Hero` owner still refuses, an
  unknown parameter name writes nothing (matching the native name-table fall-through), and
  the effect is recorded in `policy_commands`.
- effect: reply re-entries 263/334/**9**/1 → **266 further pages / 334 closes / 6 refusals
  / 1 no-page**; the placed corpus stays 352 pages with zero refusals; `--slice` unchanged.
- residual: `RS_SetTribesRelation` ×3, `RS_AddTime` ×1, non-numeric item counts ×2.
- verification: two new tests (write-then-read seeing 100.0 through an equality branch;
  unknown name writes nothing), the corpus pin updated with the reason, the diagnostics
  test retargeted to the still-unmodelled command, suite **775 OK** (was 773).
<!-- /re-report -->

<!-- re-start {"iteration": 1593, "iteration_id": "Iteration1593", "cycle_id": "RE-C136", "started_utc": "2026-11-03T09:10:56.781405+00:00"} -->

<!-- re-report {"iteration": 1593, "iteration_id": "Iteration1593", "cycle_id": "RE-C136", "outcome": "completed", "body_sha256": "6351029aef6a84621909d913157e7b4c4e32c7a9eb4f6d693b8492dd3d51cda4"} -->
# Iteration1593 — RE-C136 r1 (tribes relation, AddTime and item amounts)

Intended: bind the two remaining unmodelled reply-side commands.

Actual (binary evidence + arms + measurement):
- `RS_SetTribesRelation` 0x03000002 (handler 0x14040078): the gate pushes three arguments
  and the packaged calls pass three strings, but the body then reads three **globals**
  (0x14089740, 0x14089748, 0x14089750) instead of its arguments, resolves two ids and a
  value and calls 0x140162B0 — and every path returns the constant at **0x14091388 = 0.0**.
  The relation table is native state the port does not model, so the request is recorded
  and 0.0 returned.
- `RS_AddTime` 0x06000003 (handler 0x14040F34): the gate pushes **zero** while the packaged
  calls pass two numeric arguments, so the gate always fails and the handler returns
  **0x14091448 = 0.0**. A zero-argument call would take the unmodelled success path and is
  refused rather than guessed.
- `RS_PersonAddItem`'s amount is a variable in five packaged calls and a literal in the
  rest, so it is now read as an operand; a missing operand still refuses.
- effect: reply re-entries 266/334/**6**/1 → **266 further pages / 338 closes / 2
  refusals / 1 no-page**; the placed corpus stays 352 with zero refusals; `--slice`
  unchanged.
- residual, named and probed: two `RS_PersonAddItem` re-entries whose amount operand has no
  value (`l7_2.p178_top_rebel_leader` reply 15551, `l9_2.p438_thief_girl` reply 8750). The
  exact call sites were inspected (the thief girl's amount is the variable `mon_1`) but the
  value gap is not closed here.
- verification: three tests (tribes constant, AddTime gate value, diagnostics retargeted to
  `RS_DelPerson`), corpus pin 266/338/2/1, suite **777 OK** (was 775), floors 55/28.
<!-- /re-report -->

<!-- re-start {"iteration": 1594, "iteration_id": "Iteration1594", "cycle_id": "RE-C136", "started_utc": "2026-11-03T09:45:55.627241+00:00"} -->

<!-- re-report {"iteration": 1594, "iteration_id": "Iteration1594", "cycle_id": "RE-C136", "outcome": "completed", "body_sha256": "1c6895811d0d1f8d274bacd89b06c7498a4f7213f747aa8a50a743c806191c6a"} -->
# Iteration1594 — RE-C136 r1 (item amount as an operand; reply half refusal-free)

Intended: close the last two reply re-entries.

Actual (root cause found + fix + pins):
- the two refusals came from the **executed ledger arm introduced in 1581**: it read the
  item amount with `_number` while the packed calls pass a variable. 1593 fixed the
  *generic* item arm but not the ledger one, so `l9_2.p438_thief_girl` (which writes
  `mon_1 = 1.0` and then reads it as the amount) still refused.
- fix: both ledger amounts (transfer and add/remove) now go through `_operand_value`; a
  missing or non-finite operand still refuses.
- effect: the thief girl re-entry answers page **16338** (reply 3261) instead of raising,
  and the whole reply half is now measured at **268 further pages / 338 closes / 0
  refusals / 1 no-page** over 607 re-entries. The placed corpus stays 352 with zero
  refusals, and the corpus pin now states that any new refusal is a regression rather than
  a known limit.
- verification: one new test pinning the row through the ledger, suite **778 OK**
  (was 777), floor 11 → 12, `--slice` unchanged.
<!-- /re-report -->
