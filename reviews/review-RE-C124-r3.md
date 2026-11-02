# RE-C124 r3 review — key wired and executed by a real run; key press unobserved; extend

Decision: `extend_budget`; `cycle_id` `RE-C124`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All SEVEN
canonical COMPLETED starts/reports 1551–1557 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1550, new review
baseline 1557, counted 7/10 (interval 2/2). Three ceiling starts remain. Next
interval 0/1, next 1558, review by 1558 (then 8/10). Hard ceiling 10.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r3
plan/REPORTS/status, assignment and all seven canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the seven body_sha256/started_utc values consistent with
the assignment facts — no provenance variance to reconcile. `reporting:null`:
no pending reporting gate. Evidence files `evidence/product-iteration-1556.json`
and `evidence/product-iteration-1557.json` exist and agree with the REPORTS
bodies. Read-only spot-check confirms the shipped surface: `placed_view` /
`placed_error` state; HUD branch drawing `placed_view['lines']` / `['speaker']`
through the same `overlay_dialogue` / `compose_with_dialogue` used for PORT_ONLY
text, in fit and scaled modes; keys `p` (PORT_ONLY only), `1–9`, `Escape`, each
writing a status line; `input_play.placed_view_at_player_pixels` relating player
pixels to level cells via the renderer's own `PERSON_UNIT`; `dialogue_entry.
configured_area_save_inputs` returning the configured save's variables as
`(name, value, flags)` triples plus the hero's item counts from the same payload.
Working-tree modifications outside this cycle preserved untouched and unattributed.

## What the r3 interval actually did (versus the r3 plan)

1. 1556 SUPPORTED the wiring. The Tk key handler and HUD branch are in `play()`:
`p` opens the nearest placed person's page, digits choose a reply through
`choose_placed_reply`, `Escape` dismisses. The exact function the key calls is
verified headlessly: pixel (480, 171) = cell (40, 19) finds Алфей, page 13762;
pixel (12, 12) finds nobody. Suite 731 → 732 OK.
2. 1557 SUPPORTED the real-run join. `python -m replay.input_play --slice`
executes the same function and prints the placed join: l93_4 Слуга Чернобога
page 10082, replies [10086, 568], with its page line. Doing so exposed and fixed
a real defect: `configured_area_save_inputs` returned a dict where the page
builder needs triples (`too many values to unpack`). Suite 732 → 733 OK.
3. Bounds kept: in-tree product/tests plus one real viewer run only; no game
launch, input injection, debugger, memory writes, authoritative/legacy writes,
or unrelated process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all seven verbatim.
- No fragmentation: wiring → real-run execution is one dependent join on the
  same anchored producer across one interval.
- Control discipline held: fail-closed text (no placeholder pages), fail-closed
  publishing (DISPLAYED/UNCHANGED only), fail-closed targeting (`None`/raise,
  never a guess), same delivery/presentation machinery (no parallel loop).
  No fabricated pages.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; no native gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate. Optional user
  actions cannot block independent autonomous work.

## Why extend rather than close or revise

The r3 plan asked to wire ONE Tk key plus HUD hook. Both landed, and the called
function is executed by a real viewer run printing a real placed page — but the
composed picture (player stands near a placed person, presses `p`, sees that
page in the HUD) is not captured: the Tk key press itself is unobserved. That is
one bounded actual-Tk verification with concrete checkable acceptance: launch
the Tk viewer, press `p` beside a placed person, capture a screenshot, and read
the page/speaker back — or record the exact anchor-scoped reason the key cannot
reach the consumer. Three ceiling starts remain; one suffices, and target-gated
Win32 input to a Tk window is available under the standing C089 clearance.
Closing PARTIAL now would bank the join without its observed HUD and is the
honest fallback if the capture fails; revising the method is unwarranted (route
not invalidated, no protected-file change, no repeated equivalent failures with
no in-plan alternative). Extension keeps the normal 3–5+1 span (7 spent + 1 =
8/10) and leaves the remaining hold-outs (random 8, operand/tag-21 8, non-hero
inventories 3, entity properties) out of scope as distinct semantic outcomes.

## Next slice (RE-C124 r4)

RE-C124 r4/G2/N1, original baseline 1550, review baseline 1557, counted 7/10,
interval 0/1, next 1558, review by 1558 (then 8/10), hard ceiling 10. Wire
nothing new: press the already-wired `p` key beside a placed person in a
launched actual Tk viewer and capture the HUD — one screenshot showing that
placed person's phrase and its numbered replies drawn in the viewer, plus the
status line naming that person — then choose a reply or dismiss; or record the
exact anchor-scoped reason the key cannot reach the consumer. Successor
alternatives in order: close PARTIAL (join implemented and executed by a real
run, key-press capture unobserved), then entity-property reads behind branch
variables, non-hero item owners, node-tag switch via a small-tag dispatch
reaching a `D_Say` argument. Out of scope: random-range rows, operand/tag-21
semantics, non-hero inventories beyond the chosen target, C104–C123
recertification beyond reuse. One bounded actual-Tk viewer check only, in a
verified viewer window under standing input rules (target-gated key, foreground
identity, mode/STOP/owner gates; C089 clearance is not perpetual and does not
transfer). No native game/DXWnd launch, no debugger, no memory writes; no
authoritative/legacy writes; run outputs under `project_root/runs/`. Only
operator clears STOP. The C104–C123 joins are not recertified here.

## Handoff

Superseded r3 plan BEFORE this revision:
`reviews/archive/RE-C124/task-plan-r3.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C124/iteration-reports-before-r4.md`. Same-cycle
disposition (cycle_closed:false):
`reviews/archive/RE-C124/revision3-closure.json`. Recovery:
`reviews/transitions/RE-C124-r3-to-r4.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C124-r3-to-r4.json`. No reporter for
this in-cycle revision.
Default verifies authentic completed bridge/actual agent_id and
verify-revision; preserves 1551–1557 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting; aligns sole STATE/NEXT at
1557 (RE-C124 r4/G2/N1 at 7/10: 1551 page-state binding, 1552 reply producer
with input_play cutover, 1553 second-NPC re-entry with carried-write rule,
suite 727 OK; 1554 viewer consumer through shared delivery/presentation,
suite 730 OK; 1555 target rule from level record with tie refusal, suite 731
OK; 1556 key wiring with pixel helper, suite 732 OK; 1557 real-run join with
triples fix, suite 733 OK; Tk key-press capture unverified, route intact;
successor r4/G2/N1 one bounded actual-Tk key-press capture, review baseline
1557, interval 0/1, next 1558/by 1558); then revises to r4. No REPORTS reset, no
cycle activation, no reporter. Reviewer does not edit STATE/status/RESULTS_RU/
product/evidence, dispatch, activate, stage or commit.
