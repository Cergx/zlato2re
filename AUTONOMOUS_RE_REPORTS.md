<!-- re-reports {"cycle_id":"RE-C119","revision":1,"review_baseline":1535,"N":3} -->

# Active autonomous RE iteration reports

C119 r1/G2/N3 (generic position-keyed placement entry), baseline 1535, review baseline 1535; counted 0/10, interval 0/3, next 1536/review by 1538, hard 10. r1 inputs of C118 archived BEFORE the genuine-cycle close: final r2 plan `reviews/archive/RE-C118/task-plan-r2.md`, ALL SIX reports `reviews/archive/RE-C118/iteration-reports.md`, closure `reviews/archive/RE-C118/closure.json`, reporter inputs `reviews/archive/RE-C118/reporter-inputs.json` (cycle_closed:true). Review: `reviews/review-RE-C118-r2.md` (close_partial, successor RE-C119).
C118 CLOSED PARTIAL finalr2 at 6/10, acceptance_met:false (r1: 1530 registry/cache negative, 1531 surface measurement, 1532 surface pin; r2: 1533 entry candidate plus collision census, 1534 placement-identity pin, 1535 entry pin; suite 707 OK; written spawn-line/trigger-context scan unexecuted).
Review: reviews/review-RE-C118-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C118/.
Recovery: `reviews/transitions/RE-C118-to-RE-C119.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C118-to-RE-C119.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1535 preserving 1530-1535/1411/history/lessons/all accounting, activates, then ONE verified existing @task C118 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1536. No reviewer activation/dispatch.
C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1536, "iteration_id": "Iteration1536", "cycle_id": "RE-C119", "started_utc": "2026-11-01T23:52:42.382481+00:00"} -->

<!-- re-report {"iteration": 1536, "iteration_id": "Iteration1536", "cycle_id": "RE-C119", "outcome": "completed", "body_sha256": "90c46cb3ca17585b3615768074e35010ac76e7df1c6748c5ded1b43c305e920d"} -->
# Iteration 1536 — RE-C119 r1: the entry is generic and position-keyed

Outcome: COMPLETED (product change; suite 707 → **711 OK**).

## The change

`replay/dialogue_entry.py`:

- **New `placed_person_entry(pak_levels, pak_scripts, level, position=None,
  display_name=None)`** — resolves *any* placed person to its dialogue. Position is
  the identity (no level puts two persons at one position); a display name is only a
  convenience for callers without a coordinate. Neither, or both, is a caller error.
- **`authored_dialogue` is now that function plus Земфира's two pinned identities**
  (person id and `res_name`), so the viewer and terminal run through the generic
  core — a cutover, not a parallel path: the 18 pre-existing checks pass unchanged.
- **`person_script_resource(pak_scripts, person_id, expected=None)`** derives the
  person script from the person id (`scripts\persons\<id lower>.scr`), replacing the
  Zemfira-only fixed path.
- Dead `ZEMFIRA_PERSON_SCRIPT` constant removed.

## Second person, same function

| field | value |
|---|---|
| level / position | `l2_2_1` / (39, 18) |
| person | `L2_2.P72_Alfey` — Алфей |
| key / member | `l2_1\l2_2.p72_alfey.d72.age` → `scripts\dialogs\l2_1\l2_2.p72_alfey.d72.age.cs` |
| appearance | `L0.P1175_Peasants_Male01` |
| graph | **Tier A, closes exactly at 26920 bytes** |

## Tests

Four added (`tests/test_zemfira_entry.py`, 18 → 22): the second person enters by
position and its graph loads; one identity exactly (neither/both are errors); an
unplaced position fails closed; the person-script member follows the person id.

Suite **711 tests OK**, floor 22.
<!-- /re-report -->

<!-- re-start {"iteration": 1537, "iteration_id": "Iteration1537", "cycle_id": "RE-C119", "started_utc": "2026-11-02T00:02:14.466569+00:00"} -->

<!-- re-report {"iteration": 1537, "iteration_id": "Iteration1537", "cycle_id": "RE-C119", "outcome": "completed", "body_sha256": "21da459c0c8128d835e9907d21120863eceafc87e729533568181b7c8fca221c"} -->
# Iteration 1537 — RE-C119 r1: entry success == a loadable graph

Outcome: COMPLETED (suite 711 → **712 OK**).

## Measured over every placed person

| measure | value |
|---|---|
| person rows | 1427 |
| accepted by `placed_person_entry` | **863** |
| of those, a loadable graph | **863/863 — Tier A, closing exactly** |
| refusals: bare key | 382 |
| refusals: no `scr_dialog` | 182 |
| refusals: member missing / parse error / other | **0 / 0 / 0** |

## Reading

The constructor never accepts a row whose graph fails to load, and every refusal
has a named cause. So 863 is a real capability limit of the key rule, not silent
data loss.

## Pin

`tests/test_dialogue_placement.py::test_every_entry_the_constructor_accepts_has_a_loadable_graph`
asserts the accepted count, the tier map `{(A, closed): 863}`, both refusal counts,
and that no refusal is unexplained. Suite **712 tests OK**, floor 6.
<!-- /re-report -->

<!-- re-start {"iteration": 1538, "iteration_id": "Iteration1538", "cycle_id": "RE-C119", "started_utc": "2026-11-02T00:08:58.789634+00:00"} -->

<!-- re-report {"iteration": 1538, "iteration_id": "Iteration1538", "cycle_id": "RE-C119", "outcome": "completed", "body_sha256": "e04261faa16bc485511e4b48806b8573bc6dfc638b09091dad019e8b42bd8c33"} -->
# Iteration 1538 — RE-C119 r1: the read allowlist was the multi-NPC gate

Outcome: COMPLETED (product change; suite 712 → **713 OK**).

## What was wrong

After 1536 the entry was generic, but the **evaluator** still refused a second NPC:
Алфей's graph loaded as Tier A and then failed with

```
UnsupportedDialogueScript: unsupported or absent state variable 'L23_alfey_povtor'
```

`cs_dialogue.SUPPORTED_STATE` named **seven** variables and the predicate required
membership — yet every save carries `L23_alfey_povtor` (checked in all ten slots) and
the native predicate simply reads the script variable table.

## Fix

| rule | before | after |
|---|---|---|
| read | name ∈ 7-name allowlist **and** ∈ state | name ∈ state (finite numeric) |
| write | `WRITABLE_STATE` | unchanged |

`SUPPORTED_STATE` deleted (no consumer). Writing stays narrow: a write is an effect
the caller applies.

## Effect

| measure | value |
|---|---|
| distinct placed graphs | 358 |
| … that produce a page | **252** (was Zemfira-only) |
| person rows that produce a page | **730 of 863** |
| Алфей | phrase **13762**, replies **13763 / 13764** |

Named hold-outs (not silent refusals): call-result target `slava` 57 rows, `money`
22, `item` 17, `dlg2` 7, unsupported predicate operands 8, "path produced neither
D_Say nor close request" 5.

## Tests

New check `test_most_placed_graphs_evaluate_a_page` pins 358 / 252 / 730, the
dominant `slava` hold-out (57) and that the hold-out total is exactly `863 - pages`.
The 22 Zemfira entry checks and 35 terminal checks pass unchanged. Suite **713 OK**.
<!-- /re-report -->
