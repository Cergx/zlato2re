<!-- re-reports {"cycle_id":"RE-C130","revision":1,"review_baseline":1573,"N":3} -->

# Active autonomous RE iteration reports

C130 r1/G2/N3 (command-id-0 call operands via the predicate-operand path), baseline 1573, review baseline 1573; counted 0/10, interval 0/3, next 1574/review by 1577, hard 10. r1 inputs of C129 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C129/task-plan-r1.md`, all three reports `reviews/archive/RE-C129/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C129/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C129-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1571 COMPLETED, 1572 COMPLETED, 1573 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C129 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1571 inline call operands with desperados join, suite 752 OK; 1572 tag-21 literals with corpus 340/840, suite 753 OK; 1573 tags 6/8 less-than with leader join, suite 754 OK; seven ceiling starts unused).
Review: reviews/review-RE-C129-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C129/.
Recovery: `reviews/transitions/RE-C129-r1-to-RE-C130.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C129-r1-to-RE-C130.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1573 preserving 1571-1573/1411/history/lessons/all accounting, activates, then ONE verified existing @task C129 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1574. No reviewer activation/dispatch.
C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1574, "iteration_id": "Iteration1574", "cycle_id": "RE-C130", "started_utc": "2026-11-02T21:16:38.627831+00:00"} -->

<!-- re-report {"iteration": 1574, "iteration_id": "Iteration1574", "cycle_id": "RE-C130", "outcome": "completed", "body_sha256": "9748a76f5fef35a84269d127dcb7caab52d5f55a1d19043c7e626b7dcdacbe31"} -->
# Iteration1574 — RE-C130 r1 (unregistered command id)

Intended: bind the command-id-0 predicate operands with a registry answer, or
record why they stay refused.

Actual (static binding + product change + tests):
- native dispatch: `FUN_1403A010` case **0x30** (tag 48) calls
  `FUN_14039888(*(double *)(node+0x40), node)`; that executor truncates the id,
  looks it up in `[0x14088DDC]` through **0x14004F14** and runs the handler only on
  a hit. The miss path at **0x140398ED** loads the double at **0x14090530 = 0.0**.
- the 65 registered ids start at `0x1000000`, so id 0 is a genuine registry miss;
  **51** packaged tag-48 nodes carry id 0 across 7 members.
- product: `_operand_value` returns 0.0 for id 0 and still refuses any other
  unsupported id; `_predicate` now handles a tag-48 child **before** the
  0x10/0x14 link requirement (a call child has no such links) and reads it as
  `value != 0`.
- effect: `l4_2.p312_near_vine_guardian` now reaches its own page **3128**
  (replies 3129, 3130) instead of raising `incomplete dialogue predicate`.
- measured corpus: unchanged (256/736, 295/785, 337/837, 340/840) because the
  guardian graph is not a placed entry; the gain is a packaged graph that now
  evaluates. No pin moved.
- verification: 2 new tests, 66 targeted tests OK, full suite **756 OK** (was
  754), floors 42/24.

Next (1575): the remaining `unsupported call result target 'item'` (two graphs) and
the non-hero item owner, or whatever the review selects.
<!-- /re-report -->

<!-- re-start {"iteration": 1575, "iteration_id": "Iteration1575", "cycle_id": "RE-C130", "started_utc": "2026-11-02T21:27:44.230763+00:00"} -->

<!-- re-report {"iteration": 1575, "iteration_id": "Iteration1575", "cycle_id": "RE-C130", "outcome": "completed", "body_sha256": "489c9b17f20d188fc24c927ce43ba3dbf1515bf36533f7e9803a7ecebb5437ef"} -->
# Iteration1575 — RE-C130 r1 (party-name gate target)

Intended: bind the remaining `unsupported call result target 'item'` hold-outs.

Actual (static binding + product change + tests):
- the `item`-target graphs call **`RS_TestHeroHasPartyName` 0x04000009**
  (handler 0x14041F20), not an item command. The handler pushes **3** to the
  argument check (`0x14041F31` → `0x14038C6C`) and returns the double at
  **0x14091560 = 0.0** when the count differs.
- every packaged call passes **one** string (`L0.A40(b)_Sheep2`), so the native
  gate always fails and the answer is 0.0. The port now accepts the command with
  that measured rule; a three-argument call would raise instead of guessing the
  comparison against the party list.
- effect: `l5_1 (216,65)` `l5_1.p371_skotik.d371` now reaches page **2642**
  (reply 16306) instead of stopping at the target refusal; corpus 337/837 →
  **338/838**, and with dialog enabled 340/840 → **342/842** (failures 12 → 10).
  The pins were updated with that cause.
- still refused: four graphs read an item count for a non-hero actor
  (`L11.P528_Hustler`, `L7_1.P419_Radar_Seller`, `L7_1.P184_Garun`,
  `L8_1.P487_Mines_Boss`); the port only reads the hero's wallet and no
  save-derived source for those actors is established.
- verification: one synthetic test, 67 targeted tests OK, full suite **757 OK**
  (was 756), floor 42 → 43.

Next (1576): the non-hero item-owner class, which needs a save-derived actor
inventory source or a recorded reason it stays refused.
<!-- /re-report -->

<!-- re-start {"iteration": 1576, "iteration_id": "Iteration1576", "cycle_id": "RE-C130", "started_utc": "2026-11-02T21:39:27.338265+00:00"} -->

<!-- re-report {"iteration": 1576, "iteration_id": "Iteration1576", "cycle_id": "RE-C130", "outcome": "completed", "body_sha256": "93699f717141374794d25adff84c939bee949fef9fe440baeda843fb342027df"} -->
# Iteration1576 — RE-C130 r1 (non-hero item owners: recorded reason)

Intended: bind the non-hero item-owner class or record the anchor-scoped reason.

Actual (research + guard test, no behaviour change):
- four placed rows read an item count for a non-hero actor: `l11_2 (74,66)`
  `L11.P528_Hustler`, `l7_1 (114,78)` `L7_1.P419_Radar_Seller`,
  `l7_2 (152,84)` `L7_1.P184_Garun`, `l8_1_1 (38,41)` `L8_1.P487_Mines_Boss`.
- natively the handlers resolve the person through the world lookup `0x1402914C`
  and read that actor's inventory through `0x1404BF8C` with `person+0x10`
  (the C120/C121 chain).
- the port's save reader decodes only the hero: `load_hero_wallet` reads count
  references at `+0xa8` and amounts at `+0xb0` of the hero record; there is no
  per-actor inventory decode, so the value is not derivable from the save as the
  port reads it.
- therefore the named refusal `item owner %r is not the hero` stays, and a new
  test pins all four rows — a future widening (or a silent invention) becomes
  visible.
- verification: 68 targeted tests OK, full suite **758 OK** (was 757), floor
  24 -> 25.

Interval now 3/3: review due at this boundary.
<!-- /re-report -->
