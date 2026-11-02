# RE-C120 r1 review — `slava` arm landed, item arms decoded to one missing input; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C120`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1539–1541 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1538, final
review baseline 1541, counted 3/10 (interval 3/3). Seven ceiling starts
intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate. Evidence files
`evidence/product-iteration-1539.json` through
`evidence/product-iteration-1541.json` exist and agree with the REPORTS
bodies; `tests/test_command_table.py` pins the 65-command table,
`tests/test_dialogue_placement.py` pins the 290/778 arm effect with the
`money`=29 next-blocker count. Read-only spot-checks of
`replay/cs_dialogue.py` (`RS_GET_PERSON_PARAMETER_I = 0x04000000`,
fail-closed `person_parameters` arm) and `replay/dialogue_entry.py`
(`placed_dialogue_page`) confirm the shipped surface. Unrelated
working-tree modifications preserved untouched and unattributed to this
cycle.

## What the r1 interval actually did (versus the r1 plan)

1. 1539 SUPPORTED the real command-table producer: 65 commands read from
   the two-call Server.dll registration idiom (name class via 0x14005E78,
   handler class via 0x14004D00), with names and handlers. This
   **corrects C118 1530**: that census matched only the
   `push handler; push name; call [eax+4]` idiom — a *different*
   registry — and concluded "no per-NPC start command".
   `RS_StartDialog` exists (0x03000004 → 0x14041FF0). Still true and
   preserved verbatim: no packaged script calls it for Земфира, so her
   entry stays placement/cache-driven in the packaged content. Same pass
   identified `RS_GetPersonParameterI` (0x04000000 → 0x140404F0) with
   its parameter table and pinned the port's twelve evaluator constants
   against their binary names. Suite 713 → **716 OK**.
2. 1540 SUPPORTED the one named target arm: the handler reads a
   **per-actor** value (REPUTATION = person field +0x6C via 0x1400CC0C,
   EXPERIENCE = +0x70 via 0x1400CC84, LIFE/MAXIMUM LIFE computed via
   0x1400C280) — not the packaged template sheet, whose Default block
   carries reputation 0. A sheet-derived helper was written, caught and
   **deleted before commit**; no invented value shipped. Product:
   `evaluate_supported_dialogue(..., person_parameters=None)` accepts
   0x04000000 with hero-owner and finite-numeric guards, plus the generic
   `dialogue_entry.placed_dialogue_page(...)` for any placed person.
   Effect: 252→**290 of 358** graphs and 730→**778 of 863** rows page,
   REPUTATION supplied as the save's own `slava` (47.0) — the value the
   same getter wrote when the save was taken. Suite 716 → **717 OK**.
3. 1541 SUPPORTED the negative that bounds the *next* work: the two
   largest hold-outs are one mechanism — `RS_TestPersonHasItem`
   (0x05000000 → 0x14040144, 1.0/0.0) and `RS_GetItemCountI`
   (0x05000002 → 0x14040D40, int→float count) share the chain resolve
   person → inventory → count. `money = RS_GetItemCountI("Hero",
   "MON_1_0_1")` means **money is the coin-item count**. Packaging uses
   them **629 times in 178 of 358 graphs** (602 on the hero) over
   **116 distinct item names**. The missing input is one map — hero
   inventory count by tech name — needing a BT_HERO item-list decode
   the port does not have; the arms were deliberately **not**
   implemented and still fail closed. Zero product files changed.
4. Bounds kept: static reads plus packaged-data scans and in-tree tests
   only; no game launch, input, debugger, memory writes, authoritative/
   legacy writes, or unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: table → named arm → hold-out decode is one dependent
  chain across one interval; the 1539 table correction is method repair,
  not scope drift.
- Control discipline held: the 65-entry table carries a control,
  constants are pinned against binary names (a wrong constant would
  silently misread graphs), and the arm's fail-closed message is pinned
  by the coverage test when no parameter source is given.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

The r1 acceptance is met in full: ONE `slava` call-result target joined
through the existing evaluation path with named caller command, assigned
value rule and exact packaged anchor, plus absent/undecodable target
failing closed. 1541's item-arm decode is a *replaced outcome* — a
missing-input producer (BT_HERO item-list decode: one saved-count map
over 116 tech names) with its own consumer contract, not the same arm
with a new method. Spending the seven remaining starts on it inside C120
turns a closed target-arm into an open-ended inventory campaign (the
C115-r2 lesson on absorbing a fourth table: close, don't widen).
Why not `revise_approach`: the static method stands; only the outcome is
replaced, so an honest close with a distinct successor is required —
never a same-task rename to escape the spent interval.
Decision: close COMPLETED at 3/10 with seven ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C121 r1)

RE-C121 r1/G2/N3, baseline 1541, review baseline 1541, interval 0/3,
next 1542, review by 1544 (then 3/10), hard ceiling 10. Decode ONE
BT_HERO item-list map (hero inventory count by tech name, 116 names,
`MON_1_0_1` dominant at 287) against the port evaluator state — or
record the exact anchor-scoped reason the list is undecodable from the
save body — with a bounded product correction only on a stated visible
contract (one named map, named consumer arm, observing regression that
fails before and passes after). `money` (29 rows) is the first consumer,
`item` (17 rows) the second; unsupported predicate operands and `dlg2`
stay out of scope unless the chosen map needs them in-plan. Static reads
plus one bounded product correction only. No game launch, no input, no
debugger, no memory writes; no authoritative/legacy writes; run outputs
under `project_root/runs/`. Only operator clears STOP. The C104–C120
joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C120/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C120/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C120/closure.json`. Reporter
inputs: `reviews/archive/RE-C120/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C120-to-RE-C121.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C120-to-RE-C121.json`. ONE verified existing
@task C120 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1542. No reporter for a superseded revision (none exists;
cycle_closed:false, resolved).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1539–1541 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1541, then activates successor RE-C121 r1/G2/N3. New review baseline
1541, interval 0/3, next 1542, review by 1544. C119 CLOSED PARTIAL finalr1
preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL
finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED
PARTIAL finalr2; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3;
C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED
PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103
PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved.
Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch,
activate, stage or commit.
