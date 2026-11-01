<!-- re-reports {"cycle_id":"RE-C116","revision":1,"review_baseline":1520,"N":3} -->

# Active autonomous RE iteration reports

C116 r1/G2/N3 (dialogue-anchored), baseline 1520, review baseline 1520; counted 0/10, interval 0/3, next 1521/review by 1523, hard 10. Prior C115 inputs archived BEFORE the genuine-cycle initialization: final r2 plan `reviews/archive/RE-C115/task-plan-r2.md`, ALL SIX reports `reviews/archive/RE-C115/iteration-reports.md`, closure `reviews/archive/RE-C115/closure.json`. C115 r1 inputs archived BEFORE the same-cycle extension: superseded r1 plan `reviews/archive/RE-C115/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C115/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C115/revision1-closure.json` (cycle_closed:false).
C115 CLOSED PARTIAL finalr2 at 6/10, acceptance_met:false (r1: 1515 single decoder with XOR-0xAA text-only transform, 1516 corpus test with the measured 27/16/2 split, 1517 inventory on the shared decoder with the 45-table/21,518-record census; r2: 1518 nine Hero-sheet UI labels by explicit tag→key map, 1519 packaged item names in inventory rows, 1520 packaged descriptions in the inspection fallback; suite 696 OK with floor 9; registry tail open; three tables where one was planned — benign over-delivery, closed not extended).
Review: reviews/review-RE-C115-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C115/.
Recovery: `reviews/transitions/RE-C115-to-RE-C116.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C115-to-RE-C116.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1520 preserving 1515-1520/1411/history/lessons/all accounting, activates, then ONE verified existing @task C115 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1521. No reviewer activation/dispatch.
C113 CLOSED PARTIAL finalr3 at 9/10, acceptance_met:false, preserved. C112 CLOSED PARTIAL finalr3 at 8/10 preserved; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL, C104 COMPLETED, C103 PARTIAL, C102 COMPLETED, C101 PARTIAL, C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1521, "iteration_id": "Iteration1521", "cycle_id": "RE-C116", "started_utc": "2026-11-01T21:26:36.505048+00:00"} -->

<!-- re-report {"iteration": 1521, "iteration_id": "Iteration1521", "cycle_id": "RE-C116", "outcome": "completed", "body_sha256": "79063e4274fa62cd973049b305629b2131e2439b3a23d14a1ba2dcfd0c256ef5"} -->
# Iteration 1521 — RE-C116 r1: the named dialogue phrase set, pinned with provenance

Outcome: COMPLETED (the anchor was already met; the phrase table identity is now
pinned too; suite 697 OK).

## The anchor was already satisfied

`tests/test_zemfira_entry.py::test_calculated_initial_page_matches_the_observed_native_page`
already pins phrase key **886**, replies **(892, 6645, 4391)**, all four texts, and
the native oracle `evidence/product-iteration-1049.json`. The visible path
`_calculated_zemfira_page` resolves those keys from
`sdb\dialogs\dialogsphrases.sdb` through `page_text`, which raises when a key does
not resolve. So the cycle's "one named phrase set" already existed — no new
consumer was needed.

## What was actually missing

The pin held the *keys and texts* but not the *table identity*. Added
`test_named_dialogue_phrase_set_resolves_with_provenance` to
`tests/test_sdb_content_layer.py`:

- member digest `2631fbb1d4c3b44e31e37b1ca80c709ed4ebeaf2cbf1cc6922e02acabb798cd5`
  (854,634 bytes);
- the table is plaintext (key 0);
- keys 886/892/6645/4391 resolve to:

| key | text |
|---|---|
| 886 | О чем ты хотел поговорить? |
| 892 | Ни о чем. Пойдем дальше. |
| 6645 | Я хотел, что бы ты подождала меня здесь. |
| 4391 | Я хотел бы поговорить о твоей манере боя. |

A swapped packaged table now fails here instead of changing what the viewer says
without a recorded reason.

## Suite

696 → **697 tests OK**; floor for `test_sdb_content_layer.py` raised 9 → 10.
<!-- /re-report -->

<!-- re-start {"iteration": 1522, "iteration_id": "Iteration1522", "cycle_id": "RE-C116", "started_utc": "2026-11-01T21:33:57.301176+00:00"} -->

<!-- re-report {"iteration": 1522, "iteration_id": "Iteration1522", "cycle_id": "RE-C116", "outcome": "completed", "body_sha256": "dcaa0338dd734de320ac1222b92244d50fe2cd948fd15f682fbc3e0d81957c8d"} -->
# Iteration 1522 — RE-C116 r1: value tokens expand from the save

Outcome: COMPLETED (product change; suite 699 OK).

## The evidence

| source | content |
|---|---|
| save BT_VARS (slot1) | `money` 62333.0, `price` 0.0, `race_race` 0.0 |
| phrase table | `%%money` in 6913, 16325; `%%price` in 16305; `%%race_race` in 10258, 10260, 10261 |

The token names match the save variable names exactly, so the port no longer has
to refuse them outright.

## Product change

- `replay/dialogue_text.py`: `expand_native_tokens(text, hero_name, values=None)`
  and `expand_native_lines(lines, hero_name, values=None)`;
  `SAVE_VALUE_TOKENS = ('money', 'price', 'race_race')`;
  `format_value_token` renders **only integral values** (PORT_ONLY — the native's
  numeric format is UNKNOWN) and raises otherwise.
- `replay/input_play.py`: `_expand_zemfira_lines` accepts `save_values`, and
  `_calculated_zemfira_page` passes the save rows it already had.

| case | result |
|---|---|
| `… %%money  монет.` + `{money: 62333.0}` | `… 62333  монет.` |
| same text, no value supplied | `UnsupportedDialogueToken` |
| `%%price` with 1.5 | raises — formatting not guessed |
| `%%price` with 0.0 | `0` |

## Tests

`tests/test_dialogue_text.py` is now 14 checks (floor 14).

Suite: 697 → **699 tests OK**.

## Limits

None of the six token-bearing phrases is on the Zemfira RL_5 graph, so today this
is capability rather than a visible difference: it removes the dead end where such
a page would previously have raised and shown nothing.
<!-- /re-report -->

<!-- re-start {"iteration": 1523, "iteration_id": "Iteration1523", "cycle_id": "RE-C116", "started_utc": "2026-11-01T21:41:01.092064+00:00"} -->

<!-- re-report {"iteration": 1523, "iteration_id": "Iteration1523", "cycle_id": "RE-C116", "outcome": "completed", "body_sha256": "265bc90e696f5d8c6bc3758563215f449ef5e818c7990e43a9f9d18b4fa94113"} -->
# Iteration 1523 — RE-C116 r1: reachability of the value-token phrases

Outcome: COMPLETED (negative result with two fired controls; no product change).

## Question

Are the six value-token phrases (6913, 16325, 16305, 10258, 10260, 10261) referenced
by packaged scripts — i.e. is 1522's expansion reachable?

## `scripts.pak` — real absence

Searching each member for the little-endian dword of each key:

| keys | hits |
|---|---|
| targets 6913/16325/16305/10258/10260/10261 | **0** |
| control 886 / 892 (Zemfira graph) | **127 / 125** |

The control fires hundreds of times, so the method works and the absence is real.

## `levels.pak` — refuted as coincidence

A first pass showed 109 member hits (`.csx` 113, `.jpg` 6). A **noise control** —
three random six-key sets of comparable magnitude over the same 8,454 `.csx`
members — produced **325, 379, 303** hits. The target count sits *below* the noise
floor, so those occurrences are compressed-byte coincidences, not references.

## How the mistakes were caught

1. The first search used ASCII text and found 0 for the target *and* for the 886
   control — a failed control, which is what forced the dword search.
2. The dword search then produced the misleading `levels.pak` hits, which the noise
   control refuted.

## Conclusion

No packaged script references the six value-token phrases by any confirmed method.
1522's expansion is therefore **latent capability**, not a reachable surface.
<!-- /re-report -->
