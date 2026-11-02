<!-- re-reports {"cycle_id":"RE-C120","revision":1,"review_baseline":1538,"N":3} -->

# Active autonomous RE iteration reports

C120 r1/G2/N3 (call-result target evaluator arm — slava), baseline 1538, review baseline 1538; counted 0/10, interval 0/3, next 1539/review by 1541, hard 10. r1 inputs of C119 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C119/task-plan-r1.md`, ALL THREE reports `reviews/archive/RE-C119/iteration-reports.md`, closure `reviews/archive/RE-C119/closure.json`, reporter inputs `reviews/archive/RE-C119/reporter-inputs.json` (cycle_closed:true). Review: `reviews/review-RE-C119-r1.md` (close_partial, successor RE-C120).
C119 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1536 generic position-keyed entry with Alfey as second person, suite 711 OK; 1537 entry coverage 1427/863/863 Tier-A with zero unexplained, suite 712 OK; 1538 read-rule fix deleting SUPPORTED_STATE, 252/358 graphs and 730/863 rows page, suite 713 OK; remaining slava call-result subset distinct).
Review: reviews/review-RE-C119-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C119/.
Recovery: `reviews/transitions/RE-C119-to-RE-C120.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C119-to-RE-C120.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1538 preserving 1536-1538/1411/history/lessons/all accounting, activates, then ONE verified existing @task C119 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1539. No reviewer activation/dispatch.
C118 CLOSED PARTIAL finalr2 at 6/10 preserved; C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1539, "iteration_id": "Iteration1539", "cycle_id": "RE-C120", "started_utc": "2026-11-02T00:45:16.272954+00:00"} -->

<!-- re-report {"iteration": 1539, "iteration_id": "Iteration1539", "cycle_id": "RE-C120", "outcome": "completed", "body_sha256": "b8908672abbbf5d8c5d34364691e1488385241ff443fe7a67659a2aa0830a16c"} -->
# Iteration 1539 — RE-C120 r1: the real command table, and the `slava` call

Outcome: COMPLETED (suite 713 → **716 OK**). **Corrects C118 1530.**

## The table

Server.dll registers script commands in two calls:

```
push <id>; push <name ptr>; mov ecx,[0x14088DE0]; call 0x14005E78
push <handler>; push <id>; mov ecx,[0x14088DDC]; call 0x14004D00
```

Scanning that idiom yields **65 commands** (name, id, handler), e.g.

| id | name | handler |
|---|---|---|
| 0x01000004 | D_Say | 0x1403FC10 |
| 0x01000006 | D_Answer | 0x1403FC9C |
| **0x03000004** | **RS_StartDialog** | **0x14041FF0** |
| **0x04000000** | **RS_GetPersonParameterI** | **0x140404F0** |
| 0x04000009 | RS_TestHeroHasPartyName | 0x14041F20 |
| 0x05000008 | RS_GetMoney | 0x14041120 |
| 0x0700000A | RS_GetRandMinMaxI | 0x14041BF8 |

## Correction

C118 1530 claimed there is **no per-NPC start command**. That census matched only
`push <handler>; push <name>; call [eax+4]` — a *different* registry. The CScript
table registers a name class and a handler class separately, and it contains
**`RS_StartDialog` (0x03000004 → 0x14041FF0)**.

Still true: no packaged script in the all-11 census calls it for Земфира, so her
entry remains placement/cache-driven *in the packaged content* — but the
script-visible trigger exists.

## What `slava` is

In `scripts\dialogs\l2_1\l2_2.p72_alfey.d72.age.cs` (nodes 1418 and 1580):

```
slava = RS_GetPersonParameterI("Hero", "REPUTATION")
```

The handler 0x140404F0 looks the person up via 0x1402914C and compares the second
argument against **EXPERIENCE, REPUTATION, INTELLIGENCE, WISDOM, STRENGTH,
CONSTITUTION, DEXTERITY, LUCK, PERCEPTION, MAXIMUM LIFE, ENERGY**.

So `slava` is written from the hero's REPUTATION parameter — consistent with C117's
finding that it is a script variable, and it explains the BT_VARS value 47. Not
implemented: the evaluator arm needs a reputation source, and the sheet (51) and
BT_VARS (47) disagree, so the choice is a decision rather than a guess.

## Test

`tests/test_command_table.py` (3 checks, floor 3): the 65 entries with a control,
`RS_StartDialog` present, and **all twelve evaluator constants matched to their
binary names** — a wrong constant silently misreads a graph and no page-level test
would catch it.
<!-- /re-report -->

