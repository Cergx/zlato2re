# RE-C136 r1 review — reply half refusal-free; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C136`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1592–1594 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1591,
final review baseline 1594, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1592 `08f60bf2...` start
`2026-11-03T08:14:14.700084+00:00` COMPLETED; 1593 `6351029a...` start
`2026-11-03T09:10:56.781405+00:00` COMPLETED; 1594 `1c689581...` start
`2026-11-03T09:45:55.627241+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C136; no other pending gates.
Evidence `evidence/product-iteration-1592/1593/1594.json` exist. Selectively
verified in code (read-only): `RS_SET_TRIBES_RELATION` 0x03000002 /
`RS_ADD_TIME` 0x06000003 constants with their gate-failure comments at
`replay/cs_dialogue.py:35-40`; `HANDLED_COMMANDS` still listing
`RS_SET_PERSON_PARAMETER_I, RS_SET_TRIBES_RELATION, RS_ADD_TIME`;
ledger transfer/add-remove amounts through `_operand_value` (lines 527–538)
and the generic item arm (lines 889–893); the set-person-parameter write
through `_operand_value` recorded as `set-person-parameter` (lines 799–811);
`tribes-relation` effect plus `AddTime` two-argument gate-failure value
(lines 757–777). Corpus pin `{'page': 268, 'close': 338, 'no-page': 1}`
asserted in `tests/test_dialogue_placement.py` (~line 1155) with the
refusal-free meaning stated in its docstring. Suites `775 -> 777 -> 778`
and floors `53/55/12` are reported, not rerun here. Cycle file touches are
port + tests + evidence + REPORTS/STATE per REPORTS bodies; working-tree
modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1592 bound and modelled `RS_SetPersonParameterI` 0x04000001 with the
handler verified from the binary at **0x140409D4** (the assignment-supplied
VA matched, so no correction was needed): gate `push -1; push 0; push 3;
push 3` into `0x14038C6C`, failure constant `0x140913F8` = 0.0, success path
comparing the parameter name against the same literal table the reader
uses. The packaged shapes decided the model: 234 calls, 223
`(string, string, NAME-variable)` — the third argument is an operand, and a
first version that read it as a number was corrected. The arm writes the
caller-supplied parameter table the reader consults, so a later read sees
the new value; a non-Hero owner refuses, an unknown name writes nothing.
Split 263/334/9/1 → 266/334/6/1. Suite 775 OK.
2. 1593 bound the two ordered alternatives from the binary, both as
recorded fail-closed analogues with no invented native state:
`RS_SetTribesRelation` 0x03000002 (handler 0x14040078 — gate passes three
arguments, body then reads three GLOBALS 0x14089740/48/50 and every path
returns the constant `0x14091388` = 0.0; relation table unmodelled) and
`RS_AddTime` 0x06000003 (handler 0x14040F34 — gate pushes ZERO while the
packaged calls pass two arguments, so the gate always fails and the
constant `0x14091448` = 0.0 is returned; a zero-argument call would take
the unmodelled success path and is refused). Item amounts read as operands.
Split 266/334/6/1 → 266/338/2/1. Suite 777 OK, floors 55/28.
3. 1594 closed the last two refusals at their root cause: the executed
**ledger arm added in 1581** still read the item amount with `_number`
while the packed calls pass a variable, although 1593 had fixed the
generic arm. `l9_2.p438_thief_girl` writes `mon_1 = 1.0` then reads it as
the amount; with the operand read the re-entry answers page **16338**
(reply 3261) instead of raising. Split → **268 further pages / 338 closes
/ 0 refusals / 1 no-page** over 607 re-entries; the placed corpus stays
352 pages with zero refusals, and the pin now states any new refusal is a
regression. Suite 778 OK, floor 11 → 12.
4. Acceptance check. Item 1 MET three times over: three command arms
joined against the port reply re-entry corpus with exact moved splits,
reasons, and the slice regression intact. Item 2 MET: only the bounded
arms moved, with observing regressions; the C104–C135 joins are not
recertified here.

## Corrections and operational assessment

- One real model-shape defect, caught by packaged shapes: the third
argument of `RS_SetPersonParameterI` read as a number; corrected to an
operand (223 of 234 calls pass a NAME-variable).
- Two real recorded analogues, not guesses: tribes-relation body works on
globals (arguments shape-read only), AddTime packaged calls always fail
the zero-argument gate — both return the native 0.0 without inventing
relation/clock state.
- One real root-cause fix in the 1581 ledger arm: transfer/add-remove
amounts now go through `_operand_value`, closing the last two refusals
(`l7_2.p178_top_rebel_leader` reply 15551, `l9_2.p438_thief_girl` reply
8750 → page 16338 reply 3261).
- No fragmentation: parameter arm → ordered-alternative arms → ledger
operand fix is one dependent chain on the same reply path. The
arithmetic/session/census/admission arms and the Zemfira/Alfey routes did
not drift.
- Control discipline held: binary reads plus package/save reads plus unit
tests only; no game launch, input injection, debugger, authoritative/
legacy writes. Captured/admitted/PORT_ONLY labels unchanged: calculated
PORT_ONLY joins; native relation table, trade-panel contents, added time
and non-hero inventories stay unmodelled with named fail-closed analogues.
- Honest residual, all named and non-refusal: the NO-PAGE answer (1) is a
graph with no page, not a refusal; unmodelled native state is the tribe
relation table, the trade panel contents, the added time, and non-hero
inventories. Reply/dismiss Tk steps stay function-level only (the 1588
focus limitation, unchanged and not retried here).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is ONE coherent outcome outside the evaluator (suggested first:
make the recorded trade-panel effect visible through the existing
`render_trade_preview` path on the seller row) with an observing
regression. Optional user actions cannot block it.

## Why close completed rather than extend or revise

The planned target — bind and model ONE reply-side unmodelled command with
an observing regression and a moved corpus split — is met three times
over, and the reply half of the placed corpus now has zero refusals, so
there is no fourth unmodelled reply command left in this interval to
spend ceiling starts on. Extending keeps the same outcome while trading a
distinct successor for rewording; revising re-aims inside an interval whose
target is already exceeded. Decision: close COMPLETED at 3/10 with seven
ceiling starts intentionally unused, and reselect below.

## Next slice (RE-C137 r1)

RE-C137 r1/G2/N3, baseline 1594, review baseline 1594, interval 0/3,
next 1595, review by 1598 (then 3/10), hard ceiling 10. The evaluator now
has no refusals in either half (entry 352/857 zero refusals held since
C133; reply 268/338/0-refusal/1-no-page now), so the next slice leaves the
evaluator: ONE coherent native-parity or surface outcome, suggested first
the trade-panel effect made visible — join ONE recorded `trade-panel`
request (anchor: `l7_1` (114, 78) `L7_1.P419_Radar_Seller` page 6292 reply
12220) through the existing `render_trade_preview` (`trade.scr` resource
preview) path with an observing regression, or the exact anchor-scoped
reason it stays a recorded effect — while the evaluator splits and the
`--slice` (10082/[10086, 568]) stay intact. Ordered alternatives, not
co-targets: native save/world parity for ONE joined effect, or a G5
surface. Out of scope: Tk key/digit/Escape retries, a second effect in the
same interval, corpus recounts beyond the split pins, all-Saves rescans,
node-tag switch beyond the join, operand/tag-21/6/8/13/14/15/16/17/18/id-0/
party-name/parameter/clock semantics beyond reuse, route-cause retries,
panel position-mapping retries, screen-join retries, save-menu hunt, whole
VM, debugger re-arm/single-step beyond a single observation, live
patching, native actor activation/AI/follow/combat, live pose/proximity,
native close/audio/world parity beyond the recorded join, new slot/schema,
door/equipment/travel, parked campaign or C100–C136 recertification beyond
reuse. Bounded headless/function-level observation with verified cleanup
plus one bounded product correction only; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C136 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C136/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C136/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C136/closure.json`. Reporter inputs:
`reviews/archive/RE-C136/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C136-r1-to-RE-C137.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C136-r1-to-RE-C137.json`. ONE verified existing
@task C136 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1595. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1592–1594 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1594, then activates successor RE-C137 r1/G2/N3. New review baseline
1594, interval 0/3, next 1595, review by 1598. C135 CLOSED COMPLETED
finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED
COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved;
C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1
preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL
finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED
PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124
CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved;
C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1
preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL
finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED
PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115
CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED
PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1
preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL;
C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved. Reviewer does not
edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage
or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C136
current_revision: 1
final_revision: 1
original_baseline: 1591
review_baseline: 1594
counted: 3/10
N: 3
interval: 3/3
next: 1595
review_by: 1598
hard_ceiling: 10
preserved_iterations: [1592, 1593, 1594]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C136-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C136/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C136/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C136/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C136-r1-to-RE-C137.pre-transition.json
receipt: reviews/transitions/RE-C136-r1-to-RE-C137.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C136
reporter: one_verified_existing_@task_C136_reporter_before_1595
next_cycle:
  cycle_id: RE-C137
  type: recorded trade-panel effect made visible through the existing resource preview
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1594
  review_baseline: 1594
  latest_review: reviews/review-RE-C136-r1.md
state_next: RE-C137 r1/G2/N3 at 0/10, review baseline 1594, interval 0/3, next 1595/by 1598
unresolved_blocker: tribe relation table, trade panel contents, added time and non-hero inventories stay unmodelled native state with named fail-closed analogues; 1 no-page answer is a graph with no page, not a refusal; reply/dismiss Tk steps function-level only (non-foreground focus limit with isolated-Tk control); native session/save/world parity stays open
user_only_blocker: null
```
