# RE-C123 r1 review — state lever observed and distinguished; LastPhrase re-entry unbound; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C123`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1548–1550 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1547, final
review baseline 1550, counted 3/10 (interval 3/3). Seven ceiling starts
intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate. Evidence files
`evidence/product-iteration-1548.json` through
`evidence/product-iteration-1550.json` exist and agree with the REPORTS
bodies. Read-only spot-check confirms the shipped surface:
`replay/cs_dialogue.py` raises `NoDialoguePage(UnsupportedDialogueScript)`
when the walk finishes correctly and selects no page, so existing
fail-closed callers keep their behavior; `tests/test_dialogue_placement.py`
pins 334 page / 5 no-page / 19 unsupported and the save-value-then-override
regression (7.0 raises, 3.0 → 1825/1824, 6.0 → 4472/2426). Working-tree
modifications outside this cycle preserved untouched and unattributed.

## What the r1 interval actually did (versus the r1 plan)

1. 1548 SUPPORTED the state-lever observation on the exact packaged anchor:
   `L2_1.P361_Otmorozok_Leader` in `l2_2_1` at (37, 31)
   (`l2_1.p361_otmorozok_leader.d361`) tests `L02_2_Korchma_n3_Razborka`
   for equality with 3.0 (node 1473) and 6.0 (node 1478). Same graph, same
   save, one variable: **7.0 → no branch (no page)**; 3.0 → page **1825**,
   reply 1824; 6.0 → page **4472**, reply 2426; 1.0 → no page. The silence
   under the configured save is the graph's own answer, not a port defect;
   the port already feeds every BT_VARS value into evaluation. Suite 723 →
   **724 OK**.
2. 1549 SUPPORTED the product distinction. `NoDialoguePage` derives from
   `UnsupportedDialogueScript`, so no existing fail-closed caller changes
   behavior; only a consumer that wants to say *«этот NPC сейчас ничего
   не говорит»* can now tell the two apart. It also pins the census:
   **334 page / 5 no-page / 19 unsupported** graphs (832 / 5 / 26 rows),
   with named causes: predicate operands 8, random `nap_dlg` 7, `item` 2,
   non-hero owner 1, predicate tag 8 ×1, residual random `money` 1,
   non-finite INTELLIGENCE 1. Suite 724 → **725 OK**.
3. 1550 SUPPORTED the 0x15 negative and recorded a provenance correction.
   Both modules scanned for `cmp <reg>, 7` with `cmp <reg>, 0x15` within
   ±40 instructions: Client.dll 0x1209731E/0x120AFCC4, Server.dll
   0x1405BB24. Server 0x1405BB0C range-checks `[ecx+0x20]` against
   7 / 0x16 / 8 / 0x15 and computes from +0x24 / +0x28 — a **parameter-type**
   family (the person-parameter numbering where 0x15 is dialog-enabled),
   not a dialogue-node tag switch. 0x15 therefore gives tag 21 no meaning;
   tag-21 predicates stay fail-closed. Caveat: C117 sourced tag 15's
   `a < b` from the Client ladder 0x1201BC7F, which 1546 showed is a
   stat-class computation; the tag-15 **semantic** stands on the 1527
   experiment (as-is → page 886, inversion raises) but its provenance must
   be restated as that experiment, not the ladder. The node-tag switch is
   still unfound. No product change; pages stay **334/358, 832/863**.
4. Bounds kept: static reads plus in-tree product/tests only; no game
   launch, input, debugger, memory writes, authoritative/legacy writes, or
   unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: same-graph lever → product distinction + census →
  parameter-type negative with provenance caveat is one dependent chain on
  the same state/session target across one interval.
- Control discipline held: the lever varies one variable against the same
  graph/save, the silence answer is pinned as `NoDialoguePage` rather than
  folded into the unsupported limit, and the 0x15 negative names exact
  sites (0x1405BB0C, 0x1405BB24, 0x1209731E, 0x120AFCC4) with its
  consequence stated. The 1550 caveat downgrades only the tag-15
  provenance, not its experiment-backed semantic; evaluator behavior is
  unchanged and the tag-15 arm stays as-is.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

The r1 acceptance asked for ONE state-dependent producer **joined** against
the port evaluator state: a named anchor, its reader rule, the exact
packaged consumer, plus an observing regression — or an anchor-scoped
reason the live state is unobservable. What landed is the lever and its
distinction, not the join: 1548 proves `L02_2_Korchma_n3_Razborka` selects
the page but the port seeds every BT_VARS value straight from the save, so
there is **no reader rule** to land — the five no-page graphs evaluate
exactly the persisted value the walk is given. The genuine re-entry state
behind `LastPhrase` (what native code writes after `D_Say`/close, what the
re-entry read consumes) was never bound to a reader or anchor; no
`D_Say`-write/close site, session variable, or native reader was named.
1550's negative closes the value-0x15 route and 1549 pins the census, but
neither produces that producer. The remaining classes are each their own
mechanism with their own anchor — LastPhrase re-entry/session variables,
non-hero inventories, entity-property writes, the node-tag switch — and
each needs its own reader/anchor/contract (C115-r2 lesson: close, don't
widen). Seven starts remain and are intentionally unused here.
Decision: close PARTIAL at 3/10 with seven ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C124 r1)

RE-C124 r1/G2/N3, baseline 1550, review baseline 1550, interval 0/3,
next 1551, review by 1553 (then 3/10), hard ceiling 10. Bind ONE anchored
session-state producer: the native `D_Say`-write/close site that produces
the re-entry value for the five no-page graphs (LastPhrase re-entry or the
entity-property write behind their branch variable) — reader address, write
address, exact packaged anchor, and the port join through the existing
evaluator with an observing regression — or record the exact anchor-scoped
reason the live session value is unobservable from save/packaged inputs.
Successor alternatives in order: non-hero item owners, node-tag switch via
a small-tag dispatch reaching a `D_Say` argument (not the 0x15 value).
Out of scope: tag-8 single, random-range rows, C104–C123 recertification
beyond reuse. No game launch, no input, no debugger, no memory writes; no
authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP. The C104–C123 joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C123/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C123/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C123/closure.json`. Reporter
inputs: `reviews/archive/RE-C123/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C123-to-RE-C124.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C123-to-RE-C124.json`. ONE verified existing
@task C123 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1551. No reporter for a superseded revision (none exists;
cycle_closed:false, resolved).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1548–1550 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1550, then activates successor RE-C124 r1/G2/N3. New review baseline
1550, interval 0/3, next 1551, review by 1553. C122 CLOSED PARTIAL
finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED
COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118
CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved;
C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2;
C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED
PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved. Reviewer does
not edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate,
stage or commit.
