<!-- re-reports {"cycle_id":"RE-C114","revision":1,"review_baseline":1508,"N":3} -->

# Active autonomous RE iteration reports

C114 r1/G2/N3 (registry-anchored), original baseline 1508, review baseline 1508; counted 0/10, interval 0/3, next 1509/review by 1511, hard 10. Prior C113 inputs archived BEFORE the genuine-cycle initialization: final r3 plan `reviews/archive/RE-C113/task-plan-r3.md`, ALL NINE reports `reviews/archive/RE-C113/iteration-reports.md`, closure `reviews/archive/RE-C113/closure.json`.
C113 CLOSED PARTIAL finalr3 at 9/10, acceptance_met:false (r1: 1500 byte-aligned 21-record correction with 47 under two keys, 1501 entry grammar with nine owner blocks and the class-129 51-entry, 1502 196-byte block array with the 64,846 flag; r2: 1503 227 byte-aligned headers with header+20 adjacency, 1504 field-two refutation with the wpn_gun tail and two hex corrections, 1505 129/131 grammar over the single-class wpn_gun inventory; r3: 1506 descriptor/class binding with the 1499 array join and copy map, 1507 array-maintenance characterization with the entry-class scan honestly inconclusive, 1508 item-by-UID semantics from the destructor chain with the g_pItemTechName registry and Erasing string; serializer VA, keyed-B offsets/inputs, exceptions and the class-129 51-entry open; zero product change; zero defects; one ceiling start unused). No r4.
Review: reviews/review-RE-C113-r3.md.
Archives/closure/reporter inputs: reviews/archive/RE-C113/.
Recovery: reviews/transitions/RE-C113-to-RE-C114.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C113-to-RE-C114.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1508 preserving 1500-1508/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C113 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1509. No reviewer activation/dispatch.

<!-- re-start {"iteration": 1509, "iteration_id": "Iteration1509", "cycle_id": "RE-C114", "started_utc": "2026-11-01T19:22:26.553321+00:00"} -->

<!-- re-report {"iteration": 1509, "iteration_id": "Iteration1509", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "e70b5b5842c119664548df0c79a954bfb9aa26c5c90ab9d5d779c3730a9c92f4"} -->
# Iteration 1509 — RE-C114 r1: the service initializer

Outcome: COMPLETED (initializer located, 15 global services mapped; no product
change).

## `0x1405CBF0`

SEH-framed initializer that first stores its first argument into the file service
global, then fills 14 more globals from the init structure in `ecx`:

| destination | source |
|---|---|
| `0x140891BC` | arg 1 — **file/stream service** |
| `0x14088E24` | ebx |
| `0x14088E2C` | esi |
| `0x14088E30` | edi |
| `0x14088E28`, `0x14088E20` | eax |
| `0x14088DE4`, `0x14088DFC`, `0x14088E10`, `0x14088E0C`, `0x14088E08`, `0x14088DF0`, `0x14088DEC` | ecx (init struct +4, +0x10, +0x1c, +0x24, +0x34, +0x40, +0x4c, +0x70, +0x74, +0x84) |
| `0x14088DF4` | edx |
| `0x14088DC4` | eax |

## Relevance

- `0x14088DFC` is the object the `wpn_gun` destructor calls slot `+0x28` on to
  resolve a resource UID.
- `0x140891BC` is the same file/stream service the save writer uses, so the UID
  registry and save I/O share one service object.

## Unresolved

No direct `call 0x1405CBF0` exists in the linear sweep, so the initializer is
invoked indirectly or from outside the module. Recorded as unresolved rather than
assumed.
<!-- /re-report -->

<!-- re-start {"iteration": 1510, "iteration_id": "Iteration1510", "cycle_id": "RE-C114", "started_utc": "2026-11-01T19:26:01.524523+00:00"} -->

<!-- re-report {"iteration": 1510, "iteration_id": "Iteration1510", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "a1d0bad9627e38dd3926986b303e3a2b8a7f4125009e30b467c58104025e047f"} -->
# Iteration 1510 — RE-C114 r1: the item UID resource space

Outcome: COMPLETED (UID space located and characterised; tech names are code-side;
no product change).

## Package

`Data/items.pak` holds 3,786 members, of which **1,848** are item resources named
`items\data\<uid>.itm`.

## UID space

UIDs run **0..1847 densely**, so the UID at instance `+0xa8` indexes a complete
0-based item resource table.

## Sample record (UID 100, 152 bytes)

```
[4][100][0x10][0x8C][1]
[0x1B] "puppet\Amulets\kamen\00.bmp"     ; 27 chars, length matches exactly
[0x15] "T_AMULET\Kamen\00.bmp"
```

A resource definition carrying model/texture paths — not gameplay stats.

## Tech names are code-side

All 1,848 `items\data\*.itm` members were decompressed and searched for
`wpn_gun`: **0 hits**. The class/tech name lives in code (the descriptor string at
`0x1409224C`); the resources carry only paths.
<!-- /re-report -->

<!-- re-start {"iteration": 1511, "iteration_id": "Iteration1511", "cycle_id": "RE-C114", "started_utc": "2026-11-01T19:32:33.226968+00:00"} -->

<!-- re-report {"iteration": 1511, "iteration_id": "Iteration1511", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "8c8e2e16a7b9d76d6c1294dfc7f8691f990c69446d7d263b44deda3e0f7c2c74"} -->
# Iteration 1511 — RE-C114 r1: item name tables decoded

Outcome: COMPLETED (both name tables decoded; the block's second field is an item
UID naming bracelet entries; no product change).

## Tables

| file | size | entries |
|---|---|---|
| `sdb\items\tech_names.sdb` | 39,076 B | 1848 |
| `sdb\items\lit_names.sdb` | 58,608 B | 1848 |

Format: `[u32 uid][u32 len][len bytes XOR 0xAA]`, UIDs **0..1847** — exactly the
1848 `items\data\<uid>.itm` resources from 1510.

Samples:

| uid | tech | lit |
|---|---|---|
| 0 | `BRL_1_01_1` | Сложный каменный браслет |
| 1 | `BRL_1_01_2` | Простой каменный браслет |
| 2 | `BRL_1_01_2_1` | Волшебный каменный браслет |
| 50 | `BRL_1_08_2` | Сложный платиновый браслет |

## Join: block field two is an item UID

The observed values — 1 (×72), 50 (×24), 2 (×14), 3, 20, 6, 5, 10, 25 — all resolve
to bracelet entries (`BRL_1_01_2`, `BRL_1_08_2`, `BRL_1_01_2_1`, …). One header
carries **64,846**, far outside the range, and is recorded as an exception.

## Consequence

The hero body's block array is an inventory of **bracelets**, each block naming its
item type through the UID. The array class `wpn_gun` is the generic item class, not
a weapon-specific type.
<!-- /re-report -->
