<!-- re-reports {"cycle_id":"RE-C125","revision":2,"review_baseline":1562,"N":1} -->

# Active autonomous RE iteration reports

C125 r2/G2/N1 (anchored entity-property reader — slava call-result target), baseline 1559, review baseline 1562; counted 3/10, interval 0/1, next 1563/review by 1563, hard 10. r1 inputs archived BEFORE the in-cycle revision: superseded r1 plan `reviews/archive/RE-C125/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C125/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C125/revision1-closure.json` (cycle_closed:false). Review: `reviews/review-RE-C125-r1.md` (extend_budget, cycle remains open). No REPORTS reset; 1560 COMPLETED, 1561 COMPLETED, 1562 PARTIAL preserved verbatim with their body_sha256/started_utc markers.
C124 CLOSED PARTIAL finalr5 at 9/10, acceptance_met:false (1551 page-state binding, no product change; 1552 reply producer with input_play cutover, suite 726 OK; 1553 second-NPC re-entry with carried-write rule, suite 727 OK; 1554 viewer consumer through shared delivery/presentation, suite 730 OK; 1555 level-anchored target rule with tie refusal, suite 731 OK; 1556 key wiring with pixel helper, suite 732 OK; 1557 real-run join page 10082 replies [10086, 568] with triples fix, suite 733 OK; 1558 placed HUD frame ink delta 1078 px, suite 733 OK; 1559 live-press scoped negative — injected input into this Tk window not effective here, no product change; live Tk key press unobserved, one ceiling start unused).
Review: reviews/review-RE-C124-r5.md.
Archives/closure/reporter inputs: reviews/archive/RE-C124/.
Recovery: `reviews/transitions/RE-C124-to-RE-C125.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C124-to-RE-C125.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1559 preserving 1551-1559/1411/history/lessons/all accounting, activates, then ONE verified existing @task C124 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1560. No reviewer activation/dispatch.
C123 CLOSED PARTIAL finalr1 at 3/10 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1560, "iteration_id": "Iteration1560", "cycle_id": "RE-C125", "started_utc": "2026-11-02T15:15:26.555183+00:00"} -->

<!-- re-report {"iteration": 1560, "iteration_id": "Iteration1560", "cycle_id": "RE-C125", "outcome": "completed", "body_sha256": "e62511691f9d81c3badc8342e26b17197d12ebcba46e28a8c4e49f2b4242c5d2"} -->
# Iteration1560 — RE-C125 r1 (entity-property reader)

Intended: bind one anchored entity-property reader behind the `slava` call-result
target — session variable, reader and write addresses, exact packaged anchor — and
land one bounded, observing product correction.

Actual (static reads + unit tests, no runtime):
- reader bound: `RS_GetPersonParameterI` 0x04000000, handler **0x140404F0** (32-bit
  PE; machine 0x14C). Its result is initialised to **0.0** at 0x14040518 (float
  literal 0x140913E0) and compared against exactly twelve names — compare sites
  0x1404053B..0x14040773 with literals 0x14091840 (EXPERIENCE) … 0x140917C0
  (ENERGY). REPUTATION's arm is 0x14040901 → `call 0x1400CC0C` on
  `[0x14088E00]` with the person at `[ebp+4]`.
- unknown-name rule proven: the ENERGY comparison's mismatch arm is
  0x140407A1 `jne 0x14040937`, the epilogue that returns the initialised 0.0 —
  no person read, no refusal.
- packaged census (all 555 `.cs`, `runs/iteration1560-c125/count_slava.py`):
  468 getter calls in 8 distinct (owner, parameter) pairs; 442 REPUTATION, 10
  INTELLIGENCE, 4 each EXPERIENCE/LIFE/MAXIMUM LIFE, 1 each CONSTITUTION/WISDOM,
  and **2** `REPUTATIUON`. `slava` is written by 438 call-result rows across 186
  members and read by 319 predicate operands; it is the largest target class
  after `result` (32612) and ahead of money (288) and item (285).
- packaged anchor: `scripts\dialogs\l4_1\l4_1.p313_karcer_leader.d313.age.cs`
  nodes 1672 and 1748. Both sit behind tag-2 guards the slot1 state does not take,
  which is why the corpus counts do not move.
- product change: `replay/cs_dialogue.py` now writes 0.0 for a name outside
  `PERSON_PARAMETERS` (native default) and still fails closed for a known name
  with no finite source. Red-before-green: the pre-fix module (from HEAD) raised
  `no person parameter source for 'REPUTATIUON'` on the same graph; the shipped
  arm emits `('slava', 0.0)` and still delivers page 111.
- verification: 3 new tests OK (`TestPersonParameterReader`), targeted
  placement/placed 23 OK, full suite **736 OK** (floor 27 → 30).
- open: the interpreter opcode/address that stores a tag-48 call result into the
  tag-23 variable is still unnamed (write address). No native page/reply claim.

Next (1561): name the VM store site (write address) for the call-result target,
else record the exact anchor-scoped reason it is not observable statically.
<!-- /re-report -->

<!-- re-start {"iteration": 1561, "iteration_id": "Iteration1561", "cycle_id": "RE-C125", "started_utc": "2026-11-02T15:46:02.540429+00:00"} -->

<!-- re-report {"iteration": 1561, "iteration_id": "Iteration1561", "cycle_id": "RE-C125", "outcome": "completed", "body_sha256": "b35ff4a67d3ff3e8d16e9a6ee2d0f468d8bf46de34b2a6bec385185b4dfe263d"} -->
# Iteration1561 — RE-C125 r1 (reader consumer join)

Intended: name the native store site (write address) of a tag-48 call result into
its tag-23 variable, or record the anchor-scoped reason it is not reachable.

Actual (static, read-only):
- Ghidra queries on the prepared `srv_p3` project (disposable copy per query,
  `cleanup_verified`, `content_unchanged`): FUN_1403A010 has 44 references, and
  only one lies outside the function itself — `0x1403D972` inside
  **FUN_1403D944** (146 bytes), whose only caller is **FUN_14038904** (27 bytes).
  That helper has five callers, including the LastPhrase writer FUN_14043220.
  The chain therefore evaluates node *predicates*; it is not the store of a
  command result.
- Write address stays **OPEN**: no address is asserted. The variable manager
  `[0x1407F9A0]` is used through vtable dispatch and the dialogue walker's
  tag-50 case was not reached by this bounded caller walk. Recording the gap
  instead of inventing an address.
- Consumer join shipped instead: `runs/iteration1561-c125/slava_consumers.py`
  evaluates all 358 placed graphs on the same slot1 state with only REPUTATION
  moving; **13** flip their replies. Pinned one:
  `l14.p238_volxv` at l14_1 (186, 88) — page 14077 with reply 14079 at 0.0 and
  reply 14078 at 100.0 (`tests/test_dialogue_placement.py::
  test_the_reputation_reader_moves_a_placed_page`).
- Verification: new test 1/1 OK, placement file 18 OK (floor 17 → 18); no game
  launch, no input, no debugger, no writes outside project_root.

Next (1562, review boundary): review the C125 interval; the open write address is
the honest gap, with the reader, the packaged anchors and the consumer join bound.
<!-- /re-report -->

<!-- re-start {"iteration": 1562, "iteration_id": "Iteration1562", "cycle_id": "RE-C125", "started_utc": "2026-11-02T16:32:22.892520+00:00"} -->

<!-- re-report {"iteration": 1562, "iteration_id": "Iteration1562", "cycle_id": "RE-C125", "outcome": "partial", "body_sha256": "67bcb1da5fb569bbd001b64d9e3061796e3c2a3b5e354e8ff62f90cc93601db3"} -->
# Iteration1562 — RE-C125 r1 (variable store mechanism)

Intended: name the store address of a tag-50 call result into its tag-23 variable.

Actual (static, read-only; two disposable Ghidra queries, both `cleanup_verified`
and `content_unchanged`):
- the named-variable store is the manager object `[0x1407F9A0]`:
  **vtable +0x18 = read**, **vtable +0x1C = write** (`(const char *name, double)`).
- concrete write instructions: `0x14043269` (LastPhrase writer FUN_14043220, name
  pointer `0x14091C64`) and `0x14001EF4` (name in `[ebp-0x540]`, value from
  `[ebp-0x548]`) inside **FUN_140017E0** — 2035 bytes, `__thiscall(this, param_1)`,
  entered from **FUN_140351EC** (377 bytes, `__fastcall`) and from `0x1400E993`.
  FUN_140017E0 builds a 260-byte name buffer from the template block at
  `0x1408C040` and formats it with the `int`/`DWORD` literals at
  `0x1408C438`/`0x1408C43C`.
- **still open**: the dialogue walker's tag-50 arm call site. The bounded walk
  reached an executor and its wrapper, not the walker, so no VA is claimed for
  the assignment store. No product change this iteration.
- unchanged verification: 736 suite OK, placement 18 OK (from 1560/1561).

Proposed next: either bind the tag-50 call into the manager by following
FUN_140017E0's entry from 0x1400E993 upward, or close the reader contract on what
is proven (reader + manager mechanism + packaged anchor + consumer join) and take
the store site as a separate cycle.
<!-- /re-report -->

<!-- re-start {"iteration": 1563, "iteration_id": "Iteration1563", "cycle_id": "RE-C125", "started_utc": "2026-11-02T17:03:49.984289+00:00"} -->

<!-- re-report {"iteration": 1563, "iteration_id": "Iteration1563", "cycle_id": "RE-C125", "outcome": "completed", "body_sha256": "0cfcdf8fed42d573ebc324c4042383eaa3a26638f58fbf2005d582e680e0db0f"} -->
# Iteration1563 — RE-C125 r2 (store site bounded out)

Intended: bind the tag-50 assignment call into the manager `[0x1407F9A0]` vtable
+0x1C, or record the exact reason it is not reachable.

Actual (static, read-only):
- scanned all **33** `call [reg+0x1C]` sites in `.text`; **9** are preceded by a
  direct `mov ecx,[0x1407F9A0]`. Seven of those pass **static** engine names —
  `0x1408F6F4` bOpenDoor, `0x1408F700` bStateDoor, `0x1408FBD4` bOpenTrigger,
  `0x14090048` torch — plus `0x14091C64` LastPhrase at `0x14043269` and the
  LastAnswer writer at `0x14043AAE`; `0x14027909` builds its name in
  `[ebp-0x144]` inside `FUN_14027494` (2140 bytes, next to the property table
  `0x14027F7C`).
- `FUN_140017E0` is **not** the assignment: it is entered at `0x1400E988` with
  `mov ecx,[0x1407F9A0]` and `push 0x1408DF30`, and `0x1408DF30` =
  `scripts\dialogs_special\zlato_vars.scr` (the caller region also holds
  `0x1408DEF8` = `scripts\dialogs`), so those `+0x1C` writes are load-time
  variable definitions.
- Therefore the runtime assignment does not reach the manager through a direct
  manager load; it must carry the manager in a register obtained elsewhere. A
  bounded vtable-slot scan cannot bind it without following the interpreter's
  own `this`, and **no VA is claimed**.

Acceptance position: reader (1560), packaged anchor, and consumer join (1561) are
bound; the write address is bound at mechanism level with its single call site
left open and explained. Unchanged verification: suite 736 OK, placement 18 OK.

Proposal: close C125 honestly on this reader contract — the remaining call site
is an interpreter-internal path that needs a different method (its own `this`
provenance), which belongs in a new cycle rather than another extension.
<!-- /re-report -->
