# RE-C130 r1 review — id-0 miss + party-name gate bound, non-hero reason recorded; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C130`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1574–1576 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1573,
final review baseline 1576, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1574 `9748a76f...` start
`2026-11-02T21:16:38.627831+00:00` COMPLETED; 1575 `489c9b17...` start
`2026-11-02T21:27:44.230763+00:00` COMPLETED; 1576 `93699f71...` start
`2026-11-02T21:39:27.338265+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`; no other pending gates; `active_cycle`
RE-C130.
Evidence `evidence/product-iteration-1574/1575/1576.json` exist and agree
with their REPORTS bodies. Selectively verified in code/tests: id-0 miss
rule and tag-48 AND/OR pre-link handling in `replay/cs_dialogue.py`
`_operand_value` (`command == 0` → 0.0 with executor comment) and
`_predicate` (tag-48 before 0x10/0x14 link requirement, `value != 0`);
`RS_TEST_HERO_PARTY_NAME = 0x04000009` arm with one-string read and
gate-failure 0.0; `item owner %r is not the hero` refusal plus the four-row
guard test `test_non_hero_item_owners_stay_refused_with_reason`; guardian
pin `test_an_unregistered_command_id_reads_as_zero` (3128/3129-3130);
outcome-split pin still `342 / 6 / 10`. Suite `758 OK` and floors are
reported, not rerun here. Cycle file touches are port + tests + evidence +
REPORTS/STATE only per reports; working-tree modifications outside this
cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1574 SUPPORTED the named id-0 class. Native `FUN_1403A010` case `0x30`
(tag 48) calls `FUN_14039888(*(double *)(node+0x40), node)`; that executor
truncates the id, looks it up in `[0x14088DDC]` through `0x14004F14`, runs
the handler only on hit. Miss path `0x140398ED` loads the double at
`0x14090530 = 0.0`. The 65 registered ids start at `0x1000000`, so id 0 is
a genuine miss; 51 packaged tag-48 nodes carry id 0 across 7 members. Port:
`_operand_value` returns 0.0 for id 0, still refuses any other unsupported
id; `_predicate` handles a tag-48 child before the 0x10/0x14 link
requirement (a call child has no such links) as `value != 0`. Packaged
effect: `l4_2.p312_near_vine_guardian` reaches its own page **3128**
(replies 3129, 3130) instead of `incomplete dialogue predicate`. Measured
corpus unchanged (256/736, 295/785, 337/837, 340/840) because the guardian
graph is not a placed entry; the gain is a packaged graph that now
evaluates. Suite **756 OK** (was 754); floors 42/24.
2. 1575 SUPPORTED the adjacent `item`-named target, which resolved to a
party-name gate, not an item command. The two graphs call
`RS_TestHeroHasPartyName` 0x04000009 (handler 0x14041F20); its gate at
`0x14041F31` requires three arguments (`0x14038C6C`) and a mismatch returns
the double at `0x14091560 = 0.0`. Every packaged call passes one string, so
the native answer is 0.0. Port accepts the command with that measured rule;
a three-argument call would raise instead of guessing the party-list
comparison. Effect: `l5_1.p371_skotik` pages **2642** (reply 16306);
corpus 337/837 → **338/838**, with dialog 340/840 → **342/842** (failures
12 → 10). Suite **757 OK**; floor 42 → 43. Strictly the r1 plan scoped the
two guardian rows and left residual `item`/`money` targets out unless
needed; 1574's Next named these two graphs and 1575 cleared them on the
same evaluator path with a measured corpus gain — coherent dependent work,
not fragmentation, benign test-guarded over-delivery and a reason to close
rather than absorb a fourth start.
3. 1576 RECORDED the anchor-scoped reason for the four non-hero item-owner
rows, no behaviour change. `l11_2 (74,66)` Hustler, `l7_1 (114,78)`
Radar_Seller, `l7_2 (152,84)` Garun, `l8_1_1 (38,41)` Mines_Boss read an
item count for a non-hero actor. Natively the handlers resolve the person
through `0x1402914C` and read that inventory through `0x1404BF8C` with
`person+0x10` (C120/C121 chain). The port's save reader decodes only the
hero wallet (`load_hero_wallet` count refs `+0xa8`, amounts `+0xb0`); no
per-actor inventory decode exists, so the value is not derivable from the
save as the port reads it. Named refusal `item owner %r is not the hero`
stays; new guard test pins all four rows and the message. Suite **758 OK**;
floor 24 → 25.
4. Acceptance check. Item 1 MET: the named id-0 class is joined with
registry binding, exact packaged anchors, the binary call site and an
observing regression (guardian 3128); the interval additionally joined the
party-name gate (skotik 2642, 342/842) and left unjoinable rows fail-closed
with named reasons (four non-hero owners, tag-15 store). No fabricated
pages. Item 2 MET: only the bounded evaluator state moved with its
regressions; the C104–C129 joins are not recertified here.

