<!-- re-reports {"cycle_id":"RE-C117","revision":2,"review_baseline":1526,"N":3} -->

# Active autonomous RE iteration reports

C117 r2/G2/N3 (tag-15 edge, operand-order-first), original baseline 1523, review baseline 1526; counted 3/10 (1524-1526), interval 0/3, next 1527/review by 1529, hard 10. r1 inputs archived BEFORE the in-cycle revision: superseded r1 plan `reviews/archive/RE-C117/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C117/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C117/revision1-closure.json` (cycle_closed:false). Review: `reviews/review-RE-C117-r1.md` (revise_approach, same cycle).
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

<!-- re-start {"iteration": 1526, "iteration_id": "Iteration1526", "cycle_id": "RE-C117", "started_utc": "2026-11-01T21:50:51.650479+00:00"} -->

<!-- re-report {"iteration": 1526, "iteration_id": "Iteration1526", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "ef6b6937206ffeacc67c8cd92fa1b6886f74fcaafa64e1219b8a973b10968e98"} -->
# Iteration 1526 — RE-C117 r1: what tag 15 means

Outcome: COMPLETED (semantics recovered statically; a flag raised; no product
change).

## The dispatch chain

`0x1201BC7F`-`0x1201BCFD` (Client.dll) is a `cmp ebx,<tag>; je <handler>` ladder.
Tags come in pairs that **share** a handler: `0xE`/`0xF` → `0x1201C322`,
`0x16`/`0x17` → `0x1201C259`, and `0x10`/`0x11`, `0x12`/`0x13`, `0x14`/`0x15`
likewise. `0xB` alone goes to `0x1201C2D9`.

## Tag 15

Handler `0x1201C322` evaluates its two operands through `call 0x1201F7A0`, setting
`[node+0x18]` to 0 then 1, and then:

```
0x1201C34C  cmp ebx, 0xf      ; tag 15 path
0x1201C351  cmp edi, eax
0x1201C353  jge 0x1201C39F    ; skip the "return 1"
0x1201C35E  mov eax, 1
```

It returns **1 when the first operand is strictly less than the second** — so
**tag 15 = `a < b`**. The paired tag 14 uses `cmp edi,eax; jle` and returns 1 when
the first is **greater** — tag 14 = `a > b`.

## Tags 10/11 are a different family

`0x1201C2D9` uses a **different** operand evaluator (`call 0x1201ECD8`) and its
`cmp ebx,eax; jle` returns 1 when the first operand is greater. So 10/11 and 14/15
are two comparison families separated by their operand evaluator, not by sense.

## Flag (not a claimed bug)

The port maps tag 11 to `<` and tag 10 to `>`, while the client's tag-11 handler
returns 1 when its **first** operand is greater. The port's `left`/`right` link
order may be the reverse of the client's child order — and its pages do match the
observed native pages (886, 899, 4394) — so the mapping may be consistent under
that swap. Recorded for verification; **the evaluator was not modified** and still
fails closed on tag 15.

## Consequence for the graph

Under the recovered sense the three tag-15 nodes mean `0.0 < 1.0` (541, constant
true), `slava < 2.0` (1027, depends on the script variable) and `0.0 < 1.0`
(1165, constant true).
<!-- /re-report -->

<!-- re-start {"iteration": 1527, "iteration_id": "Iteration1527", "cycle_id": "RE-C117", "started_utc": "2026-11-01T22:12:08.677068+00:00"} -->

<!-- re-report {"iteration": 1527, "iteration_id": "Iteration1527", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "816413b8e580aaf91913686cf79df4091adb2fc0668bce0ebbf99b1a6553b5f9"} -->
# Iteration 1527 — RE-C117 r2: operand order, decided by experiment

Outcome: COMPLETED (the flag is resolved in favour of the current mapping;
implementing tag 15 still refused; no product change).

## Experiment

Evaluated the RL_5 graph for the configured state twice — as-is, and with the tag
10/11 predicate results inverted (in-process monkeypatch of `_predicate`, restored
afterwards, no file changed):

