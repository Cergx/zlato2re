<!-- re-reports {"cycle_id":"RE-C122","revision":1,"review_baseline":1544,"N":3} -->

# Active autonomous RE iteration reports

C122 r1/G2/N3 (entity-property read producer — dialog-enabled), baseline 1544, review baseline 1544; counted 0/10, interval 0/3, next 1545/review by 1547, hard 10. r1 inputs of C121 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C121/task-plan-r1.md`, ALL THREE reports `reviews/archive/RE-C121/iteration-reports.md`, closure `reviews/archive/RE-C121/closure.json`, reporter inputs `reviews/archive/RE-C121/reporter-inputs.json` (cycle_closed:true). Review: `reviews/review-RE-C121-r1.md` (close_completed, successor RE-C122).
C121 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1542 item-map product correction correcting C120's premise with a self-checked wallet→tech-names join, suite 719 OK; 1543 exists arm (level, person) from level placement, suite 720 OK; 1544 entity-property analytic bound, no product change; pages 331/358 graphs and 829/863 rows).
Review: reviews/review-RE-C121-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C121/.
Recovery: `reviews/transitions/RE-C121-to-RE-C122.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C121-to-RE-C122.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1544 preserving 1542-1544/1411/history/lessons/all accounting, activates, then ONE verified existing @task C121 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1545. No reviewer activation/dispatch.
C120 CLOSED COMPLETED finalr1 at 3/10 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 at 6/10 preserved; C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1545, "iteration_id": "Iteration1545", "cycle_id": "RE-C122", "started_utc": "2026-11-02T02:10:23.754884+00:00"} -->

<!-- re-report {"iteration": 1545, "iteration_id": "Iteration1545", "cycle_id": "RE-C122", "outcome": "completed", "body_sha256": "2ad30af7525ec24502fd6383391e57a62921684cc9005e040a010a0942f76cd1"} -->
# Iteration 1545 — RE-C122 r1: dialog-enabled takes an ID, not a name

Outcome: COMPLETED (product change; suite 720 → **721 OK**).

## Census first

| measure | value |
|---|---|
| `RS_GetDialogEnabled` calls in packaging | **99** |
| distinct arguments | **1** |
| the argument | the **number 2.0** (tag 24) — not a name |

So the native argument is a **dialog id**, and the port needs one value per id
rather than a name lookup. The save carries no dialog-enabled table (only the script
variables `dialog1..dialog5`, `nap_dlg`, `dlg2`), so the native value for id 2 is
**not** claimed.

## The arm

`0x0700000E`: percentage × 0.01, then the band function's 0.0/1.0 thresholds → 1.0
or 0.0. The arm requires a `dialog_enabled` mapping and fails closed with
"dialog %d has no enabled value" when an id is missing.

## Effect

| configuration | graphs | rows |
|---|---|---|
| no value supplied | 331/358 | 829/863 |
| id 2 supplied (100 %) | **334/358** | **832/863** |
| id 2 supplied (1 %) | 334/358 | 832/863 |

The last two agreeing is the normalisation showing through — a positive percentage
is 1.0.

## Test

`test_the_dialog_enabled_arm_needs_a_supplied_value` asserts 331/829 without a value
and 334/832 with 1 % *and* with 100 %. Suite **721 OK**, floor 12.
<!-- /re-report -->

<!-- re-start {"iteration": 1546, "iteration_id": "Iteration1546", "cycle_id": "RE-C122", "started_utc": "2026-11-02T02:18:31.698928+00:00"} -->

<!-- re-report {"iteration": 1546, "iteration_id": "Iteration1546", "cycle_id": "RE-C122", "outcome": "completed", "body_sha256": "a2604fd57988562f2c25fbb1ffb7f5eea6dcda684c3f5b1ef4eabb87003ed555"} -->
# Iteration 1546 — RE-C122 r1: one negative and one state-dependent class

Outcome: COMPLETED (analysis; no product change).

## The client ladder is not the node-tag switch

`0x1201BC7F` groups **0x14/0x15** and routes them to `0x1201BE84`, an arm that calls
six field accessors (0x12020050, 0x120200D8, 0x12020160, 0x120201E8, 0x12020270,
0x120202F8) and sums them — a **stat-class** computation. The default arm simply
returns.

So it does **not** give tag-21 its meaning. The 8 degenerate-predicate graphs stay
fail-closed rather than being handed a guessed semantics.

## The five "neither D_Say nor close request" graphs are state-dependent

Replaying `l2_1.p361_otmorozok_leader.d361.age.cs` (in `l2_2_1`) node by node with
the evaluator's own predicate function:

```
0 tag49 → 1 tag7  (LastPhrase == 0)      → TRUE
1454 → 1455 tag2  → FALSE
1462…1464 tag2    → FALSE
1471…1473 tag7    → FALSE
1478 tag7         → FALSE
1483 tag2         → FALSE
1492 tag2         → FALSE
1501 tag2         → FALSE
1510 tag2         → FALSE
```

A chain of tests that **all** evaluate false, so the walk ends without a page. That is
the graph being state-dependent — the port's fresh state satisfies none of its
branches. It is not a parser or evaluator defect, and forcing a branch would produce
a fabricated page.

## State

Pages unchanged: **334/358** graphs, **832/863** rows. No product files touched.
<!-- /re-report -->

<!-- re-start {"iteration": 1547, "iteration_id": "Iteration1547", "cycle_id": "RE-C122", "started_utc": "2026-11-02T02:21:20.513640+00:00"} -->

<!-- re-report {"iteration": 1547, "iteration_id": "Iteration1547", "cycle_id": "RE-C122", "outcome": "completed", "body_sha256": "e29ac44ce36486d3eadd4f34cf73d80c15501f018251e1cff6b861466f006b1e"} -->
# Iteration 1547 — RE-C122 r1: pages verified against the game's own text

Outcome: COMPLETED (suite 721 → **723 OK**).

## The check

Every one of the **832** evaluated pages, and every reply key on them, was looked up
in `sdb\dialogs\dialogsphrases.sdb`:

| measure | value |
|---|---|
| pages | 832 |
| phrase keys with no packaged text | **0** |
| reply keys with no packaged text | **0** |

This verifies the evaluator's output against the game's own tables rather than
against itself — a page naming a key the game does not carry would be a fabricated
page, and there are none.

## A second NPC's page, in full

Алфей (`L2_2.P72_Alfey`) in `l2_2_1` at (39, 18) — page **13762**, replies
**13763 / 13764**:

> Ты похож на очередного неудачника, который сам не знает, чего хочет и поэтому
> медленно здесь спивается.
>
> 1. Я знаю, чего хочу. У меня есть цель.
> 2. Я не хочу с тобой разговаривать. Пока.

## Tests

Two added, floor 14: the second NPC's page and its text, and the corpus-wide
resolution check (832 pages, 0 missing). Suite **723 OK**.
<!-- /re-report -->
