<!-- re-reports {"cycle_id":"RE-C123","revision":1,"review_baseline":1547,"N":3} -->

# Active autonomous RE iteration reports

C123 r1/G2/N3 (session-state producer — LastPhrase re-entry), baseline 1547, review baseline 1547; counted 0/10, interval 0/3, next 1548/review by 1550, hard 10. r1 inputs of C122 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C122/task-plan-r1.md`, ALL THREE reports `reviews/archive/RE-C122/iteration-reports.md`, closure `reviews/archive/RE-C122/closure.json`, reporter inputs `reviews/archive/RE-C122/reporter-inputs.json` (cycle_closed:true). Review: `reviews/review-RE-C122-r1.md` (close_partial, successor RE-C123).
C122 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1545 census-shaped dialog-enabled arm with caller-supplied mapping and native normalisation, suite 721 OK; 1546 client-ladder negative plus state-dependent neither-D_Say explanation, no product change; 1547 corpus-wide packaged-text verification with 0 missing and the second NPC page in full, suite 723 OK).
Review: reviews/review-RE-C122-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C122/.
Recovery: `reviews/transitions/RE-C122-to-RE-C123.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C122-to-RE-C123.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1547 preserving 1545-1547/1411/history/lessons/all accounting, activates, then ONE verified existing @task C122 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1548. No reviewer activation/dispatch.
C121 CLOSED COMPLETED finalr1 at 3/10 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 at 6/10 preserved; C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.


<!-- re-start {"iteration": 1548, "iteration_id": "Iteration1548", "cycle_id": "RE-C123", "started_utc": "2026-11-02T03:17:15.947436+00:00"} -->

<!-- re-report {"iteration": 1548, "iteration_id": "Iteration1548", "cycle_id": "RE-C123", "outcome": "completed", "body_sha256": "5014399d7e764d609f5ac3b9fa471db0d22db44e22b67f297a1200ce04d46f4c"} -->
# Iteration 1548 — RE-C123 r1: the state lever, observed

Outcome: COMPLETED (suite 723 → **724 OK**).

## Subject

`L2_1.P361_Otmorozok_Leader` in `l2_2_1` at (37, 31) —
`l2_1.p361_otmorozok_leader.d361.age.cs`, the first of the five graphs that produced
no page. Its chain tests `L02_2_Korchma_n3_Razborka` for equality with **3.0**
(node 1473) and **6.0** (node 1478).

## Observation — same graph, same save, one variable

| value | result |
|---|---|
| **7.0** (the save's own) | **no page** — no branch covers it |
| 3.0 | page **1825**, reply **1824** — «Круто! Знатная была потасовка! Спасибо тебе от всех наших ре…» |
| 6.0 | page **4472**, reply **2426** — «Привет, друг! Рад тебя видеть. Слушай, зайди попозже, а? Я с…» |
| 1.0 | no page |

## Reading

The five "neither D_Say" graphs are **value-driven**, and their silence under the
configured save is the graph's own answer — not a port defect. The port already feeds
every BT_VARS value into the evaluation, so the lever exists today; what was missing
is the observing regression.

## Test

`test_session_state_selects_the_page` pins the save value (7.0), that 7.0 and 1.0
raise, and that 3.0 → 1825/1824 and 6.0 → 4472/2426. Suite **724 OK**, floor 15.
<!-- /re-report -->

<!-- re-start {"iteration": 1549, "iteration_id": "Iteration1549", "cycle_id": "RE-C123", "started_utc": "2026-11-02T03:27:25.022775+00:00"} -->

<!-- re-report {"iteration": 1549, "iteration_id": "Iteration1549", "cycle_id": "RE-C123", "outcome": "completed", "body_sha256": "a8ed3fcb016749c988bf4fd042db34d56f210a5f7db8c6d965ae556b78a82005"} -->
# Iteration 1549 — RE-C123 r1: "no page" is not "unsupported"

Outcome: COMPLETED (product change; suite 724 → **725 OK**).

## The distinction

`cs_dialogue.NoDialoguePage(UnsupportedDialogueScript)` — raised when the walk
finishes **correctly** and selects no page. It derives from
`UnsupportedDialogueScript`, so every existing fail-closed caller behaves exactly as
before; only a consumer that wants to say *"этот NPC сейчас ничего не говорит"*
instead of showing an error can now tell the two apart.

Folding them together would either hide a recovered-subset limit or dress a limit up
as game behaviour.

## Classification of what remains

| kind | graphs | rows |
|---|---|---|
| page | **334** | **832** |
| no page (the graph's own answer) | **5** | 5 |
| unsupported (named limit) | 19 | 26 |

Unsupported causes: predicate operands 8, random `nap_dlg` 7, `item` 2, non-hero item
owner 1, predicate tag 8 ×1, residual random `money` 1, non-finite INTELLIGENCE
parameter 1.

## Tests

`test_the_remaining_outcomes_are_classified` pins 334 / 5 / 19. The session-state test
now asserts the victim raises `NoDialoguePage` and that it is still an
`UnsupportedDialogueScript`. Suite **725 OK**, floor 16.
<!-- /re-report -->

<!-- re-start {"iteration": 1550, "iteration_id": "Iteration1550", "cycle_id": "RE-C123", "started_utc": "2026-11-02T03:36:43.658835+00:00"} -->

<!-- re-report {"iteration": 1550, "iteration_id": "Iteration1550", "cycle_id": "RE-C123", "outcome": "completed", "body_sha256": "80b04488b69717d891bbea1a951cad541e9133651fb1492b187bf1140ddc22ab"} -->
# Iteration 1550 — RE-C123 r1: 0x15 is a parameter type, and a caveat on tag 15

Outcome: COMPLETED (analysis; no product change).

## Search

Both modules were scanned for a function containing `cmp <reg>, 7` **and**
`cmp <reg>, 0x15` within ±40 instructions:

| module | candidates |
|---|---|
| Client.dll | 0x1209731E, 0x120AFCC4 |
| Server.dll | 0x1405BB24 |

## What the Server candidate is

`0x1405BB0C` range-checks `[ecx+0x20]` against 7, 0x16, 8 and 0x15, then computes
from the fields at **+0x24** and **+0x28** with the constants at
0x14092B00/B08/B10/B18/B1C.

`[ecx+0x20]` is a **parameter type** in 7..0x15 — the same numbering the
person-parameter getter uses, where 0x15 is the dialog-enabled property. The arms
differ by type, not by dialogue-node tag.

## Consequences

1. `0x15` gives **no** meaning to the dialogue stream's tag 21, so the degenerate
   tag-21 predicates stay fail-closed.
2. **Caveat recorded:** C117 sourced tag 15's `a < b` meaning from the Client ladder
   at `0x1201BC7F–0x1201BCFD`, and 1546 showed that ladder is a stat-class
   computation (six field accessors summed), not a node-tag switch. The tag-15
   **semantic** still stands on the 1527 experiment (as-is reproduces page 886;
   inverting raises), but its **provenance** must be restated: the experiment is the
   proof, that ladder is not.
3. The node-tag switch is still unfound; a future search should key on a small-tag
   dispatch that reaches a `D_Say` argument, not on the value 0x15.

## State

Pages unchanged: **334/358** graphs, **832/863** rows. No product files touched.
<!-- /re-report -->
