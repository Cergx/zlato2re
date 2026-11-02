# RE-C129 r1 review — predicate-operand/tag-8 hold-outs bound three ways; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C129`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1571–1573 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1570,
final review baseline 1573, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1571 `ba4e8971...` start
`2026-11-02T20:19:58.474085+00:00` COMPLETED; 1572 `e15189b7...` start
`2026-11-02T20:42:11.124536+00:00` COMPLETED; 1573 `3856c252...` start
`2026-11-02T20:56:55.209315+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`: no other pending gates; `active_cycle`
RE-C129.
Evidence `evidence/product-iteration-1571/1572/1573.json` exist and agree
with their REPORTS bodies. Selectively verified: 1144 capture
`runs/iteration1144-c045-node-exec/query-console.log` cases `0x6`/`0x8`
evaluate both children and return the FPU flag word of `first < second`
(below bit 8, unordered bit 10, equal bit 14; manifest `passed`,
`positive_control_found:true`); 903 capture cases `0x0`/`0x2` are the
boolean OR/AND consumers comparing against zero; `replay/cs_dialogue.py`
`_person_parameter_value` is one shared helper used at both the operand
site (`:253`) and the tag-50 arm (`:510`); new tests
`TestCallOperandsInPredicates` / `TestTag21LiteralOperand` /
`TestLessThanOperatorNodes` plus the placement joins (desperados 10001;
split 340/6/12) are present. Suite `754 OK` and floors are reported, not
rerun here. Cycle commits `b7ab5213e`/`a619cb845`/`8c80de2c9` touch only
the port, tests, evidence, REPORTS/STATE. Working-tree modifications
outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1571 SUPPORTED the call-operand class. Predicate operands that are not
   name/number/predicate census as tag 15 (217), 21 (24), 6 (11), **48
   (8)**, 8 (1). Tag 48 is a command call as comparison operand: six
   `l11.p522_desperados` rows compare `RS_GetPersonParameterI("Hero",
   "REPUTATION")` inline; only that command is accepted inline, any other
   id raises `unsupported predicate call <id>`. Packaged effect:
   desperados evaluates — page **10001**, replies (10003, 10004, 10006).
   Measured corpus with full inputs 334 -> **335** graphs / 832 ->
   **833** pages, unsupported 19 -> 18; pins updated with cause. Floors
   36->39 and 22->23; suite **752 OK** (was 748).
2. 1572 SUPPORTED the tag-21 class. Tag 21 is a numeric literal: 37
   packaged nodes (36 x 0.0, one x 1.0) across 20 members sharing the
   tag-24 8-byte payload; 24 appear as predicate operands. Accepted
   exactly like tag 24 in `_operand_value` and the tag-15 second-child
   rule; non-finite still fails closed. Measured corpus: no sources
   252/730 -> **256/736**; full with dialog 335/833 -> **340/840**;
   outcome split page 340 / no-page 5 / **unsupported 13** (was 18).
   Suite **753 OK**; floor 39->40.
3. 1573 SUPPORTED the tag-6/tag-8 class. `FUN_1403A010` cases **0x6** and
   **0x8** are `first < second` operators per the verified 1144 capture;
   the port yields 1.0/0.0 as an operand and a boolean as a predicate,
   refusing unordered instead of guessing. Packaged sites: tag-8 node 463
   (`monkleader_povtor < 1.0`, child of an AND) and 11 tag-6 operands of
   the same shape. The leader graph now answers the game's own result —
   page **5714** (replies 5724, 10813, 5725) at `monkleader_povtor = 0`,
   `NoDialoguePage` at 1 or 2. Measured corpus: page 340 unchanged,
   **no-page 5 -> 6**, **unsupported 13 -> 12**. Suite **754 OK**; floor
   40->41.
4. Acceptance check. Item 1 MET and exceeded: the declared hold-out class
   is joined in three sub-classes, each with packaged anchors, the binary
   dispatch site and an observing regression; the unjoinable rows fail
   closed with named reasons (two `near_vine_guardian` predicates carry
   tag-48 command id 0 — `unsupported predicate call 0`; tag-15 store from
   C128 unchanged). No fabricated pages. Item 2 MET: only the bounded
   evaluator state moved with its regressions; the C104–C128 joins are not
   recertified here. The plan's "or record the reason" branch covers the
   two id-0 rows.

## Corrections and operational assessment

