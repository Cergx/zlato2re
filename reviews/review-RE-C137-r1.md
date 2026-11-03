# RE-C137 r1 review — recorded trade-panel request visible through the resource preview; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C137`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1595–1597 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1594,
final review baseline 1597, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1595 `253e6ce4...` start
`2026-11-03T10:40:19.721286+00:00` COMPLETED; 1596 `e2377b0b...` start
`2026-11-03T11:36:26.579934+00:00` COMPLETED; 1597 `b08c6ad2...` start
`2026-11-03T12:03:39.266768+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C137; no other pending gates.
Evidence `evidence/product-iteration-1595/1596/1597.json` exist. Selectively
verified in code (read-only): `placed_dialogue_view` exposes
`trade_panel_requested` from `policy_commands` (`replay/placed_dialogue.py`
lines 46–55); `open_placed_dialogue` returns a `placed_close` view with the
flag only when a closing reply recorded the request, else None (lines
128–150); `ui_panel.trade_preview_for_dialogue` renders `trade.scr` for such
a view and None otherwise (lines 507–517); the viewer reply handler keeps
the `placed_close` view and names the request in the status line
(`replay/input_play.py` lines 4491–4497); the corpus-wide pin walks all 21
recording runs through `open_placed_dialogue`, asserts the flag on each,
renders one 1024×768 preview, and covers the pixel path for the boat-trader
anchor (`tests/test_dialogue_placement.py` lines 1159–1313). Suites
`778 -> 779 -> 780` and floors `13/29` are reported, not rerun here. Cycle
file touches are port + tests + evidence + REPORTS/STATE per REPORTS bodies;
working-tree modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1595 corrected the plan anchor by measurement instead of forcing it: the
named `l7_1` (114, 78) reply 12220 closes with `policy_commands` empty, so it
cannot demonstrate the join. A corpus scan of both halves found **21** runs
that do record `RS_PassToTradePanel`, and the join was built on `l13_1`
(81, 46) `l13_1.p517_boat_trader` page 8868 reply 3498. Join:
`placed_dialogue_view` exposes `trade_panel_requested`,
`open_placed_dialogue` returns a `placed_close` view (instead of None) when
a closing reply recorded the request, `ui_panel.trade_preview_for_dialogue`
renders the game's own `trade.scr` 1024×768 preview, and the viewer's status
line names it. Contract note: a plain closing reply now answers None rather
than raising, which is the viewer's existing "closed the conversation"
branch; the older test pinned the raise and was updated with the reason.
Splits unchanged (entry 352/857 zero refusals, reply 268/338/0/1), slice
intact. Suite 779 OK.
2. 1596 pinned the join at its measured size — 21 runs, no product change:
the viewer's own pixel path (`placed_view_at_player_pixels` with
`session_inputs`) returns the `placed_close` view with the flag for the
pinned anchor, so the handler branch is exercised through the consumer entry
point, not only the opener. A drop or an addition now fails a test. Suite
780 OK.
3. 1597 strengthened the pin from one sample to the full set — no product
change: all **21** recording runs are walked, each built through
`open_placed_dialogue` with its re-entry state, each asserting the flag
(page-level views where the request precedes a page, `placed_close` for the
closing-reply majority), plus one rendered 1024×768 `trade.scr` preview.
A per-anchor drop or a preview regression now fails on that run. Splits
unchanged; suite 780 OK.
4. Acceptance check. Item 1 MET three times over: one recorded trade-panel
request joined through the existing resource preview at a measured anchor,
pinned at measured size, then walked over every recording run, with the
evaluator splits and the slice regression intact and no fabricated pages or
invented trade state. Item 2 MET: only the bounded join moved, with
observing regressions; the C104–C136 joins are not recertified here.

## Corrections and operational assessment

- One real anchor correction, decided by corpus measurement, not by forcing
the plan's named anchor: `l7_1`/12220 records nothing; `l13_1`/3498 does.
- No fragmentation: measure-and-join → size pin → corpus-wide walk is one
dependent chain on the same viewer path. The arithmetic/session/census/
admission arms and the Zemfira/Alfey routes did not drift.
- Control discipline held: bounded headless/function-level observation with
verified cleanup plus one bounded product correction; no game launch, input
injection, debugger, authoritative/legacy writes. Captured/admitted/
PORT_ONLY labels unchanged: calculated PORT_ONLY join; the native trade
window stays unmodelled and the view says so.
- Honest residual, all named and non-refusal: the native trade-panel
contents remain unmodelled (fail-closed analogue with the request visible
through the existing `trade.scr` preview); the recorded `item_commands`/
`party_commands` families are still not surfaced through the
placed-dialogue viewer path — `placed_dialogue_view`/`open_placed_dialogue`
carry only the trade-panel flag while the Kotar path already applies
`item_commands` via `apply_person_item_commands` — which is the coherent
successor below. Reply/dismiss Tk steps stay function-level only (the 1588
focus limitation, unchanged and not retried here).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is ONE coherent outcome on the second recorded effect family (see
below) with an observing regression. Optional user actions cannot block it.

## Why close completed rather than extend or revise

The planned target — ONE recorded `trade-panel` request joined through the
existing resource preview with an observing regression, or the exact
anchor-scoped reason it stays recorded — is met and then pinned twice over:
measured anchor correction, size pin through the consumer pixel path, and a
corpus-wide walk where every recording run must yield a flagged view. There
is no second trade-panel request left to join in this interval, and the
remaining recorded effects (`item_commands`/`party_commands`) are a distinct
consumer contract, not a rewording of this one. Extending keeps the same
outcome while trading a distinct successor for rewording; revising re-aims
inside an interval whose target is already exceeded. Decision: close
COMPLETED at 3/10 with seven ceiling starts intentionally unused, and
reselect below.

## Next slice (RE-C138 r1)

RE-C138 r1/G2/N3, baseline 1597, review baseline 1597, interval 0/3,
next 1598, review by 1601 (then 3/10), hard ceiling 10. The trade-panel
request is now visible through the existing `trade.scr` preview while the
other two recorded effect families still have no placed-viewer surface:
`placed_dialogue_view`/`open_placed_dialogue` carry only the trade-panel
flag, so a recorded `item_commands`/`party_commands` effect on a placed page
or closing reply is still dropped by the viewer (the Kotar calculated path
already applies `item_commands` through `apply_person_item_commands`; the
placed path does not). Next slice: surface ONE recorded `item_commands` or
`party_commands` effect through the placed-dialogue viewer path with an
observing regression — anchor to be measured in-cycle (a placed run whose
page records one of these families), evaluator splits and the
`--slice` (10082/[10086, 568]) intact — or the exact anchor-scoped reason it
stays recorded-only. Ordered alternatives, not co-targets: native
save/world parity for ONE joined effect, or a G5 surface. Out of scope: Tk
key/digit/Escape retries, trade-panel rework beyond reuse, a second effect
family in the same interval, corpus recounts beyond the split pins,
all-Saves rescans, node-tag switch beyond the join, operand/tag-21/6/8/13/
14/15/16/17/18/id-0/party-name/parameter/clock semantics beyond reuse,
route-cause retries, panel position-mapping retries, screen-join retries,
save-menu hunt, whole VM, debugger re-arm/single-step beyond a single
observation, live patching, native actor activation/AI/follow/combat, live
pose/proximity, native close/audio/world parity beyond the recorded join,
new slot/schema, door/equipment/travel, parked campaign or C100–C137
recertification beyond reuse. Bounded headless/function-level observation
with verified cleanup plus one bounded product correction only; no
authoritative/legacy writes; run outputs under `project_root/runs/`. Only
operator clears STOP. The C104–C137 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C137/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C137/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C137/closure.json`. Reporter inputs:
`reviews/archive/RE-C137/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C137-r1-to-RE-C138.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C137-r1-to-RE-C138.json`. ONE verified existing
@task C137 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1598. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1595–1597 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1597, then activates successor RE-C138 r1/G2/N3. New review baseline
1597, interval 0/3, next 1598, review by 1601. C136 CLOSED COMPLETED
finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved; C134 CLOSED
COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132
CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved;
C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1
preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL
finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED
PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123
CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved;
C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL
finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1
preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL
finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111
CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/
C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED
preserved. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence,
dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C137
current_revision: 1
final_revision: 1
original_baseline: 1594
review_baseline: 1597
counted: 3/10
N: 3
interval: 3/3
next: 1598
review_by: 1601
hard_ceiling: 10
preserved_iterations: [1595, 1596, 1597]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C137-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C137/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C137/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C137/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C137-r1-to-RE-C138.pre-transition.json
receipt: reviews/transitions/RE-C137-r1-to-RE-C138.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C137
reporter: one_verified_existing_@task_C137_reporter_before_1598
next_cycle:
  cycle_id: RE-C138
  type: recorded item/party effects made visible through the placed-dialogue viewer path
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1597
  review_baseline: 1597
  latest_review: reviews/review-RE-C137-r1.md
state_next: RE-C138 r1/G2/N3 at 0/10, review baseline 1597, interval 0/3, next 1598/by 1601
unresolved_blocker: native trade window unmodelled (fail-closed analogue with the request visible through the trade.scr preview); recorded item_commands/party_commands not surfaced through the placed-dialogue viewer path; reply/dismiss Tk steps function-level only (non-foreground focus limit with isolated-Tk control); native session/save/world parity stays open
user_only_blocker: null
```
