# RE-C121 r1 review — item map landed, exists arm landed; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C121`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1542–1544 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1541, final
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
`evidence/product-iteration-1542.json` through
`evidence/product-iteration-1544.json` exist and agree with the REPORTS
bodies. Read-only spot-checks confirm the shipped surface: `replay/
cs_dialogue.py` accepts `RS_TEST_PERSON_HAS_ITEM` (0x05000000),
`RS_GET_ITEM_COUNT_I` (0x05000002) and `RS_IS_PERSON_EXISTS_I`
(0x04000004, two-argument level+person); `replay/dialogue_entry.py`
carries `hero_item_counts` and `level_person_names`; `tests/
test_dialogue_placement.py` pins the item join (96 names, coin ==
wallet total), the exists placement, and the corpus effect. Working-tree
modifications outside this cycle preserved untouched and unattributed.

## What the r1 interval actually did (versus the r1 plan)

1. 1542 SUPPORTED the target and corrected the premise: C120 said the item
   arms needed "a BT_HERO item-list decode the port does not have". That
   was wrong — `save_reader.load_hero_wallet` (pinned 864) already decodes
   the wallet (count reference +0xa8, amount +0xb0). What was missing was
   the join to `sdb\items\tech_names.sdb` (1,848 names). Product:
   `dialogue_entry.hero_item_counts(world, sdb_pak)` plus evaluator arms
   `RS_TestPersonHasItem`/`RS_GetItemCountI` (hero owner only, absent =
   genuine 0 because the join is complete, 0 unresolved of 96 owned). The
   join checks itself: coin `MON_1_0_1` == wallet kind-0x12 total (both
   64,846). Effect: 290→**323/358** graphs, 778→**821/863** rows. Suite
   717 → **719 OK**.
2. 1543 SUPPORTED a same-family bonus beyond the plan: `RS_IsPersonExistsI`
   (0x04000004 → 0x14041CB4, 26 assignments, the largest remaining
   hold-out) with the graphs correcting a one-argument guess ("command has
   too many arguments"): the call is (level, person), answered from that
   level's `.sef` placement (`level_person_names`, 247 levels),
   fail-closed on unknown level. Value source honestly recorded as the
   port's faithful analogue (the level record), not proven native
   equality. Effect: 323→**331/358** graphs, 821→**829/863** rows. Suite
   719 → **720 OK**.
3. 1544 SUPPORTED the negative that bounds the *next* work: `RS_GetDialogEnabled`
   (0x0700000E → 0x140410B4, 18 assignments/8 rows) is **not save state** —
   0x14027F7C looks the name up in a table at [ecx+0x1CF8], 0x14009F08 →
   0x1400CB64 reads **entity property type 0x15**, ×0.01, band 0x14006288
   vs 0.0/1.0 → 1.0/0.0 — the same entity-property family as
   reputation/experience, which the port does not model. The 8 predicate
   failures are tag-7 equalities over a **degenerate tag-21 operand** (no
   string, no dwords, f64 0.0); semantics unproven, fail-closed rather
   than guessed. Zero product files changed.
4. Bounds kept: static reads plus in-tree product/tests only; no game
   launch, input, debugger, memory writes, authoritative/legacy writes, or
   unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: plan target → same-family largest hold-out → analytic
  bound of the last two blockers is one dependent chain across one
  interval. The 1542 premise correction is method repair, not scope drift;
  the 1543 exists arm is benign over-delivery on the same consumer
  acceptance, not an absorbed fourth table (it shares the placed-dialogue
  page path and is test-guarded).
- Control discipline held: the item join is self-checked (coin == wallet
  total raises on shifted keys), the exists shape was corrected by the
  graphs' own arity error, the entity-property reading names exact
  addresses (0x14027F7C/0x14009F08/0x1400CB64/0x14006288), and the tag-21
  verdict refuses the guess (fail-closed).
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

The r1 acceptance is met in full: ONE BT_HERO inventory-count map joined
against the port evaluator state (named save-body anchor, reader rule,
exact packaged consumer) through the existing evaluation path, with
observing regression (323/821 then 331/829 corpus tests, fail-closed
residuals enumerated). 1544's entity-property finding is a *replaced
outcome* — a new mechanism (live entity-property model covering dialog
enabled 0x15 and, by family, reputation/experience), not the same map with
a new method — so an honest close with a distinct successor is required,
never a same-task rename to escape the spent interval. Absorbing it into
C121 would convert a closed item-map target into an open-ended entity
campaign (the C115-r2 lesson: close, don't widen). Seven starts remain and
are intentionally unused here.
Decision: close COMPLETED at 3/10 with seven ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C122 r1)

RE-C122 r1/G2/N3, baseline 1544, review baseline 1544, interval 0/3,
next 1545, review by 1547 (then 3/10), hard ceiling 10. Decode ONE
entity-property read (dialog-enabled type 0x15 at 0x1400CB64 via the
[ecx+0x1CF8] name table) against the port evaluator state — or record the
exact anchor-scoped reason the live property is unobservable from the
save/packaged inputs — with a bounded product correction only on a stated
visible contract (one named property, named consumer arm
`RS_GetDialogEnabled`, observing regression that fails before and passes
after). `dlg2` (8 rows) is the first consumer; degenerate tag-21
operands stay out of scope unless the chosen read needs them in-plan.
Static reads plus one bounded product correction only. No game launch, no
input, no debugger, no memory writes; no authoritative/legacy writes; run
outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C121 joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C121/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C121/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C121/closure.json`. Reporter
inputs: `reviews/archive/RE-C121/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C121-to-RE-C122.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C121-to-RE-C122.json`. ONE verified existing
@task C121 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1545. No reporter for a superseded revision (none exists;
cycle_closed:false, resolved).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1542–1544 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1544, then activates successor RE-C122 r1/G2/N3. New review baseline
1544, interval 0/3, next 1545, review by 1547. C120 CLOSED COMPLETED
finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED
PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116
CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2; C114
CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL
finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved.
Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch,
activate, stage or commit.
