# RE-C132 r1 review — transfer-ownership model joined, session-input closure; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C132`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1580–1582 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1579,
final review baseline 1582, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1580 `40af664d...` start
`2026-11-02T23:07:33.653015+00:00` COMPLETED; 1581 `fae7cd6e...` start
`2026-11-03T00:10:22.286345+00:00` COMPLETED; 1582 `d3a36f3f...` start
`2026-11-03T01:07:04.926710+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`; no other pending gates; `active_cycle`
RE-C132.
Evidence `evidence/product-iteration-1580/1581/1582.json` exist. Selectively
verified in code (read-only): `packaged_item_grants` plus the
`item_grants`-gated ledger in `replay/cs_dialogue.py`
(`run_grants`/`ambiguous_owners`, order-applied moves, all-items refusal),
the `run_grants`-scoped query arm, and the `item_grants`-through-viewer
plumbing in `replay/dialogue_entry.py`/`replay/placed_dialogue.py`; the
four-row grant contract and the session-input pin in
`tests/test_dialogue_placement.py`. Suite `760 -> 761 -> 762 -> 763` and
floors are reported, not rerun here. Cycle file touches are port + tests +
evidence + REPORTS/STATE per REPORTS bodies; working-tree modifications
outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1580 SUPPORTED the static half with a save falsification plus a census.
The BT_HERO body (51359 bytes) holds three 71-dword records — the Hero
root at 12 and two party actors (`party\zemfira` at 29529,
`party\ghost` at 32095) — so a non-party actor's inventory is not
persisted and is recreated from its `.scr` (no inventory block, 1577).
The packaged census reduces 796 item-command calls to **232**
`(owner, item)` destination pairs with fixed argument order
(`RS_PersonTransferItemI(from,to,item)`, `...AddItem(owner,item)`; trade
commands excluded as non-grants). Rule now in the port: a non-hero owner
with no census entry refuses as before; a census-granted pair refuses as
order-dependent; otherwise both item commands answer 0. Effect: pages
**203** (204/205/206), **15693** (808), **9551** (1677/17094); the seller
stays order-dependent. Corpus 344/844 -> **347/847**, failures 8 -> 5.
Remaining 5: four random ranges with no supplied seed plus the one
order-dependent owner. The 1576 four-row guard is replaced by the grant
contract (three pages plus the refusal) with a synthetic rule test; 26
placement tests OK, suite **761 OK** (was 760), floor 44 -> 45.
2. 1581 SUPPORTED the order-dependent half with measured call shapes. The
package census over the four move commands: `RS_PersonTransferItemI`
282 calls of shape `(str,str,str,num)`, `RS_PersonAddItem` 278 and
`RS_PersonRemoveItem` 240 of shape `(str,str,num)`, **zero** packaged
all-items calls (the trailing number is the item count). The move is an
effect with no result, so the evaluator applies it in graph order into
`run_grants[(owner,item)]` (increment/decrement, floored at 0); a query
before the grant sees 0; an all-items transfer or census entry refuses
as not enumerable. The arm is scoped to the census context
(`item_grants is None` changes nothing), so the established Kotar
inventory contract still raises its own unsupported-inventory error.
Effect: `L7_1.P419_Radar_Seller` pages **6292** (reply 12220) — its
query runs before the packaged grant of `QST_1_0_159`. Corpus 347/847 ->
**348/848**, failures 5 -> 4 (four random ranges, no seed). A real
regression was caught and fixed on the way: the first arm guessed two
and three arguments and broke four Kotar tests plus the checkpoint suite
with `command has too many arguments`; the measured shapes fixed it. 95
evaluator/checkpoint tests OK, 26 placement OK, suite **762 OK**.
3. 1582 SUPPORTED the closure half: the four refusals were never a missing
rule. The native random state is not save state: `0x1406C09F` calls
`0x1406EC31` for a block and advances `[eax+0x14]`
(`state*0x343FD+0x269EC3`), so the LCG lives in that thread block and a
seed is session state — confirming the C126 caller-input decision by the
state address itself. Measured: without a seed the corpus is 348 pages
with 4 refusals, all `no random stream source`; with
`random_seed=12345` and `days_from_beginning=410732` it is **351 pages**
with exactly **one** refusal — the tag-15 store. New test pins both
states (348/4 and 351/1 with the tag-15 message); 27 placement tests OK,
suite **763 OK** (was 762), floor 26 -> 27.
4. Acceptance check. Item 1 MET for the named class: all four non-hero
owner rows page through the existing evaluation path with the
transfer-model binding and exact packaged anchors (203, 6292, 15693,
9551 pinned by `test_non_hero_item_owners_follow_the_executed_item_moves`;
 without the census the class stays fail-closed); the all-items shape
fails closed as not enumerable. No fabricated pages. Item 2 MET: only
the bounded evaluator state moved with its observing regressions; the
C104–C131 joins are not recertified here.

