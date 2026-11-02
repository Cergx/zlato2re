<!-- re-reports {"cycle_id":"RE-C121","revision":1,"review_baseline":1541,"N":3} -->

# Active autonomous RE iteration reports

C121 r1/G2/N3 (BT_HERO inventory-count map producer — item arms), baseline 1541, review baseline 1541; counted 0/10, interval 0/3, next 1542/review by 1544, hard 10. r1 inputs of C120 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C120/task-plan-r1.md`, ALL THREE reports `reviews/archive/RE-C120/iteration-reports.md`, closure `reviews/archive/RE-C120/closure.json`, reporter inputs `reviews/archive/RE-C120/reporter-inputs.json` (cycle_closed:true). Review: `reviews/review-RE-C120-r1.md` (close_completed, successor RE-C121).
C120 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1539 real 65-command table correcting C118 1530, suite 716 OK; 1540 per-actor getter arm with generic placed page, 290/358 graphs and 778/863 rows page, suite 717 OK; 1541 item arms decoded to one missing inventory-count input, deliberately unimplemented and fail closed; slava target joined).
Review: reviews/review-RE-C120-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C120/.
Recovery: `reviews/transitions/RE-C120-to-RE-C121.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C120-to-RE-C121.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1541 preserving 1539-1541/1411/history/lessons/all accounting, activates, then ONE verified existing @task C120 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1542. No reviewer activation/dispatch.
C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1542, "iteration_id": "Iteration1542", "cycle_id": "RE-C121", "started_utc": "2026-11-02T01:25:29.892935+00:00"} -->

<!-- re-report {"iteration": 1542, "iteration_id": "Iteration1542", "cycle_id": "RE-C121", "outcome": "completed", "body_sha256": "d1c31a03910aea540d1d3b767393ecbf024e66d0da1f51ad7816b1c4ef353205"} -->
# Iteration 1542 — RE-C121 r1: item counts, joined and checked

Outcome: COMPLETED (product change; suite 717 → **719 OK**).

## The source was already in the port

C120 said the item arms needed "a BT_HERO item-list decode the port does not have".
That was wrong: `save_reader.load_hero_wallet` (pinned in Iteration864) already
decodes the hero's wallet — each item's **native count reference (+0xa8)** and
signed amount (+0xb0). What was missing is the **join** to the names the scripts
use, and the packaged `sdb\items\tech_names.sdb` provides it (1,848 names).

## The join is checked, not assumed

The coin item `MON_1_0_1` must equal the wallet's own kind-0x12 total:

| measure | value |
|---|---|
| wallet items (slot1) | 124 |
| distinct owned names after the join | **96** |
| unresolved references | **0** |
| `MON_1_0_1` count | **64,846** |
| wallet kind-0x12 total | **64,846** |

A shifted or mis-keyed reference would break that equality and raise.

## Product

- `dialogue_entry.hero_item_counts(world, sdb_pak)` → {TECH NAME: count}
- `evaluate_supported_dialogue(..., item_counts=None)`:
  `RS_TestPersonHasItem` (0x05000000) → 1.0/0.0; `RS_GetItemCountI` (0x05000002)
  → the count; owner must be the hero; a missing item is a genuine 0 because the
  join is complete.
- `placed_dialogue_page(..., item_counts=None)`.

## Effect

| configuration | graphs | rows |
|---|---|---|
| parameters only | 290/358 | 778/863 |
| **+ item counts** | **323/358** | **821/863** |

Remaining hold-outs: unsupported predicate operands 8, `dlg2` 8, "neither D_Say nor
close request" 5, non-hero item owners 3, `nap_dlg` 3, and **one** `money` row that
is `money = RS_GetRandMinMaxI(...)` — a random range, not an item count.

## Tests

Two added, floor 10: the join (96 names, coin == wallet total, a specific item), and
the arms' effect (323/821, operands 8, the residual random `money`). Suite **719 OK**.
<!-- /re-report -->

<!-- re-start {"iteration": 1543, "iteration_id": "Iteration1543", "cycle_id": "RE-C121", "started_utc": "2026-11-02T01:38:22.618543+00:00"} -->

