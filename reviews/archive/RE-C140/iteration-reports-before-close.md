<!-- re-reports {"cycle_id":"RE-C140","revision":1,"review_baseline":1603,"N":3} -->

# Active autonomous RE iteration reports

C140 r1/G3/N3 (one recorded placed move as a real current-owner record with packaged weight in carried_weight), baseline 1603, review baseline 1603; counted 0/10, interval 0/3, next 1604/review by 1607, hard 10. r1 inputs of C139 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C139/task-plan-r1.md`, all three reports `reviews/archive/RE-C139/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C139/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C139-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1601 COMPLETED, 1602 COMPLETED, 1603 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C139 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1601 applied ONE recorded effect to the Hero counts consumer l4_2/5546 money 64846→64847.0 through the viewer, suite 784 OK; 1602 named the applied effect in the inventory caption with the consumer count, suite 785 OK; 1603 pinned 6 applied/4 changed/0 refused with four named anchors, suite 786 OK; record-side owner refuses the corpus shapes by a measured gate; seven ceiling starts unused).
Review: reviews/review-RE-C139-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C139/.
Recovery: `reviews/transitions/RE-C139-r1-to-RE-C140.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C139-r1-to-RE-C140.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1603 preserving 1601-1603/1411/history/lessons/all accounting, activates, then ONE verified existing @task C139 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1604. No reviewer activation/dispatch.
C138 CLOSED COMPLETED finalr1 at 3/10 preserved; C137 CLOSED COMPLETED finalr1 at 3/10 preserved; C136 CLOSED COMPLETED finalr1 at 3/10 preserved; C135 CLOSED COMPLETED finalr1 at 3/10 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1604, "iteration_id": "Iteration1604", "cycle_id": "RE-C140", "started_utc": "2026-11-03T16:16:47.926916+00:00"} -->

<!-- re-report {"iteration": 1604, "iteration_id": "Iteration1604", "cycle_id": "RE-C140", "outcome": "completed", "body_sha256": "308983cb93438c5d5253f8990f72f1c35f305db73a7326074165f2219964cd10"} -->
# Iteration1604 — RE-C140 r1 (a recorded move becomes a real record)

Intended: turn one recorded placed move into a real `CurrentInventory` record whose packaged
weight participates in `carried_weight`.

Actual:
- `inventory.apply_person_item_moves(binding, commands, sdb_pak, items_pak)` is a **second
  path**, deliberately distinct from `apply_person_item_commands`. The latter models the
  fresh-branch cap-one grant and requires exactly kind 0x19 / flags 0x28 / limit 1; a dialogue
  move carries no such restriction, and its record's header is the **packaged template's** own
  three fields — the same fields, read from `items\data\<ref>.itm` instead of pinned to one
  triple. Nothing is invented: an unknown name, an identity mismatch or an unparseable template
  refuses.
- anchor `l10_1` (210,125) reply 7629: `SWR_1_02_1` (532) becomes
  `CurrentItem(kind=0x00, reference=532, amount=1, raw_flags=0x84, stack_limit=1)` and
  `carried_weight` goes **0 → 20** native units (2.0 kg). A second identical move merges
  (amount 2) instead of duplicating; removing 2 empties the record; removing what the owner does
  not carry refuses.
- template census: SWR_1_02_1 `(0x00, 0x84, 1)` w20, SWR_2_14_1 `(0x00, 0xA5, 1)` w50,
  MON_1_0_1 `(0x12, 0xC0000000, 100000000)` w0, QST_1_0_39 `(0x19, 0x80000028, 1)` w1.
- the viewer's reply handler applies the moves to `state['current_person_owner']` and clears the
  stale carried weight so the inventory detail recomputes it.
- one fixture gap of my own: the test class had no `items` pak, added to `setUpClass`.
- verification: suite **787 OK** (was 786), floor 18 → 19, `--slice` unchanged, evaluator
  splits unchanged.
<!-- /re-report -->

<!-- re-start {"iteration": 1605, "iteration_id": "Iteration1605", "cycle_id": "RE-C140", "started_utc": "2026-11-03T16:47:36.953402+00:00"} -->

<!-- re-report {"iteration": 1605, "iteration_id": "Iteration1605", "cycle_id": "RE-C140", "outcome": "completed", "body_sha256": "31f4c631cecf9a675e66b45253b24af4188842054eef9ecb24712f5f83fd7667"} -->
# Iteration1605 — RE-C140 r1 (the caption shows the record and the carried weight)

Intended: make the record detail and the carried total visible in the inventory caption.

Actual:
- `placed_dialogue.placed_effect_caption(commands, counts, carried=None)` now appends
  `Carried weight: 20 native unit(s) (2.0 kg)` after the effect and count text, so one line
  states what moved, what the count query answers, and what the owner now carries.
- the viewer computes that total from the updated binding through `inventory.carried_weight`
  when `state['carried_weight_units']` is absent, and caches it; a missing or corrupt weight
  source leaves it unstated rather than showing a partial total.
- one defect of my own, caught by the first run: the function's existing `(name now value)`
  text had a local named `carried`, which shadowed the new parameter and produced
  `TypeError: unsupported operand type(s) for /: 'str' and 'float'`. Renamed to `counts_text`.
- verification: suite **787 OK**, `--slice` unchanged, evaluator splits unchanged.
<!-- /re-report -->

<!-- re-start {"iteration": 1606, "iteration_id": "Iteration1606", "cycle_id": "RE-C140", "started_utc": "2026-11-03T17:16:11.057958+00:00"} -->

<!-- re-report {"iteration": 1606, "iteration_id": "Iteration1606", "cycle_id": "RE-C140", "outcome": "completed", "body_sha256": "e53685139e2997a5fe369dafb0919e733cf55dc4df058d26bfd374f388e60cb5"} -->
# Iteration1606 — RE-C140 r1 (the live caption consumer, exercised)

Intended: confirm the caption renders the record and the carried weight on the real consumer
path, not only in a helper's unit test.

Actual:
- the caption block was a nested closure inside the viewer's `main`, so it could not be
  exercised at all. It now lives at module level as `input_play.placed_effect_text(state)`,
  and the caption calls exactly that function.
- exercised directly:
  `'Placed dialogue item effects applied to the Hero: SWR_1_02_1 +1. (SWR_1_02_1 now 1).
  Carried weight: 20 native unit(s) (2.0 kg).\n'`, with `state['carried_weight_units']`
  filled from `None` to **20** — the weight comes from the packaged per-item weight through
  the real record created in 1604, not from a constant.
- with no applied effect the helper returns `''`, so a stale line cannot appear.
- verification: suite **788 OK** (was 787), floor 19 → 20, `--slice` unchanged, evaluator
  splits unchanged.

Interval 3/3: review due at this boundary.
<!-- /re-report -->
