<!-- re-reports {"cycle_id":"RE-C118","revision":2,"review_baseline":1532,"N":3} -->

# Active autonomous RE iteration reports

C118 r2/G2/N3 (dialogue entry via level placement), original baseline 1529, review baseline 1532; counted 3/10 (1530-1532), interval 0/3, next 1533/review by 1535, hard 10. r1 inputs archived BEFORE the in-cycle revision: superseded r1 plan `reviews/archive/RE-C118/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C118/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C118/revision1-closure.json` (cycle_closed:false). Review: `reviews/review-RE-C118-r1.md` (extend_budget, same cycle). Prior C117 inputs archived BEFORE the genuine-cycle initialization: final r2 plan `reviews/archive/RE-C117/task-plan-r2.md`, ALL SIX reports `reviews/archive/RE-C117/iteration-reports.md`, closure `reviews/archive/RE-C117/closure.json`. C117 r1 inputs archived BEFORE the same-cycle revision: superseded r1 plan `reviews/archive/RE-C117/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C117/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C117/revision1-closure.json` (cycle_closed:false).
C117 CLOSED PARTIAL finalr2 at 6/10, acceptance_met:false (r1: 1524 census plus reputation closure, 1525 latency proof, 1526 PROVEN_STATIC tag-15 sense; r2: 1527 order verdict by experiment with tags 14/15 refused, 1528 trigger source with fired controls, 1529 in-tree pin; suite 700 OK with floor 16; scripted-trigger entry unbound).
Review: reviews/review-RE-C117-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C117/.
Recovery: `reviews/transitions/RE-C117-to-RE-C118.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C117-to-RE-C118.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1529 preserving 1524-1529/1411/history/lessons/all accounting, activates, then ONE verified existing @task C117 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1530. No reviewer activation/dispatch.
C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL, C104 COMPLETED, C103 PARTIAL, C102 COMPLETED, C101 PARTIAL, C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1530, "iteration_id": "Iteration1530", "cycle_id": "RE-C118", "started_utc": "2026-11-01T22:41:22.154071+00:00"} -->

<!-- re-report {"iteration": 1530, "iteration_id": "Iteration1530", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "ca5ea9bcabe4c51fd215132066bb1b988f0088aa89e3090df871b00a973c6e83"} -->
# Iteration 1530 — RE-C118 r1: the command registry and the dialogue cache

Outcome: COMPLETED (registry censused; the entry is placement-driven; no product
change).

## Registry census

Recognising the registration idiom `push <handler>; push <name>; call [eax+4]` in
the linear sweep and resolving each name string gives **20 commands**:

| name | handler |
|---|---|
| ch_give | 0x1400F7E0 |
| ch_money | 0x1400F028 |
| ch_add_exp | 0x1400F6A0 |
| ch_god | 0x1400F428 |
| ch_all_skill | 0x1400F530 |
| use_all_magic | 0x1400F14C |
| ap_set_route | 0x1400F72C |
| attach_to_person | 0x1400F700 |
| distance_attack | 0x1400F370 |
| fire_start | 0x1400EFA0 |
| fire_stop | 0x1400FB04 |
| set_tb_mode | 0x1400FAF4 |
| game_save | 0x1400EAA0 |
| set_speed | 0x1400E5C8 |
| add_ally | 0x1400EB1C |
| cache_all_dialogs | 0x1400E948 |
| transition | 0x1400E0FC |
| add_person | 0x1400E22C |
| del_person | 0x1400E2A0 |
| kill_person | 0x1400E438 |

## Dialogue paths

The literal `scripts\dialogs` (0x1408DEF8) has exactly three code xrefs:
`0x1400E86B` inside **kill_person**, and `0x1400E9AB` / `0x1400EA33` inside
**cache_all_dialogs**.

## Reading

Dialogues are built into a cache at startup (`cache_all_dialogs`) and evicted when a
person dies (`kill_person`). There is **no per-NPC "start dialogue" command** in the
registry — so the entry into a person's graph is **placement-driven**: the level SEF
person record's `scr_dialog` names the member and the cached graph is used. That
explains the all-11 command census finding no Zemfira or D143 call, and matches this
cycle's title.
<!-- /re-report -->

<!-- re-start {"iteration": 1531, "iteration_id": "Iteration1531", "cycle_id": "RE-C118", "started_utc": "2026-11-01T22:42:51.292307+00:00"} -->

<!-- re-report {"iteration": 1531, "iteration_id": "Iteration1531", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "78ba5c5b67b64c4e96d4965344664f72da5577fed48a190fd7eff1554ff412ee"} -->
# Iteration 1531 — RE-C118 r1: how large is the placed-dialogue surface?

Outcome: COMPLETED (surface measured; the gap explained; no product change).

## Measurement

| measure | value |
|---|---|
| SEF members in `levels.pak` | 261 |
| person rows | 1427 |
| rows carrying `scr_dialog` | **1245** |
| rows the port's constructor resolves today | **863** |

(Rows repeat across levels, so the 382 unresolved rows are **not** 382 distinct
keys.)

## The bare keys

20 distinct keys appear without a scene qualifier. How many packaged members each
matches:

| candidates | keys |
|---|---|
| 0 | 2 |
| **1** | **10** |
| 2 | 6 |
| 4 | 1 |
| 5 | 1 |

A bare key such as `l81.posilatel.d244.age` ships as 5 members across `l10_1`,
`l11_nap`, `l7_1`, …; `inter_good_guard2.age` as 4.

## Why they fail

`dialogue_member_for_key` **requires** a scene-qualified key — it rejects a key
without a backslash — so a bare SEF key is refused by construction, not because the
data is missing.

## Conclusion

The placement-driven entry is real and large (1,245 keys) and the port reaches 863
of those rows today. The rest are addressable in principle but need a scene rule: a
unique-match fallback would settle **10 of the 20** bare keys and must fail closed
on the ambiguous remainder.
<!-- /re-report -->

<!-- re-start {"iteration": 1532, "iteration_id": "Iteration1532", "cycle_id": "RE-C118", "started_utc": "2026-11-01T22:44:25.571513+00:00"} -->

<!-- re-report {"iteration": 1532, "iteration_id": "Iteration1532", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "d856a88fae9261ddaa2531efb09379f06b1ab0630f22c78ad320bd3ae0d537a7"} -->
# Iteration 1532 — RE-C118 r1: the placement surface is pinned

Outcome: COMPLETED (new self-checking corpus test; suite 703 OK).

## The test — `tests/test_dialogue_placement.py` (3 checks)

1. **Control:** the SEF walk must actually see people — a blind scan reporting zero
   rows cannot pass the rest.
2. **Measured surface:** 1,427 person rows, **1,245** carrying a dialogue key,
   **863** resolved by the port's constructor, **20** distinct bare keys.
3. **Bare-key split** `{0: 2, 1: 10, 2: 6, 4: 1, 5: 1}`, plus the assertion that
   `dialogue_member_for_key` **raises** on those keys instead of guessing a scene.

## Why

1531 measured the surface out-of-tree. The pin makes it a regression guard on both
the packaged data and the port's constructor: a repack, or a constructor change
that silently drops or invents reachable dialogues, now fails here instead of
surfacing as "this NPC does nothing".

## Suite

700 → **703 tests OK**; floor `'test_dialogue_placement.py': 3` registered.
<!-- /re-report -->

<!-- re-start {"iteration": 1533, "iteration_id": "Iteration1533", "cycle_id": "RE-C118", "started_utc": "2026-11-01T23:06:52.699934+00:00"} -->

<!-- re-report {"iteration": 1533, "iteration_id": "Iteration1533", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "9c58f2637b96e7ab9201e8ce4ea2bbfe927f3389e83b2514c1ebbd1de72f02c8"} -->
# Iteration 1533 — RE-C118 r2: one entry candidate and the collision census

Outcome: COMPLETED (r1's deferred acceptance item delivered; no product change).

## Candidate

The entry candidate is the **level SEF person row**, identified by its position and
carrying its `scr_dialog` key. For the port's own case:

| field | value |
|---|---|
| level | `l2_2_1` |
| name | Земфира |
| key | `zlato_czen_1\l2_1.p143_zemfira.d143.age` |
| position / direction | (110, 63) / DOWN_LEFT |
| unique key in the level | yes |

## Collision census

| measure | value |
|---|---|
| levels with person rows | 261 |
| levels with a duplicated dialogue key | **91** |
| duplicate-key groups | **197** |
| duplicate-position groups | **0** |

`l2_2_1` alone puts `l9_1\inter_rouge2.age` on **five** persons and
`l9_1\inter_rouge1.age` on **three**.

## Reading

A dialogue key is **not** a unique speaker identifier — generic NPCs share one key.
Positions are unique in **every** level, so placement can identify the speaker while
the key only names the graph. Any future multi-NPC entry must therefore key on the
placed row, not on the dialogue key.

Bonus: the same level carries a bare-key person (`l81.posilatel.d244.age`, the
Танцовщица) — the 1531 bare-key case inside the port's own level.
<!-- /re-report -->

<!-- re-start {"iteration": 1534, "iteration_id": "Iteration1534", "cycle_id": "RE-C118", "started_utc": "2026-11-01T23:08:15.386300+00:00"} -->

<!-- re-report {"iteration": 1534, "iteration_id": "Iteration1534", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "0d1e6242bd4b160d174b2cef7521526fbbd88f0ee4c551a55f81a43eda783381"} -->
# Iteration 1534 — RE-C118 r2: the placement-identity rule is pinned

Outcome: COMPLETED (suite 703 → **705 OK**).

## Added to `tests/test_dialogue_placement.py` (3 → 5 checks)

1. **`test_a_position_identifies_the_speaker_and_a_key_does_not`** — pins the census:
   261 levels, **91** with a duplicated dialogue key, **197** duplicate-key groups,
   **0** duplicate-position groups, and asserts `dup_groups > 0` as the control that
   keys really do collide (a unique-key repack must not pass silently).
2. **`test_zemfiras_placement_row_is_identified_by_position`** — exactly one row for
   `zlato_czen_1\l2_1.p143_zemfira.d143.age` in `l2_2_1`, at position (110, 63),
   display name checked.

## Why

Any future multi-NPC entry has to key on the placed row. If a repack ever makes
positions collide, or makes the keys unique, this test fails instead of leaving the
design rule silently wrong.

## Suite

**705 tests OK**; floor raised `'test_dialogue_placement.py': 5`.
<!-- /re-report -->

<!-- re-start {"iteration": 1535, "iteration_id": "Iteration1535", "cycle_id": "RE-C118", "started_utc": "2026-11-01T23:17:02.403495+00:00"} -->

<!-- re-report {"iteration": 1535, "iteration_id": "Iteration1535", "cycle_id": "RE-C118", "outcome": "completed", "body_sha256": "83610a7f4d5b05b4749b04a65333d643ab9e072b877285aa295777571cf466e6"} -->
# Iteration 1535 — RE-C118 r2: the port's entry must be the placed row

Outcome: COMPLETED (suite 705 → **707 OK**).

## Gap

`authored_dialogue` — the function that turns a level person record into the port's
dialogue entry — had **no test at all**. Nothing checked that the person the port
enters is the row the level actually places, which is the entire claim of a
placement-driven entry.

## Two checks added to `tests/test_zemfira_entry.py` (16 → 18)

1. **`test_the_entry_is_the_placed_level_row`** — the entry's person id and
   `scr_dialog` key are the constants, the shared key rule and the entry's own
   constructor both name the packaged member, and the two agree.
2. **`test_a_level_without_the_person_fails_closed`** — requesting the entry in
   `l10_1`, which does not place her, raises `DialogueEntryError` instead of
   returning some other row.

## Suite

**707 tests OK**; floor raised `'test_zemfira_entry.py': 18`.
<!-- /re-report -->