- Precision note, no product change: 1573's "boolean consumer reads that
  word as nonzero" is the report's gloss. The verified 903 capture shows
  cases `0x0`/`0x2` comparing each child result against zero
  (`_DAT_14090560`) with short-circuit shape, not a generic nonzero read.
  The port implements the encoded semantics (`first < second`, the flag's
  bit 8) directly as 1.0/0.0 and boolean — a faithful analogue, stated
  precisely here.
- Node-number distinction: 1571's still-refused tag-8 operand site (node
  459) and 1573's bound tag-8 operator (node 463) are different nodes in
  the same member; no contradiction.
- No fragmentation: operand census -> literal rule -> operator sense is
  one dependent chain on the same `_operand_value` path; the shared
  person-parameter helper prevents tag-50/operand drift by construction.
- Control discipline held: static reads, checkable packaged anchors, one
  bounded product file plus observing regressions, verified-cleanup
  captures; no game launch, input, debugger, memory writes,
  authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
  joins; no gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
  slice is static reads plus existing tests, needing no
  foreground/input. Optional user actions cannot block it.

## Why close rather than extend or revise

The r1 plan named ONE hold-out class with the fail-closed-reason branch,
and the class landed three ways with measured joins: unsupported 19 ->
18 -> 13 -> 12 across the interval, `unsupported predicate operands` now
0, page corpus 334 -> 340. The residuals need distinct methods, not more
of this interval's method: command id 0 needs a registry answer (is 0 a
defined script command at all?), and the tag-15 store needs either the
runtime-observation method C128 already named or stays guarded. Extending
spends ceiling starts refining joined arms; revising keeps the same
outcome while trading a coherent distinct successor for rewording.
Decision: close COMPLETED at 3/10 with seven ceiling starts intentionally
unused, and reselect below.

## Next slice (RE-C130 r1)

RE-C130 r1/G2/N3, baseline 1573, review baseline 1573, interval 0/3,
next 1574, review by 1577 (then 3/10), hard ceiling 10. Bind the two
`near_vine_guardian` predicates whose tag-48 carries command id 0 — the
registry answer (which handler, if any, id 0 names; the value it yields)
with exact packaged anchors, the binary call site and the port join
through the existing `_operand_value` path with an observing regression,
or the exact anchor-scoped reason it stays fail-closed. Successor
alternative in order: a remaining-unsupported class that widens the page
corpus rather than the outcome split. Out of scope: tag-15 sense beyond
reuse, node-tag switch beyond the chosen rows, operand/tag-21/6/8
semantics beyond reuse, non-hero inventories beyond the chosen rows,
C100–C129 recertification beyond reuse. Static reads plus one bounded
product correction only; no game launch, no input, no debugger, no memory
writes; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C129 joins are
not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C129/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C129/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C129/closure.json`. Reporter inputs:
`reviews/archive/RE-C129/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C129-r1-to-RE-C130.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C129-r1-to-RE-C130.json`. ONE verified existing
@task C129 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1574. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1571–1573 canonical bodies (COMPLETED x3),
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1573, then activates successor RE-C130 r1/G2/N3. New review baseline
1573, interval 0/3, next 1574, review by 1577. C128 CLOSED PARTIAL
finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED
PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124
CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved;
C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1
preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL
finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED
PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115
CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113
CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL
finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL;
C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved. Reviewer does not
edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage
or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C129
current_revision: 1
final_revision: 1
original_baseline: 1570
review_baseline: 1573
counted: 3/10
N: 3
interval: 3/3
next: 1574
review_by: 1577
hard_ceiling: 10
preserved_iterations: [1571, 1572, 1573]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C129-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C129/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C129/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C129/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C129-r1-to-RE-C130.pre-transition.json
receipt: reviews/transitions/RE-C129-r1-to-RE-C130.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C129
reporter: one_verified_existing_@task_C129_reporter_before_1574
next_cycle:
  cycle_id: RE-C130
  type: command-id-0 call operands via the predicate-operand path
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1573
  review_baseline: 1573
  latest_review: reviews/review-RE-C129-r1.md
state_next: RE-C130 r1/G2/N3 at 0/10, review baseline 1573, interval 0/3, next 1574/by 1577
unresolved_blocker: tag-48 command id 0 needs a registry answer, not a guess; tag-15 store still needs the C128-named runtime observation or stays guarded
user_only_blocker: null
```