## Corrections and operational assessment

- No product correction: 1580's static order-dependent refusal is
superseded by 1581's executed ledger inside the same cycle (dependent
chain, not fragmentation); 1581's early argument-count guess was caught
by the Kotar/checkpoint suites and fixed with measured shapes before
close — control discipline working as designed.
- Honest caveat carried: a query that runs before its grant answers 0 by
construction (graph order decides); the port models executed order, not
a global ownership table.
- No fragmentation: save falsification → static census → executed ledger
→ session-input closure is one dependent chain on the same evaluator
path; the Kotar route and the parameter/clock arms did not drift.
- Control discipline held: static + save reads, checkable packaged
anchors, bounded product files plus observing regressions; no game
launch, input, debugger, memory writes, authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
joins; the `(owner,item)` census is packaged state and `run_grants` is
run state, while seed/day-count/day-night stay caller session inputs
with fail-closed refusals — no native session parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is a bounded runtime observation plus existing tests. Optional
user actions cannot block it.

## Why close completed rather than extend or revise

The named outcome is met, not deferred: all four owner rows page with
the stated ordering rule executed in graph order, and 1582 proves the
remaining refusals were the caller-contract class, leaving exactly one
evaluator refusal (the tag-15 store) with session inputs supplied.
Extending spends ceiling starts refining already-joined arms or
recounting the corpus. Revising keeps the same outcome while trading a
distinct successor for rewording. Decision: close COMPLETED at 3/10 with
seven ceiling starts intentionally unused, and reselect below.

## Next slice (RE-C133 r1)

RE-C133 r1/G2/N3, baseline 1582, review baseline 1582, interval 0/3,
next 1583, review by 1586 (then 3/10), hard ceiling 10. Bind the ONE
remaining evaluator refusal with the C128-named method: the tag-15 store
(tipograf node 858, operand node 860) needs a runtime observation of a
traversed tag-15 node — exact packaged anchors (member/graph/node
census), the native binding (constructor FUN_1403E020 tag field,
FUN_1403A010 case 0x0F second-child behavior per the verified 903
capture), the runtime observation with verified cleanup, and the port
join through the existing evaluator path with an observing regression,
or the exact anchor-scoped reason it stays fail-closed. Successor
alternative in order: viewer session-input forwarding (the evaluator
accepts seed/days/day-night/grants/sheet but `input_play` forwards only
a subset — a consumer not yet joined). Out of scope: corpus recounts,
all-Saves rescans, node-tag switch beyond the store, operand/tag-21/6/8/
id-0/party-name/parameter/clock semantics beyond reuse, route-cause
retries, panel position-mapping retries, screen-join retries, save-menu
hunt, keyboard delivery retries, live Tk viewer capture beyond the
needed observation, whole VM, debugger re-arm/single-step
implementation beyond the single observation, live patching, native actor
activation/AI/follow/combat, live pose/proximity, native close/audio/
world parity beyond the recorded join, new slot/schema, trade/door/
equipment/travel, parked campaign or C100–C132 recertification beyond
reuse. Bounded runtime observation plus one bounded product correction
only; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C132 joins are
not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C132/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C132/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C132/closure.json`. Reporter inputs:
`reviews/archive/RE-C132/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C132-r1-to-RE-C133.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C132-r1-to-RE-C133.json`. ONE verified existing
@task C132 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1583. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1580–1582 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1582, then activates successor RE-C133 r1/G2/N3. New review baseline
1582, interval 0/3, next 1583, review by 1586. C131 CLOSED PARTIAL
finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED
COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved;
C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1
preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL
finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED
PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved;
C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1
preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL
finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED
PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED
PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1
preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL;
C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved. Reviewer does
not edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate,
stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C132
current_revision: 1
final_revision: 1
original_baseline: 1579
review_baseline: 1582
counted: 3/10
N: 3
interval: 3/3
next: 1583
review_by: 1586
hard_ceiling: 10
preserved_iterations: [1580, 1581, 1582]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C132-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C132/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C132/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C132/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C132-r1-to-RE-C133.pre-transition.json
receipt: reviews/transitions/RE-C132-r1-to-RE-C133.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C132
reporter: one_verified_existing_@task_C132_reporter_before_1583
next_cycle:
  cycle_id: RE-C133
  type: tag-15 store runtime observation of a traversed node (C128-named method)
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1582
  review_baseline: 1582
  latest_review: reviews/review-RE-C132-r1.md
state_next: RE-C133 r1/G2/N3 at 0/10, review baseline 1582, interval 0/3, next 1583/by 1586
unresolved_blocker: tag-15 comparison sense needs a runtime observation of a traversed tag-15 node (C128-named method) or stays guarded; viewer forwards only a subset of the joined session inputs (consumer not yet joined)
user_only_blocker: null
```