## Corrections and operational assessment

- No product correction: 1574's AND/OR-child move is required, not
optional — a tag-48 call child carries no 0x10/0x14 links, so the link
requirement must be bypassed before reading it as `value != 0`. Code shows
exactly this order.
- Node-count distinction, no contradiction: 51 id-0 nodes across 7 members
packaged, one guardian member evaluated to page; corpus pins correctly did
not move for 1574 because the guardian graph is not a placed entry.
- No fragmentation: registry-miss → party-gate → owner-reason is one
dependent chain on the same `_operand_value`/call-result path; the shared
person-parameter helper and the existing item-count path did not drift.
- Control discipline held: static + save reads, checkable packaged anchors,
one bounded product file plus observing regressions; no game launch, input,
debugger, memory writes, authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY joins;
no gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is static + save reads plus existing tests, needing no
foreground/input. Optional user actions cannot block it.

## Why close rather than extend or revise

The r1 plan named ONE residual class with the fail-closed-reason branch,
and the interval landed it (guardian 3128) plus the adjacent named
`item`-target residual (skotik 2642, 342/842) plus the scoped non-hero
reason (four rows pinned). Extending spends ceiling starts refining joined
arms; revising keeps the same outcome while trading a coherent distinct
successor for rewording. The residuals need distinct methods: per-actor
save decode for the four owners versus the C128-named runtime observation
for the tag-15 store. Decision: close COMPLETED at 3/10 with seven ceiling
starts intentionally unused, and reselect below.

## Next slice (RE-C131 r1)

RE-C131 r1/G2/N3, baseline 1576, review baseline 1576, interval 0/3,
next 1577, review by 1580 (then 3/10), hard ceiling 10. Bind the four
non-hero item-owner rows via a save-derived per-actor inventory source —
the native person→inventory chain (`0x1402914C`, `0x1404BF8C`,
`person+0x10`) against the port's hero-only wallet (`+0xa8`/`+0xb0`) — with
exact packaged anchors, the save decode and the port join through the
existing item-count path with an observing regression, or the exact
anchor-scoped reason it stays fail-closed. Successor alternative in order:
a packaging/save-decidable page-widening slice of the remaining
unsupported 10. Out of scope: tag-15 sense beyond reuse (needs the
C128-named runtime observation), node-tag switch beyond the chosen rows,
operand/tag-21/6/8 semantics beyond reuse, command-id-0/party-name arms
beyond reuse, route-cause retries, panel position-mapping retries,
screen-join retries, save-menu hunt, keyboard delivery retries, live Tk
viewer capture, whole VM, debugger re-arm/single-step implementation, live
patching, native actor activation/AI/follow/combat, live pose/proximity,
native close/audio/world parity beyond the recorded join, new slot/schema,
trade/door/equipment/travel, parked campaign or C100–C130 recertification
beyond reuse. Static + save reads plus one bounded product correction only;
no game launch, no input, no debugger, no memory writes; no
authoritative/legacy writes; run outputs under `project_root/runs/`. Only
operator clears STOP. The C104–C130 joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C130/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C130/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C130/closure.json`. Reporter inputs:
`reviews/archive/RE-C130/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C130-r1-to-RE-C131.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C130-r1-to-RE-C131.json`. ONE verified existing
@task C130 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1577. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1574–1576 canonical bodies (COMPLETED x3),
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1576, then activates successor RE-C131 r1/G2/N3. New review baseline
1576, interval 0/3, next 1577, review by 1580. C129 CLOSED COMPLETED
finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED
PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125
CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved;
C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1
preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED
finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED
PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116
CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved;
C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED
PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED preserved. Reviewer does not edit STATE/status/RESULTS_RU/
product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C130
current_revision: 1
final_revision: 1
original_baseline: 1573
review_baseline: 1576
counted: 3/10
N: 3
interval: 3/3
next: 1577
review_by: 1580
hard_ceiling: 10
preserved_iterations: [1574, 1575, 1576]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C130-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C130/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C130/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C130/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C130-r1-to-RE-C131.pre-transition.json
receipt: reviews/transitions/RE-C130-r1-to-RE-C131.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C130
reporter: one_verified_existing_@task_C130_reporter_before_1577
next_cycle:
  cycle_id: RE-C131
  type: non-hero item-owner inventory source via save decode
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1576
  review_baseline: 1576
  latest_review: reviews/review-RE-C130-r1.md
state_next: RE-C131 r1/G2/N3 at 0/10, review baseline 1576, interval 0/3, next 1577/by 1580
unresolved_blocker: four non-hero item-owner rows need a save-derived per-actor inventory source; tag-15 store still needs the C128-named runtime observation or stays guarded
user_only_blocker: null
```