<!-- re-report {"iteration": 1543, "iteration_id": "Iteration1543", "cycle_id": "RE-C121", "outcome": "completed", "body_sha256": "c76cb6cac45b7542ce4294326a01b633dafabfba9eb78a5a73883d5fc27fdfdd"} -->
# Iteration 1543 — RE-C121 r1: the exists arm, shaped by the graphs

Outcome: COMPLETED (product change; suite 719 → **720 OK**).

## Where the remaining graphs fail

Ranked by command across the 42 failing graphs:

| command | assignments |
|---|---|
| `RS_IsPersonExistsI` 0x04000004 | **26** |
| `RS_GetDialogEnabled` 0x0700000E | 18 |
| `RS_GetRandMinMaxI` 0x0700000A | 5 |
| item counts with non-hero owners 0x05000002 | 3 |
| `RS_GetDayOrNight` 0x06000000 | 1 |

## The arm, corrected by the data

Handler 0x14041CB4 pushes **two strings** into 0x14036B58. My first attempt passed
one argument and 9 graphs failed with "command has too many arguments" — the graphs
corrected the shape:

```
RS_IsPersonExistsI("L10_2", "L10.P550_Poacher")
```

First argument is a **level**, second a **person**. The port answers from that
level's `.sef` placement (`level_person_names`, 247 levels), fails closed on a level
it does not have, and returns 1.0/0.0.

Honesty: the handler is PROVEN_STATIC; the **value source** is the port's faithful
analogue (the level record), recorded as such rather than as a proven native
equality.

## Effect

| configuration | graphs | rows |
|---|---|---|
| before | 323/358 | 821/863 |
| **after** | **331/358** | **829/863** |

Remaining: unsupported predicate operands 8, `RS_GetDialogEnabled` (`dlg2`) 8,
"neither D_Say nor close request" 5, `nap_dlg` 3, one non-hero item owner, one
unsupported predicate tag 8.

## Tests

`test_the_exists_arm_asks_the_levels_placement` pins the source (247 levels, a known
person in `L10_2`, Zemfira in `L2_2_1`); the corpus test moves to 331/829. Suite
**720 OK**, floor 11.
<!-- /re-report -->

<!-- re-start {"iteration": 1544, "iteration_id": "Iteration1544", "cycle_id": "RE-C121", "started_utc": "2026-11-02T01:47:34.518935+00:00"} -->

<!-- re-report {"iteration": 1544, "iteration_id": "Iteration1544", "cycle_id": "RE-C121", "outcome": "completed", "body_sha256": "175fd3a1d28f912cc7033f7c4ab132e93a8f705d2d63f4843412003d34ed6eb3"} -->
# Iteration 1544 — RE-C121 r1: what the last two blockers actually need

Outcome: COMPLETED (analysis; no product change).

## `RS_GetDialogEnabled` (18 assignments, 8 rows) is not save state

| step | code |
|---|---|
| lookup | 0x14027F7C searches a table at `[ecx+0x1CF8]`, count `[ecx+0x1CFC]` |
| read | 0x14009F08 → 0x1400CB64 reads **property type 0x15** of the object at `[0x14088E00]` — the same entity-property family as reputation (`+0x6C`) and experience (`+0x70`) |
| normalise | value × 0.01 (const 0x1409146C), then the band function 0x14006288 against 0.0 and 1.0 → 0/1 |
| result | 1.0 (0x14091468) or the 0.0 default (0x14091470) |

So the flag lives in an **entity property**, not in the save. The port has no
entity-property model, so the arm stays unimplemented and fails closed.

## The 8 predicate-operand failures

Tag 7 equality with a **degenerate left operand**: a tag-21 node carrying no string,
no dwords, `f64 0.0` (e.g. `l10_ruler.age.cs` node 101: tag 21 vs tag 24 0.0). Tag-21
semantics are unproven; the client-side tag ladder is where to look next. Fail-closed
stands rather than guessing.

## State

Pages unchanged this iteration: **331/358** graphs, **829/863** rows. No product
files touched.
<!-- /re-report -->
