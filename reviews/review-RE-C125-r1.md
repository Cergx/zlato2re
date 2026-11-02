# RE-C125 r1 review — reader bound and joined, tag-50 store site open; extend

Decision: `extend_budget`; `cycle_id` `RE-C125`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All THREE
canonical starts/reports 1560–1562 preserved verbatim (1560 COMPLETED, 1561
COMPLETED, 1562 PARTIAL). No failed/interrupted/research-only/unfinished IDs.
Original baseline 1559, new review baseline 1562, counted 3/10 (interval 3/3).
Next interval 0/1, next 1563, review by 1563 (then 4/10). Hard ceiling 10.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the three body_sha256/started_utc values: 1560
`e6251169...` start `2026-11-02T15:15:26.555183+00:00` COMPLETED; 1561
`b35ff4a6...` start `2026-11-02T15:46:02.540429+00:00` COMPLETED; 1562
`67bcb1da...` start `2026-11-02T16:32:22.892520+00:00` PARTIAL.
`review:null`, `reporting:null`: no pending reporting gate; `active_cycle`
RE-C125 under `RE-C124-to-RE-C125`. Evidence
`evidence/product-iteration-1560.json` through `-1562.json` exist and agree
with their REPORTS bodies. Selectively verified: `replay/cs_dialogue.py`
parameter arm (unknown-name 0.0 + known-name fail-closed, 12-name tuple);
`TestPersonParameterReader` (3 tests) and
`test_the_reputation_reader_moves_a_placed_page` (pinned page/replies);
`count_slava.py` / `slava_consumers.py` methods match their census claims;
both 1562 Ghidra logs confirm FUN_140017E0 (2035 bytes, +0x18 call at
0x14001ED6, +0x1C call at 0x14001EF4) and FUN_140351EC (377 bytes). Template /
literal addresses (0x1408C040, 0x1408C438/0x1408C43C) and the 1561
predicate-chain walk are evidence-reported, not re-queried. Working-tree
modifications outside this cycle preserved untouched. Reviewer writes only
this review file.

## What the r1 interval actually did (versus the r1 plan)

1. 1560 SUPPORTED the reader half of the acceptance. `RS_GetPersonParameterI`
   0x04000000 → handler **0x140404F0**; result init 0.0 at 0x14040518 (float
   0x140913E0); twelve compare sites 0x1404053B..0x14040773; REPUTATION arm
   0x14040901 → `call 0x1400CC0C`; unmatched names fall through 0x140407A1 →
   epilogue 0x14040937 returning 0.0. Census over all 555 `.cs`: 468 getter
   calls, `slava` written by 438 call-result rows (largest class after
   `result`), anchor `l4_1.p313_karcer_leader` nodes 1672/1748 (`REPUTATIUON`).
   Product: unknown names yield 0.0 (native rule), known names without a finite
   source still fail closed. Red-before-green proven (pre-fix raised on the
   typo graph; shipped arm writes `('slava', 0.0)`, page 111). Suite 736 OK.
2. 1561 SUPPORTED the consumer half. All 358 placed graphs evaluated twice on
   identical slot1 state with only REPUTATION moving; **13** flip replies.
   Pinned `l14.p238_volxv` at l14_1 (186, 88): page 14077, replies (14079,
   14080) at 0.0 vs (14078, 14080) at 100.0, as a passing test. Write address
   stayed OPEN: the bounded walk reached only the predicate-evaluation chain
   (FUN_1403A010, 44 refs, single outside call 0x1403D972 in FUN_1403D944 ←
   FUN_14038904), not the tag-50 store. Gap recorded, no address invented.
3. 1562 PARTIALLY closed the store gap with the mechanism, not the site.
   Named-variable store = manager `[0x1407F9A0]`, vtable **+0x18 read /
   +0x1C write** (name pointer + double). Concrete writes: 0x14043269
   (LastPhrase, name ptr 0x14091C64) and 0x14001EF4 (name `[ebp-0x540]`, value
   `[ebp-0x548]`) inside FUN_140017E0, entered from FUN_140351EC and
   0x1400E993. The dialogue walker's tag-50 assignment call site is still
   unbound; no VA claimed. No product change. Verification unchanged (file
   placement 18 OK; full-suite delta below).
4. Acceptance check. Item 1: named variable (`slava`) ✓, reader ✓, packaged
   anchor ✓, packaged consumer ✓, fail-closed ✓ — write address half-met
   (mechanism + two sites ✓, tag-50 call site ✗). Item 1 therefore PARTIAL.
   Item 2 MET: only bounded change is 1560's unknown-name default with its
   observing regression; corpus counts unmoved; no other port behavior changed.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim, including
  1562 PARTIAL.
- No fragmentation: reader → consumer join → store mechanism is one dependent
  chain on the same `slava` producer across intervals.
