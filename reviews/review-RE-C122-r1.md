# RE-C122 r1 review — dialog-enabled arm landed, native value unproven; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C122`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1545–1547 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1544, final
review baseline 1547, counted 3/10 (interval 3/3). Seven ceiling starts
intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate. Evidence files
`evidence/product-iteration-1545.json` through
`evidence/product-iteration-1547.json` exist and agree with the REPORTS
bodies. Read-only spot-check confirms the shipped surface: `replay/
cs_dialogue.py` accepts `RS_GET_DIALOG_ENABLED` (0x0700000E, numeric dialog
id) with a required caller-supplied `dialog_enabled` mapping and fails
closed on a missing id. Working-tree modifications outside this cycle
preserved untouched and unattributed.

## What the r1 interval actually did (versus the r1 plan)

1. 1545 SUPPORTED the census-first target shape with an honest limit: all
   **99** packaged `RS_GetDialogEnabled` calls pass the single numeric
   argument 2.0 (tag 24), so the port takes one value per dialog id rather
   than a name lookup. The arm applies the native normalisation
   (percentage × 0.01 through the 0.0/1.0 band → 1.0/0.0), requires the
   supplied mapping and fails closed otherwise. Effect: 331→**334/358**
   graphs, 829→**832/863** rows; 1 % and 100 % agree (normalisation
   showing through). Suite 720 → **721 OK**.
2. 1546 SUPPORTED two hold-out explanations with no product change. The
   client ladder 0x1201BC7F groups 0x14/0x15 into 0x1201BE84, which calls
   six field accessors and sums them — a stat-class computation, not the
   dialogue-node tag switch — so tag-21 stays fail-closed. The five
   "neither D_Say nor close request" graphs replay as a chain of
   predicates that all evaluate false (`LastPhrase == 0` TRUE followed by
   only FALSE branches): state-dependent, not a parser/evaluator defect,
   and forcing a branch would fabricate a page.
3. 1547 SUPPORTED the consumer-side verification: all **832** evaluated
   pages and every reply key resolve to packaged text in
   `sdb\dialogs\dialogsphrases.sdb` (**0 missing**), checking the
   evaluator against the game's own tables rather than itself. It also
   shows a second NPC's page in full: Алфей (`L2_2.P72_Alfey`, `l2_2_1`
   (39, 18)) → page **13762**, replies **13763/13764**, with their exact
   Russian text. Suite 721 → **723 OK**.
4. Bounds kept: static reads plus in-tree product/tests only; no game
   launch, input, debugger, memory writes, authoritative/legacy writes, or
   unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: census-shaped arm → negative/state-dependent
  explanations → corpus-wide text verification is one dependent chain on
  the same entity-property producer across one interval.
- Control discipline held: the id-2 census precedes the arm shape, the
  supplied value is an honest analogue (the save carries no
  dialog-enabled table) rather than a claimed native value, the tag-21
  negative names exact addresses (0x1201BC7F/0x1201BE84 plus the six
  accessors), and the 832/0-missing check runs against packaged tables.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

The r1 acceptance asked for the named entity-property read *joined*
against the port state — a named anchor, reader rule and packaged
consumer. What landed is the consumer-side join with a supplied analogue
(the arm shape and the normalisation are pinned by tests) but **not**
the anchor-scoped native value: the save has no dialog-enabled table and
the native property for id 2 is explicitly unclaimed. That is a replaced
outcome, not the same read with a new method: the remaining lever is a
new mechanism (a session-state/entity-property model covering LastPhrase
re-entry state, non-hero inventories and tag-21 semantics), each with its
own anchor and acceptance. Absorbing it would convert a bounded producer
into an open-ended state-model campaign under a spent interval (the
C115-r2 lesson: close, don't widen). Seven starts remain and are
intentionally unused here.
Decision: close PARTIAL at 3/10 with seven ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C123 r1)

RE-C123 r1/G2/N3, baseline 1547, review baseline 1547, interval 0/3,
next 1548, review by 1550 (then 3/10), hard ceiling 10. Bind ONE
state-dependent producer behind the remaining no-page classes: LastPhrase
re-entry/entity-property session state for the five neither-D_Say
graphs — or record the exact anchor-scoped reason live session state is
unobservable from the save/packaged inputs — with a bounded product
correction only on a stated visible contract (one named state variable,
named consumer graphs, observing regression). Successor alternatives in
order: non-hero item owners, tag-21 semantics. Out of scope: tag-8
single, random-range rows, C104–C122 recertification beyond reuse. No
game launch, no input, no debugger, no memory writes; no
authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP. The C104–C122 joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C122/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C122/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C122/closure.json`. Reporter
inputs: `reviews/archive/RE-C122/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C122-to-RE-C123.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C122-to-RE-C123.json`. ONE verified existing
@task C122 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1548. No reporter for a superseded revision (none exists;
cycle_closed:false, resolved).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1545–1547 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1547, then activates successor RE-C123 r1/G2/N3. New review baseline
1547, interval 0/3, next 1548, review by 1550. C121 CLOSED COMPLETED
finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED
PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117
CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1
preserved; C115 CLOSED PARTIAL finalr2; C114 CLOSED PARTIAL finalr2;
C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED
PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105
PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL;
C100/C099/C098 COMPLETED preserved. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
