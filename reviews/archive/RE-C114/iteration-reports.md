<!-- re-reports {"cycle_id":"RE-C114","revision":2,"review_baseline":1511,"N":3} -->

# Active autonomous RE iteration reports

C114 r2/G2/N3 (registry-anchored), original baseline 1508, review baseline 1511; counted 3/10 (1509,1510,1511), interval 0/3, next 1512/review by 1514, hard 10. Prior C113 inputs archived BEFORE the genuine-cycle initialization: final r3 plan `reviews/archive/RE-C113/task-plan-r3.md`, ALL NINE reports `reviews/archive/RE-C113/iteration-reports.md`, closure `reviews/archive/RE-C113/closure.json`. C114 r1 inputs archived BEFORE this same-cycle extension: superseded r1 plan `reviews/archive/RE-C114/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C114/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C114/revision1-closure.json` (cycle_closed:false).
C114 r1 review `reviews/review-RE-C114-r1.md` (extend_budget, cycle remains open): 1509 initializer map (`0x1405CBF0`, file service `0x140891BC`, registry object `0x14088DFC`, indirect invocation unresolved); 1510 dense UID space 0..1847 with code-side tech names; 1511 XOR-0xAA name tables joined to bracelet inventory (`wpn_gun` generic item class, 64,846 excepted); serializer VA, keyed-record join, exceptions and class-129 51-entry open; zero product change; zero defects. Same outcome extended — next slice is the code-side UID-to-class table, then remaining `sdb` tables, then the exception. C113 CLOSED PARTIAL finalr3 at 9/10, acceptance_met:false (r1: 1500 byte-aligned 21-record correction with 47 under two keys, 1501 entry grammar with nine owner blocks and the class-129 51-entry, 1502 196-byte block array with the 64,846 flag; r2: 1503 227 byte-aligned headers with header+20 adjacency, 1504 field-two refutation with the wpn_gun tail and two hex corrections, 1505 129/131 grammar over the single-class wpn_gun inventory; r3: 1506 descriptor/class binding with the 1499 array join and copy map, 1507 array-maintenance characterization with the entry-class scan honestly inconclusive, 1508 item-by-UID semantics from the destructor chain with the g_pItemTechName registry and Erasing string; serializer VA, keyed-B offsets/inputs, exceptions and the class-129 51-entry open; zero product change; zero defects; one ceiling start unused). No r4.
Review: reviews/review-RE-C114-r1.md.
Archives: C113 inputs in `reviews/archive/RE-C113/`; C114 r1 inputs in `reviews/archive/RE-C114/` (cycle_closed:false).
Recovery: `reviews/transitions/RE-C114-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST: `reviews/transitions/RE-C114-r1-to-r2.json`.
Default verifies authentic bridge/verify-revision, preserves 1509–1511 canonical COMPLETED bodies, Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT at 1511, then revises to r2. No REPORTS reset, no cycle activation, no reporter.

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

<!-- re-start {"iteration": 1512, "iteration_id": "Iteration1512", "cycle_id": "RE-C114", "started_utc": "2026-11-01T19:56:13.559369+00:00"} -->

<!-- re-report {"iteration": 1512, "iteration_id": "Iteration1512", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "5cc1415142dd966faed40d2b9ef833706258b16864cabe9b9c409b1d4724b2ee"} -->
# Iteration 1512 — RE-C114 r2: the 47/51 join to item instances

Outcome: COMPLETED (both values are bracelet properties; the reputation
identification is withdrawn; no product change).

## What was found

227 blocks parsed (byte-aligned headers, entries walked from header+20 while
entry-shaped). Two blocks carry the values of interest, and both are the **same
item type**:

| block | item id | uid | tech | entries |
|---|---|---|---|---|
| 27200 | 10247 | 1 | `BRL_1_01_2` | `(6, 51, 3, class 129)`, `(-1, 47, 25, class 65)` |
| 31637 | 10251 | 1 | `BRL_1_01_2` | `(-1, 47, 20, class 65)` |

The class-65 key-20 entries across instances hold 42/43/44/46/47 — a range
consistent with a per-instance item property.

## Supersession

1501/1505 read the stored 47 as the displayed hero reputation. Both 47 and 51 are
**properties of bracelet instances**, with different classes (129 vs 65) and keys
(3 vs 25/20). The fact that 47 is stored outside the hero root record stands; the
**identification with the character-screen reputation does not**.

Consequence: the character-screen 47 and the stored 47 share a value but not a
source. The C107/C108 puzzle is re-framed — the item entry is explained, the
screen value is not.
<!-- /re-report -->

<!-- re-start {"iteration": 1513, "iteration_id": "Iteration1513", "cycle_id": "RE-C114", "started_utc": "2026-11-01T19:59:52.107535+00:00"} -->

<!-- re-report {"iteration": 1513, "iteration_id": "Iteration1513", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "25f617110a71769c5520a3e9fc09e9ba2dd0d717e9d8504d6d1005605ca81625"} -->
# Iteration 1513 — RE-C114 r2: property-entry statistics

Outcome: COMPLETED (entries exist for only two item types; the (class, key) space
is small; no product change).

## Scope

227 declared blocks, but only **26** carry an entry list (matching 1503), and
those belong to **two** item types:

| uid | tech | classes |
|---|---|---|
| 1 | `BRL_1_01_2` | 65 ×48, 129 ×11, 68 ×2, 11 ×2 |
| 4 | `BRL_1_01_2_3` | 65 ×1 |

## (class, key) space — 29 distinct pairs

| class | key | n | value range |
|---|---|---|---|
| 65 | 2 | 16 | 3..43 |
| 65 | 20 | 6 | 36..47 |
| 65 | 1 | 5 | 6..27 |
| 65 | 5 | 3 | 27..29 |
| 65 | 25 | 3 | 42..47 |
| 65 | 29 | 3 | 20..29 |
| 65 | 40 | 2 | 23..24 |
| 65 | 3 | 2 | 11..27 |
| 129 | 3 | 2 | 31..51 |
| 11 | 9 | 2 | 1125 (constant) |
| 129 | 15 | 2 | 22..33 |

Singletons: `(129, −35)`, `(129, 18)`, `(65, −10)`, `(65, 6)`.

## Reading

Class 65 dominates (58 of 64 entries) with small integer ranges at keys 2/20/1/25 —
per-instance properties. Class 129 is rare (11) and carries a single large value
(51) at key 3. Class 11 appears only at key 9 with the constant 1125.

The key space includes negative values (−35, −10), so keys are signed identifiers,
not array indices.
<!-- /re-report -->

<!-- re-start {"iteration": 1514, "iteration_id": "Iteration1514", "cycle_id": "RE-C114", "started_utc": "2026-11-01T20:00:40.323471+00:00"} -->

<!-- re-report {"iteration": 1514, "iteration_id": "Iteration1514", "cycle_id": "RE-C114", "outcome": "completed", "body_sha256": "8b3479a090079eb1043ba158f2106cedea39875ef4139199af51fd574966eae7"} -->
# Iteration 1514 — RE-C114 r2: the sdb content layer decodes completely

Outcome: COMPLETED (45 of 45 tables, 21,518 records, two container variants; no
product change).

## Two variants

| variant | detection | records start | encoding |
|---|---|---|---|
| plaintext | ASCII magic `SDB ` | offset **4** | cp1251 |
| xor | no magic | offset 0 | XOR **0xAA** |

Both use `[u32 uid][u32 len][len bytes]`.

## Coverage

**45 of 45** tables parse, **0 unparsed**, **21,518** records.

| table | variant | records |
|---|---|---|
| `sdb\dialogs\dialogsphrases.sdb` | plaintext | 12022 |
| `sdb\items\descriptions.sdb` | xor | 1848 |
| `sdb\items\lit_names.sdb` | xor | 1848 |
| `sdb\items\tech_names.sdb` | xor | 1848 |
| `sdb\diary\single_quest_lit.sdb` | plaintext | 555 |
| `sdb\diary\single_quest_tech.sdb` | plaintext | 555 |
| `sdb\user_interface.sdb` | plaintext | 310 |
| `sdb\skills\recipe_smith.sdb` | xor | 284 |

## Correction recorded

An earlier attempt in this iteration used record offsets 8/12 and reported 28
tables as unparseable. The control (trying all 256 XOR keys, which found none)
showed the failure was an **offset error**, not a different format: the
magic-bearing tables are plaintext with records starting at offset **4**.

Examples: `sdb\hero.sdb` uid 0 = «Сломана Левая Нога»; `body_parts_lit.sdb` uid 0
= «голова»; `cities_lit.sdb` uid 0 = «Хварунг».
<!-- /re-report -->
