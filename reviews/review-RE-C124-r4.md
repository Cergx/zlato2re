# RE-C124 r4 review — placed frame rendered with game text; key press unobserved; extend

Decision: `extend_budget`; `cycle_id` `RE-C124`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All EIGHT
canonical COMPLETED starts/reports 1551–1558 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1550, new review
baseline 1558, counted 8/10 (interval 1/1). Two ceiling starts remain. Next
interval 0/1, next 1559, review by 1559 (then 9/10). Hard ceiling 10.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r4
plan/REPORTS/status, assignment and all eight canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the eight body_sha256/started_utc values; 1558 marker
`11c81ccf...` with start `2026-11-02T06:03:29.582276+00:00`. `reporting:null`:
no pending reporting gate. Evidence `evidence/product-iteration-1558.json`
exists and agrees with the 1558 REPORTS body (ink delta 1078 px vs 200 floor,
`.tmp/out/slice_l93_4_placed.png`, speaker/line/replies named, `*уйти*` = key
568 packaged text). Working-tree modifications outside this cycle preserved
untouched and unattributed.

## What the r4 interval actually did (versus the r4 plan)

1. 1558 SUPPORTED the rendering half of the r4 acceptance. The SLICE run renders
   and saves the placed-dialogue HUD frame through the SAME
   `compose_with_dialogue` call the viewer uses, with a passing ink-delta
   assertion (1078 px vs 200 floor). The frame shows speaker
   «Слуга Чернобога», phrase «Меня ждет суд... Меня ждет суд...», replies
   «1. Какой суд?» / «2. *уйти*» — and `*уйти*` is the packaged text of key
   568, so both reply lines are game text, not placeholders. Suite stays
   733 OK. Product change confined to `replay/input_play.py` (capture only).
2. The r4 plan's acceptance — ONE observed key press in a launched actual Tk
   viewer with a window screenshot — is NOT met. The handler is wired and its
   function executes in a real run, but no interactive session was driven, so
   "player presses `p` and sees this" remains unobserved in a live window.
3. Bounds kept: in-tree product/tests plus real viewer runs only; no game
   launch, input injection, debugger, memory writes, authoritative/legacy
   writes, or unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all eight verbatim.
- No fragmentation: wiring → real-run join → same-call frame is one dependent
  join on the same anchored producer across intervals.
- Control discipline held: fail-closed text (key 568 verified packaged, no
  placeholder), same delivery/presentation/compose machinery (no parallel
  loop), capture-only product change. No fabricated pages.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; no native gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate. Optional user
  actions cannot block independent autonomous work.

## Why extend rather than close or revise

The r4 plan asked for one observed key press plus window screenshot. Only the
frame half landed: the composed picture (player beside a placed NPC presses
`p`, sees this page) exists as an artifact, not an observed window. That
remaining half is one bounded actual-Tk verification with concrete checkable
acceptance — launch the Tk viewer, press `p` beside a placed person, capture a
window screenshot, read the page/speaker back — or record the exact
anchor-scoped reason the key cannot reach the consumer. This is not a repeated
equivalent failure: the live-press shape was attempted zero times, not failed
repeatedly, so no `revise_approach` trigger exists (route not invalidated, no
protected-file change). Closing PARTIAL now would bank the join without its
observed HUD and is the honest fallback if the capture fails. Extension keeps
the normal span (8 spent + 1 = 9/10) and leaves the remaining hold-outs
(random 8, operand/tag-21 8, non-hero inventories 3, entity properties) out of
scope as distinct semantic outcomes.

## Next slice (RE-C124 r5)

RE-C124 r5/G2/N1, original baseline 1550, review baseline 1558, counted 8/10,
interval 0/1, next 1559, review by 1559 (then 9/10), hard ceiling 10. Wire
nothing new: press the already-wired `p` key beside a placed person in a
launched actual Tk viewer and capture the window — one screenshot showing that
placed person's phrase and its numbered replies drawn in the viewer HUD, plus
the status line naming that person — then choose a reply or dismiss; or record
the exact anchor-scoped reason the key cannot reach the consumer. Successor
alternatives in order: close PARTIAL (join implemented, frame rendered with
game text, key-press capture unobserved), then entity-property reads behind
branch variables, non-hero item owners, node-tag switch via a small-tag
dispatch reaching a `D_Say` argument. Out of scope: random-range rows,
operand/tag-21 semantics, non-hero inventories beyond the chosen target,
C104–C123 recertification beyond reuse. One bounded actual-Tk viewer check
only, in a verified viewer window under standing input rules (target-gated
key, foreground identity, mode/STOP/owner gates; C089 clearance is not
perpetual and does not transfer). No native game/DXWnd launch, no debugger, no
memory writes; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C123 joins are not
recertified here.

## Handoff

Superseded r4 plan BEFORE this revision:
`reviews/archive/RE-C124/task-plan-r4.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C124/iteration-reports-before-r5.md`. Same-cycle
disposition (cycle_closed:false):
`reviews/archive/RE-C124/revision4-closure.json`. Recovery:
`reviews/transitions/RE-C124-r4-to-r5.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C124-r4-to-r5.json`. No reporter for
this in-cycle revision.
Default verifies authentic completed bridge/actual agent_id and
verify-revision; preserves 1551–1558 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting; aligns sole STATE/NEXT at
1558 (RE-C124 r5/G2/N1 at 8/10: 1551 page-state binding, 1552 reply producer
with input_play cutover, 1553 second-NPC re-entry with carried-write rule,
suite 727 OK; 1554 viewer consumer through shared delivery/presentation,
suite 730 OK; 1555 target rule from level record with tie refusal, suite 731
OK; 1556 key wiring with pixel helper, suite 732 OK; 1557 real-run join with
triples fix, 1558 placed HUD frame through the same compose call with game
text, suite 733 OK; Tk key-press capture unverified, route intact; successor
r5/G2/N1 one bounded actual-Tk key-press capture with window screenshot,
review baseline 1558, interval 0/1, next 1559/by 1559); then revises to r5. No
REPORTS reset, no cycle activation, no reporter. Reviewer does not edit
STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
