# RE-C138 r1 review — recorded item effects visible through the placed-dialogue viewer path; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C138`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1598–1600 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1597,
final review baseline 1600, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1598 `6d952be3...` start
`2026-11-03T12:45:17.255092+00:00` COMPLETED; 1599 `f0eec03c...` start
`2026-11-03T13:16:23.350795+00:00` COMPLETED; 1600 `a3e11bc0...` start
`2026-11-03T13:44:45.221996+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C138; no other pending gates.
Evidence `evidence/product-iteration-1598/1599/1600.json` exist. Selectively
verified in code (read-only): the executed ledger publishes each move to
`item_commands` (`replay/cs_dialogue.py` lines 545–556); `view_effects`
returns the trade flag plus item/party tuples (`replay/placed_dialogue.py`
lines 29–48); both the page view and the `placed_close` builder carry all
three, and a closing reply recording any effect yields a view instead of
None (lines 68–73, 150–166); the viewer reply handler names the effects in
the status line (`replay/input_play.py` lines 4491–4509); the consumer pixel
path forwards session inputs to the same opener (lines 151–181); the anchor
pin covers opener and pixel path (`tests/test_placed_dialogue.py` lines
403–458) and the corpus-wide effect net pins every count split by page vs
reply (`tests/test_dialogue_placement.py` lines 1316–1398). Suites
`780 -> 782 -> 783 -> 783` and floors `13/15`, `29/30` are reported, not
rerun here. Cycle file touches are port + tests + evidence + REPORTS/STATE
per REPORTS bodies; working-tree modifications outside this cycle preserved
untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1598 found a real product gap by measurement instead of forcing the join:
the first scan found zero pages and zero replies with item effects — not a
corpus absence but the executed item ledger from 1581 intercepting every
packaged `RS_PersonAddItem`/transfer for later count queries while never
filling `item_commands`. Fix: the ledger appends each move (person, item,
amount, direction in/out) to `item_commands` while still answering counts.
`view_effects` exposes trade flag + item + party tuples; page view and
`placed_close` carry all three; a closing reply recording any effect now
produces a view; the viewer status names them. Measured: replies with item
effects 0 → 6. Pinned anchor: `l10_1` (210,125)
`l10.p540_turbernian_commander` reply 7629 →
`{'command_id': 0x05000004, 'person': 'Hero', 'reference': 'SWR_1_02_1',
'amount': 1.0, 'direction': 'in'}`. Suite 782 OK.
2. 1599 measured and pinned the whole effect surface — no product change:
463 state writes (95 pages, 309 replies), 9 item moves (6 replies), 27
policy effects (all replies), 69 audio commands (35/34), 1 deferred quest
request (a reply); `party_commands` 0 because the party commands belong to
the Kotar route, which is not a placed graph — a corpus fact, not a
modelling gap, stated in the test docstring. Every count is split by page
vs reply. Suite 783 OK.
3. 1600 pinned the join through the consumer entry point — no product
change: `placed_view_at_player_pixels` with the session inputs plus the
reply's reentry state returns the same commander tuple, so the handler
branch is covered, not only the opener. Suite 783 OK.
4. Acceptance check. Item 1 MET three times over: one recorded
`item_commands` effect joined through the placed-dialogue viewer path at a
measured anchor with an observing regression, then measured corpus-wide,
then covered through the viewer pixel path, with the evaluator splits and
the slice regression intact and no fabricated pages or invented item/party
state. Item 2 MET: only the bounded join moved, with observing regressions;
the C104–C137 joins are not recertified here.

## Corrections and operational assessment

- One real root-cause correction, decided by zero-hit measurement: the
ledger swallowed every packaged move; publishing moves to `item_commands`
while retaining count answers fixed the whole family (0 → 6), not one
anchor.
- No fragmentation: gap fix → surface pin → consumer-path pin is one
dependent chain on the same viewer path. The arithmetic/session/census/
admission arms and the Zemfira/Alfey routes did not drift.
- Control discipline held: bounded headless/function-level observation with
verified cleanup plus one bounded product correction; no game launch, input
injection, debugger, authoritative/legacy writes. Captured/admitted/
PORT_ONLY labels unchanged: calculated PORT_ONLY join; the native trade
window contents, tribe table, added time and non-hero inventories stay
unmodelled and the views say so.
- Honest residual, all named and non-refusal: effects are no longer dropped
anywhere in the placed path, but they are listed as recorded — the placed
path does not apply them to the Hero owner binding/inventory consumer (the
Kotar calculated path does via `apply_person_item_commands`); `party_commands`
stays 0 in placed runs by corpus construction; reply/dismiss Tk steps stay
function-level only (the 1588 focus limitation, unchanged and not retried
here).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice leaves the dialogue corpus and applies ONE recorded effect to its
consumer (see below). Optional user actions cannot block it.

## Why close completed rather than extend or revise

The planned target — ONE recorded `item_commands` or `party_commands`
effect surfaced through the placed-dialogue viewer path with an observing
regression, or the exact anchor-scoped reason it stays recorded — is met
and then pinned twice over: root-cause fix with a measured anchor, a
corpus-wide effect net where every family count is split by page vs reply,
and a consumer-pixel-path pin where the handler branch sees the same tuple.
There is no second placed effect family left to join in this interval
(`party_commands` is Kotar-only by corpus fact), and applying the recorded
effect to the owner/inventory consumer is a distinct consumer contract, not
a rewording of this one. Extending keeps the same outcome while trading a
distinct successor for rewording; revising re-aims inside an interval whose
target is already exceeded. Decision: close COMPLETED at 3/10 with seven
ceiling starts intentionally unused, and reselect below.

## Next slice (RE-C139 r1)

RE-C139 r1/G3/N3, baseline 1600, review baseline 1600, interval 0/3,
next 1601, review by 1604 (then 3/10), hard ceiling 10. The placed path now
lists every recorded effect but does not own any of them: the commander
reply 7629 records `RS_PersonAddItem('Hero','SWR_1_02_1',1.0)` and the view
carries it, while the Hero `ScriptPersonOwnerBinding`/`CurrentInventory`
is untouched (the Kotar calculated path already applies `item_commands`
through `apply_person_item_commands`; the placed path does not). Next
slice: apply ONE recorded placed item effect to the Hero inventory owner
and make it visible in the inventory consumer (owner binding plus carried
weight / item name-count caption) with an observing regression — anchor to
be measured in-cycle (expected the commander 7629 grant, re-measured not
assumed), evaluator splits and the `--slice` (10082/[10086, 568]) intact —
or the exact anchor-scoped reason it stays recorded-only (no owner binding
in the placed path, non-hero owner, missing templates). Ordered
alternatives, not co-targets: native save/world parity for the same effect,
or a G5 surface. Out of scope: a second effect family in the same interval,
party-path work (Kotar-only, zero in placed), trade-panel rework beyond
reuse, corpus recounts beyond the split pins, all-Saves rescans, node-tag
switch beyond the join, operand/tag-21/6/8/13/14/15/16/17/18/id-0/party-name/
parameter/clock semantics beyond reuse, route-cause retries, panel
position-mapping retries, screen-join retries, save-menu hunt, whole VM,
debugger re-arm/single-step beyond a single observation, live patching,
native actor activation/AI/follow/combat, live pose/proximity, native
close/audio/world parity beyond the applied join, new slot/schema,
trade/door/equipment/travel, parked campaign or C100–C138 recertification
beyond reuse. Bounded headless/function-level observation with verified
cleanup plus one bounded product correction only; no authoritative/legacy
writes; run outputs under `project_root/runs/`. Only operator clears STOP.
The C104–C138 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C138/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C138/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C138/closure.json`. Reporter inputs:
`reviews/archive/RE-C138/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C138-r1-to-RE-C139.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C138-r1-to-RE-C139.json`. ONE verified existing
@task C138 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1601. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1598–1600 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1600, then activates successor RE-C139 r1/G3/N3. New review baseline
1600, interval 0/3, next 1601, review by 1604. C137 CLOSED COMPLETED
finalr1 preserved; C136 CLOSED COMPLETED finalr1 preserved; C135 CLOSED
COMPLETED finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133
CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved;
C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1
preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL
finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED
PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124
CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122
CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved;
C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1
preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116
CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved;
C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED
PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED
PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103
PARTIAL; C102 COMPLETED preserved. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C138
current_revision: 1
final_revision: 1
original_baseline: 1597
review_baseline: 1600
counted: 3/10
N: 3
interval: 3/3
next: 1601
review_by: 1604
hard_ceiling: 10
preserved_iterations: [1598, 1599, 1600]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C138-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C138/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C138/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C138/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C138-r1-to-RE-C139.pre-transition.json
receipt: reviews/transitions/RE-C138-r1-to-RE-C139.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C138
reporter: one_verified_existing_@task_C138_reporter_before_1601
next_cycle:
  cycle_id: RE-C139
  type: recorded placed item effect applied to the Hero inventory owner and visible in the inventory consumer
  global_milestone: G3
  N: 3
  revision: 1
  baseline_iteration: 1600
  review_baseline: 1600
  latest_review: reviews/review-RE-C138-r1.md
state_next: RE-C139 r1/G3/N3 at 0/10, review baseline 1600, interval 0/3, next 1601/by 1604
unresolved_blocker: placed effects listed as recorded but not applied to the Hero owner/inventory consumer; party_commands zero in placed runs by corpus fact (Kotar-only); native trade window/tribe table/added time/non-hero inventories unmodelled; reply/dismiss Tk steps function-level only (non-foreground focus limit with isolated-Tk control); native session/save/world parity stays open
user_only_blocker: null
```