- Control discipline held: static reads, disposable Ghidra copies
  (`cleanup_verified`, `content_unchanged`), unit tests only; no game launch,
  input, debugger, memory writes, authoritative/legacy writes. Unknown→0.0 is
  the native default (proven fall-through), not a weakening; known-without-
  source still refuses.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; native page/reply pairing PORT_ONLY; no
  gameplay/input parity claimed. No fabricated pages.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated. Suite-count caveat: 1560 ran full 736 OK; 1561 added one
  placement test (file 18 OK) without a full re-run, so the tree total is
  736+1 pending the parent's post-owner checks; file-level runs cover the
  delta and 1562 changed no product. Parent runs checks after all owners
  finish; not a blocker.
- LOOP not stale. No user-only blocker, no new approval gate: the next slice
  is static queries plus existing tests, needing no foreground/input. Optional
  user actions cannot block it.

## Why extend rather than close or revise

The r1 plan asked for reader + write addresses + anchor + consumer join, or
the exact anchor-scoped reason the value is unobservable. Everything landed
except one address: the tag-50 assignment call into the proven manager slot.
The 1562 report names a concrete untried edge — follow FUN_140017E0's entry
from **0x1400E993** upward to the dialogue walker. The two walks so far hit
different trees (1561: predicate chain; 1562: executor + wrapper), so this is
a new edge, not a repeated equivalent failure; a useful in-plan alternative
exists, which fails the close trigger. Closing PARTIAL now would pay the full
close overhead (archives/transition/reporter) to defer a single static query
to a new cycle, while the remaining hold-outs (random, operand/tag-21,
non-hero inventories) stay distinct outcomes either way. Revising the approach
is unwarranted: route not invalidated, no protected-file change, method
unchanged. Extension N=1 keeps the normal span (3 spent + 1 = 4/10) and forces
an honest bind-or-scoped-negative verdict at the next boundary.

## Next slice (RE-C125 r2)

RE-C125 r2/G2/N1, original baseline 1559, review baseline 1562, counted 3/10,
interval 0/1, next 1563, review by 1563 (then 4/10), hard ceiling 10. Bind the
tag-50 assignment call into manager vtable +0x1C by following FUN_140017E0's
0x1400E993 entry upward to the dialogue walker, or record the exact
anchor-scoped reason it is not observable statically. Static reads only; no
product change expected (port already writes `state[name] = value` as the
manager-write analogue; 1560's correction stands) — a differing store
semantic gets a bounded correction with an observing regression or a stated
fail-closed reason. Successor alternatives in order: close PARTIAL on what is
proven (reader + mechanism + anchor + consumer), then the next entity-property
or non-hero-owner outcome. Out of scope: second state, all-Saves rescans, tag
switch, operand/tag-21, random-range rows, non-hero inventories beyond the
chosen target, C104–C124 recertification beyond reuse, game/input/debugger/
memory writes, authoritative/legacy writes. Run outputs under
`project_root/runs/`. Only operator clears STOP.

## Handoff

Superseded r1 plan BEFORE this revision:
`reviews/archive/RE-C125/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit: `reviews/archive/RE-C125/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C125/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C125-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C125-r1-to-r2.json`. No reporter for
this in-cycle revision. Default verifies authentic completed bridge/actual
agent_id and verify-revision; preserves 1560–1562 canonical bodies
(COMPLETED/COMPLETED/PARTIAL), Iteration1411/history/lessons and all
accounting; aligns sole STATE/NEXT at 1562 (RE-C125 r2/G2/N1 at 3/10: 1560
reader + unknown-name 0.0 with regression, suite 736 OK; 1561 13/358 consumer
join with pinned l14.p238_volxv, placement 18 OK; 1562 manager +0x18/+0x1C
mechanism with 0x14043269/0x14001EF4, tag-50 site open; successor r2/G2/N1 one
bounded static bind-or-scoped-negative via 0x1400E993, review baseline 1562,
interval 0/1, next 1563/by 1563); then revises to r2. No REPORTS reset, no
cycle activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: extend_budget
cycle_id: RE-C125
current_revision: 1
next_revision: 2
original_baseline: 1559
review_baseline: 1562
counted: 3/10
review_budget_N: 1
interval: 0/1
next: 1563
review_by: 1563
hard_ceiling: 10
preserved_iterations: [1560, 1561, 1562]
acceptance_met: false
cycle_closed: false
cycle_remains_open: true
project_complete: false
review_path: reviews/review-RE-C125-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C125/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C125/iteration-reports-before-r2.md}
  - {kind: closure, path: reviews/archive/RE-C125/revision1-closure.json, cycle_closed: false}
recovery: reviews/transitions/RE-C125-r1-to-r2.pre-revision.json
receipt: reviews/transitions/RE-C125-r1-to-r2.json
receipt_kind: in_cycle_plan_revision
closed_cycle: null
reporter: none
state_next: RE-C125 r2/G2/N1 at 3/10, review baseline 1562, interval 0/1, next 1563/by 1563
unresolved_blocker: tag-50 assignment call site into manager +0x1C unbound (mechanism proven, site open; lead: FUN_140017E0 entry from 0x1400E993 upward)
```