| variant | result |
|---|---|
| as-is | phrase **886**, replies (892, 6645, 4391) |
| tags 10/11 inverted | raises `path produced neither D_Say nor close request` |

The current sense is the one that reproduces the **natively observed page 886**, so
the port's mapping is consistent with observation. The 1526 flag is resolved in its
favour.

## Derivation (still not an implementation)

- client tag 11: returns 1 when the **first** operand is greater
  (`cmp ebx,eax; jle skip`);
- port tag 11: returns 1 when `actual < expected`, `actual` from link `0x10`.

Both hold only if the port's `0x10` operand is the client's **second** child — i.e.
the offset-to-child correspondence is reversed (`0x14` = child 0, `0x10` = child 1).
Under that reversal, client tag 15 (`first < second`) equals the port's
`actual > expected` — the sense already used for tag 10 — and client tag 14 equals
the port's `actual < expected`.

## Decision: do not implement

No supported page traverses nodes 541/1027/1165, so implementing tag 15 would add an
**unverified** semantic that no observation can check. The evaluator keeps failing
closed loudly, which is the standing rule for unverified tags.
<!-- /re-report -->

<!-- re-start {"iteration": 1528, "iteration_id": "Iteration1528", "cycle_id": "RE-C117", "started_utc": "2026-11-01T22:13:00.142013+00:00"} -->

<!-- re-report {"iteration": 1528, "iteration_id": "Iteration1528", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "875d17fd5af9ff68cb4e8a923257b329bb031576625092f1fd416c2d572f2e69"} -->
# Iteration 1528 — RE-C117 r2: the dialogue trigger source, controlled

Outcome: COMPLETED (trigger source established with fired controls; the port's
level constant validated; no product change).

## Scan

Needle: `p143_zemfira`, the person key of the Zemfira dialogue member.

| package | hits |
|---|---|
| `levels.pak` | **1** — `levels\single\l2_2_1\l2_2_1.sef` |
| `scripts.pak` | 0 (the member *name* carries the key; the payload does not — expected) |

Controls:

| control | result |
|---|---|
| positive: `hvarung` in scripts.pak | **6 hits** — the scan does see plaintext in this package |
| noise: random 12-char needle in levels.pak | **0 hits** |

## Conclusion

The only packaged carrier of the Zemfira person key is the level SEF person record
`l2_2_1.sef`, so that record is the dialogue trigger source — its `scr_dialog` field
is what names the graph.

## Validation of the port

The port's own `ZEMFIRA_LEVEL = 'l2_2_1'` is thereby confirmed **by packaged data**
rather than assumed, and `authored_dialogue` reads exactly that record.
<!-- /re-report -->

<!-- re-start {"iteration": 1529, "iteration_id": "Iteration1529", "cycle_id": "RE-C117", "started_utc": "2026-11-01T22:13:43.957370+00:00"} -->

<!-- re-report {"iteration": 1529, "iteration_id": "Iteration1529", "cycle_id": "RE-C117", "outcome": "completed", "body_sha256": "a105596c757b3531568be0e54df6da0dc340dceb17d4e713df07dfb8520169de"} -->
# Iteration 1529 — RE-C117 r2: the trigger carrier is pinned

Outcome: COMPLETED (one self-checking test; suite 700 OK).

## The test

`tests/test_zemfira_entry.py::test_level_sef_is_the_unique_carrier_of_the_person_key`

- scans every member of the packaged `levels.pak` for the person key
  `p143_zemfira` and asserts the result is exactly
  `levels\single\l2_2_1\l2_2_1.sef`;
- runs a **control needle** (`Zemfira`) through the same walk first, so an empty
  scan cannot masquerade as a clean result.

## Why

1528 established the trigger source with an out-of-tree scan. The pin makes that
claim durable and self-checking: a repack that moved the person record would fail
here instead of silently detaching the dialogue from its trigger.

## Suite

699 → **700 tests OK**; floor for `test_zemfira_entry.py` raised 15 → 16.
<!-- /re-report -->