<!-- re-start {"iteration": 1540, "iteration_id": "Iteration1540", "cycle_id": "RE-C120", "started_utc": "2026-11-02T00:56:36.881856+00:00"} -->

<!-- re-report {"iteration": 1540, "iteration_id": "Iteration1540", "cycle_id": "RE-C120", "outcome": "completed", "body_sha256": "f27cd5cf7da294aea75bed8a78e952957b1e49c453ab56378a0299852c8ee32f"} -->
# Iteration 1540 — RE-C120 r1: the person-parameter getter arm

Outcome: COMPLETED (product change; suite 716 → **717 OK**).

## What the getter really is

`RS_GetPersonParameterI` handler 0x140404F0:

| parameter | how the value is obtained |
|---|---|
| REPUTATION | person field **+0x6C** via 0x1400CC0C, clamped to [+4, +8] |
| EXPERIENCE | person field **+0x70** via 0x1400CC84, clamped to [0, 500000] |
| LIFE / MAXIMUM LIFE | **computed** through 0x1400C280, not stored |
| the rest | attribute arms |

So the value is **per-actor**, not the packaged template sheet — and the sheet's
`Default` block really does carry reputation 0 and experience 0. A helper that
derived the value from that sheet would have fabricated it; it was written, caught
and **deleted before commit**.

## Product

- `cs_dialogue.evaluate_supported_dialogue(..., person_parameters=None)` accepts
  `0x04000000`, requires the owner to be the hero, requires a finite numeric value,
  writes it to the named variable and continues.
- New `dialogue_entry.placed_dialogue_page(pak_scripts, entry, save_rows,
  person_parameters=None, ...)` — the generic page for **any** placed person.

## Effect

| measure | before | after |
|---|---|---|
| distinct placed graphs producing a page | 252/358 | **290/358** |
| person rows producing a page | 730/863 | **778/863** |

Supplied value: `REPUTATION` = the save's own `slava` (47.0) — the number that same
getter wrote when the save was taken. The `slava` refusal is gone; the next blockers
are `money` 29 rows, `item` 17, unsupported predicate operands 8, `dlg2` 7.

## Tests

New check pins 290 / 778 / "no `slava` refusal" / `money` = 29 / hold-out total. The
earlier coverage test now expects the arm's fail-closed message when no parameter
source is given. Suite **717 OK**, floor 8.
<!-- /re-report -->

<!-- re-start {"iteration": 1541, "iteration_id": "Iteration1541", "cycle_id": "RE-C120", "started_utc": "2026-11-02T01:08:21.036395+00:00"} -->

<!-- re-report {"iteration": 1541, "iteration_id": "Iteration1541", "cycle_id": "RE-C120", "outcome": "completed", "body_sha256": "06132c1af638d9833857ea37f9da6b8a527a5125092412a908284e1d8b3191bc"} -->
# Iteration 1541 — RE-C120 r1: the item arms reduce to one missing input

Outcome: COMPLETED (analysis; no product change).

## The two handlers

| command | id | handler | body |
|---|---|---|---|
| `RS_TestPersonHasItem` | 0x05000000 | 0x14040144 | resolve person (0x1402914C) → inventory (0x1404BF8C, `[0x14088DF8]`, person+0x10) → count (0x1404C574); returns **1.0** if positive, else 0.0 |
| `RS_GetItemCountI` | 0x05000002 | 0x14040D40 | same chain, returns the **count** as int→float |

Both are a count of one item name in one person's inventory.

## What the packaged graphs ask

- `money = RS_GetItemCountI("Hero", "MON_1_0_1")` — **money is the coin-item count**, not a separate purse.
- `item = RS_TestPersonHasItem(person, item_name)`.

| measure | value |
|---|---|
| item calls | **629** |
| graphs touching them | **178** of 358 |
| on the hero | 602 |
| distinct item names | **116** |
| top names | `MON_1_0_1` 287, `QST_1_0_159` 21, `QST_1_0_9` 14, `QST_1_0_95` 14, `ARM_1_08_2` 12 |

## The missing input

One map: **hero inventory count by tech name** (116 names). It needs a BT_HERO
item-list decode, which the port does not have — its inventory API is the
current-owner runtime, not a saved-count map. Implementing the arms before that
would mean inventing counts, so the arms stay unimplemented and fail closed.

This is the next lever: the arms gate 178 of 358 placed graphs and the largest two
hold-outs (`money` 29 rows, `item` 17 rows).
<!-- /re-report -->
