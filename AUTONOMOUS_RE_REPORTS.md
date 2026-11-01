<!-- re-reports {"cycle_id":"RE-C113","revision":1,"review_baseline":1499,"N":3} -->

# Active autonomous RE iteration reports

C113 r1/G2/N3, original baseline 1499, review baseline 1499; ZERO starts/reports (0/10), interval 0/3, next 1500/review by 1502, hard 10. Prior C112 inputs archived BEFORE this genuine-cycle initialization: final r3 plan `reviews/archive/RE-C112/task-plan-r3.md`, ALL EIGHT reports `reviews/archive/RE-C112/iteration-reports.md`, closure `reviews/archive/RE-C112/closure.json`.
C112 CLOSED PARTIAL finalr3 at 8/10, acceptance_met:false (r1: 1492 chain dispatcher/key-setter with no reader-path modifier, 1493 stored-47 keyed family with exact framing, 1494 tag table/xrefs plus prev_insn_end_ok correction; r2: 1495 five-record layout plus serialized server pointers with the immediate route honestly closed, 1496 dispatcher/branch/writer chain bound, 1497 writer bounds with container clears as support; r3: 1498 delegation correction with no stride arithmetic and 41 virtual calls, 1499 class-id decode with six stride-20 sites, the 0x14047438 allocation shape and the 0x14058032 different-layout guard; class-65 writer VA unbound; zero product change; zero defects; two ceiling starts unused). No r4.
Review: reviews/review-RE-C112-r3.md.
Archives/closure/reporter inputs: reviews/archive/RE-C112/.
Recovery: reviews/transitions/RE-C112-to-RE-C113.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C112-to-RE-C113.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1499 preserving 1492-1499/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C112 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1500. No reviewer activation/dispatch.
C111 CLOSED PARTIAL finalr1 at 2/10, acceptance_met:false (bounded INT3 watch built, silent patch failure exposed by readback, patch fixed with VirtualProtectEx plus buffer, driven run froze with WOW64 re-arm/single-step missing so zero hits are harness non-evidence; static chain writer/caller/lookup/label stands; formatter site unbound; zero product change; zero defects; eight ceiling starts unused). No r2.
Review: reviews/review-RE-C111-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C111/.
Recovery: reviews/transitions/RE-C111-to-RE-C112.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C111-to-RE-C112.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1491 preserving 1490-1491/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C111 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1492. No reviewer activation/dispatch.
C110 CLOSED PARTIAL finalr2 at 5/10, acceptance_met:false (reader writes base sheet at `0x1209D794` with no transform; raw label scan inconclusive with failed control; decompressed resolver anchors the label row at `sdb\\user_interface.sdb` 0x10c with passing control; one coherent caller `0x1209C29B` with two artefacts dispositioned; its callee `0x1203F6C8` is an id-keyed registry lookup over `+0xbc`/`+0xc4` with entry key `+0x98`, not a text formatter — format site unbound; zero product change; zero defects; five ceiling starts unused). Prior revision1 closure remains cycle_closed:false.
Review: reviews/review-RE-C110-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C110/.
Recovery: reviews/transitions/RE-C110-to-RE-C111.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C110-to-RE-C111.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1489 preserving 1485-1489/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C110 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1490. No reviewer activation/dispatch.

<!-- re-start {"iteration": 1500, "iteration_id": "Iteration1500", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:13:03.809148+00:00"} -->

<!-- re-report {"iteration": 1500, "iteration_id": "Iteration1500", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "411b8a07059e1f94b29c0922c261ff2f2c3f4085c9fd9fa3761663e8898b5f82"} -->
# Iteration 1500 — RE-C113 r1: byte-aligned scan corrects the family

Outcome: COMPLETED (21 records, not 9; prior counts superseded; no product
change).

## Supersession

1493 and 1495 reported **9** class-65 records in slot1's hero body (and five
consecutive at 27240-27320). Those scans walked the body on a dword grid. The
hero body begins at payload offset **859,915**, which is not 4-aligned, and the
records sit inside variable-length serialized structures — so the dword grid
missed members. A scan at **every byte offset** (`dword[p] == -1`,
`dword[p+0xc] == 65`, `dword[p+0x10] == 0`) finds **21**.

## The 21 records

| run | offsets |
|---|---|
| 5 at stride 20 | 27240, 27260, 27280, 27300, 27320 |
| 5 at stride 20 | 31697, 31717, 31737, 31757, 31777 |
| 2 | 33687, 33707 |
| 2 | 33943, 33963 |
| 2 | 51183, 51203 |
| singleton | 4856, 11940, 28912, 29168, 44647 |

Gaps are not uniform multiples of 20 (7084, 15300, 20×4, 1592, 2529, …), so the
family is **not one array** — it appears inside several variable-length
serialized structures.

## New fact

The value 47 occurs **twice with different keys**: `(27280, 47, 25)` and
`(31757, 47, 20)`. The second field is therefore not a unique per-value key, and
the earlier reading "Слава is entry 25" does not hold.
<!-- /re-report -->
