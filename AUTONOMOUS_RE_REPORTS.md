<!-- re-reports {"cycle_id":"RE-C117","revision":1,"review_baseline":1523,"N":3} -->

# Active autonomous RE iteration reports

C117 r1/G2/N3 (trigger-anchored), baseline 1523, review baseline 1523; counted 0/10, interval 0/3, next 1524/review by 1526, hard 10. Prior C116 inputs archived BEFORE the genuine-cycle initialization: final r1 plan `reviews/archive/RE-C116/task-plan-r1.md`, ALL THREE reports `reviews/archive/RE-C116/iteration-reports.md`, closure `reviews/archive/RE-C116/closure.json`.
C116 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (r1: 1521 anchor plus table provenance, 1522 save-value tokens fail-closed and latent, 1523 control-backed unreachability of the six token phrases; suite 699 OK with floors 14/10; seven ceiling starts unused; value expansion latent — six token phrases unreferenced, native numeric format UNKNOWN/integral-only).
Review: reviews/review-RE-C116-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C116/.
Recovery: `reviews/transitions/RE-C116-to-RE-C117.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C116-to-RE-C117.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1523 preserving 1521-1523/1411/history/lessons/all accounting, activates, then ONE verified existing @task C116 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1524. No reviewer activation/dispatch.
C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL, C104 COMPLETED, C103 PARTIAL, C102 COMPLETED, C101 PARTIAL, C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1524, "iteration_id": "Iteration1524", "cycle_id": "RE-C117", "started_utc": "2026-11-01T21:47:37.519729+00:00"} -->

<!-- re-report {"iteration": 1524, "iteration_id": "Iteration1524", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "cc583b449496ca5af94dd7479bb0d3ac58a0fd29c1377ef6f91b557518e1b497"} -->
# Iteration 1524 — RE-C117 r1: graph census, and the reputation question answered

Outcome: COMPLETED (no product change; the open `51 → 47` puzzle is resolved).

## Node-tag census of the RL_5 graph

`scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs`, Tier A, 1,311 nodes,
closure exact:

| tag | count | evaluator |
|---|---|---|
| 49 | 298 | continuation ✓ |
| 23 | 273 | state name ✓ |
| 24 | 233 | number ✓ |
| 50 | 162 | wrapper ✓ |
| 48 | 147 | command ✓ |
| 7 | 93 | `==` ✓ |
| 22 | 76 | string ✓ |
| 10 | 10 | `>` ✓ |
| 2 | 8 | AND ✓ |
| 11 | 6 | `<` ✓ |
| **15** | **3** | **no branch — unhandled** |
| 0 | 2 | OR ✓ |

Static link BFS from node 0 (ignoring conditions) reaches **all 1,311** nodes, so
the three tag-15 nodes (541, 1027, 1165) are on the graph's reachable set and the
evaluator would raise if a state path selected one.

## The reputation question

Tag-15 node **1027** takes operand node **1028 = tag 23 with the name bytes
`slava`**, beside the constant 2.0. The save's BT_VARS holds exactly that variable:

| slot | `slava` |
|---|---|
| 1 | **47.0** |
| 2 | 28.0 |
| 3 | 14.0 |
| 5 | 3.0 |
| 9 | 0.0 |

So the character screen's Слава 47 is the **script state variable `slava`**, while
the hero sheet's reputation field holds 51 — a different value in a different
store. There is no `51 → 47` transform: the earlier search for one (C106–C114,
1501/1505/1512) was chasing a coincidence of unrelated fields, and the item-entry
47 of 1512 is yet another independent home for that number.

Caveat: the screen ↔ variable link rests on exact value agreement across three
independent captures (C108: 47 stable for pids 2348/10260/17644) plus the graph
using `slava` as dialogue state; no traced native read of the label was captured.
<!-- /re-report -->

<!-- re-start {"iteration": 1525, "iteration_id": "Iteration1525", "cycle_id": "RE-C117", "started_utc": "2026-11-01T21:49:48.627578+00:00"} -->

<!-- re-report {"iteration": 1525, "iteration_id": "Iteration1525", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "72eb82f98ea7dc882eccfdf73e69ef728ed2990dff6718a84936231079406fa8"} -->
# Iteration 1525 — RE-C117 r1: is the tag-15 gap active?

Outcome: COMPLETED (latent, not active; no product change).

## Method

Captured the evaluator's own visited set in-process by spying on
`cs_dialogue._result` for the duration of a scratch run, then restored the module.
No file was modified.

## Result

| state | phrase | replies | visited nodes | tag-15 nodes visited |
|---|---|---|---|---|
| initial (persisted rows) | 886 | 892, 6645, 4391 | 149 | — |
| after reply 892 | (close) | — | 137 | — |
| after reply 6645 | 899 | 900 | 138 | — |
| after reply 4391 | 4394 | 4443, 4462, 4502 | 140 | — |

None of nodes 541, 1027, 1165 is visited on any supported page, so the evaluator's
missing tag-15 branch does **not** break the port today.

## Why the gap is still safe

If future routing selected a tag-15 node, `evaluate_supported_dialogue` raises
`unsupported node tag 15`, and the existing Zemfira page tests would fail loudly.
The gap cannot silently produce a wrong page.

## Still open

What tag 15 *means*. Node 1027 compares the script variable `slava` against 2.0,
while 541 and 1165 compare the constants 0.0 and 1.0 — a comparison sense, or a
not-equal, remains the working hypothesis and is **UNPROVEN**.
<!-- /re-report -->
