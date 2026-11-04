# RE-C148 r1 review — every carried family routes on the live reply path; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C148`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1632–1634 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1631,
final review baseline 1634, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1632 `20d634c7...` start
`2026-11-04T09:38:42.660540+00:00` COMPLETED; 1633 `637cc1cc...` start
`2026-11-04T10:07:22.391221+00:00` COMPLETED; 1634 `322d5efe...` start
`2026-11-04T10:36:50.327962+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C148; no other pending
gates. Evidence `evidence/product-iteration-1632/1633/1634.json` and
`runs/iteration1632/1633/1634-c148/` iteration reports are present;
contents below are taken from the canonical REPORTS bodies, not rerun
here. Selectively verified in code (read-only): the reply-handler branch
covers all eight families (`replay/input_play.py` elif 4510–4517); the
wording branches on `next_view['kind']` (`placed_close` says the reply
closed the conversation, `placed_dialogue` names the page and reply
count, 4568–4576); the naming half is the pure `effect_status_notes`
(6069–6105, seven families; audio named by `play_view_audio`); the close
gate field set ( `replay/placed_dialogue.py` 231–236) is identical to the
branch field set, so a `placed_close` (`phrase_key=None`) never reaches
the plain-page else; the three regressions pin the branch fields, the
all-family notes, and the 211-close census
(`tests/test_placed_dialogue.py` 1316–1444). Suites `801 -> 802 -> 803`
and floors `33 -> 34 -> 35` are reported, not rerun here; `--slice`
unchanged and evaluator splits unchanged per all three REPORTS bodies
(entry 352/857 zero refusals, reply 269/338/0/0). Cycle file touches are
port + tests + evidence + REPORTS per REPORTS bodies. Working-tree
modifications outside this cycle preserved untouched. Reviewer writes only
this review, the archive copies, the closure/reporter-inputs, the
transition receipts, the successor plan plus fresh REPORTS header, and the
prepend-only GLOBAL/USER entries below.

## What the r1 interval actually did (versus the r1 plan)

1. 1632 repaired the live routing defect the C147 close named: the branch
tested only `trade_panel_requested`/`item_commands`/`party_commands`, so a
close carrying only a tribe relation, parameter set, state write or
deferred request fell to the plain-page branch. It now also tests
`audio_commands`, `deferred_commands`, `state_writes`, `tribe_relations`
and `person_parameters_set`. The wording no longer says "closed the
conversation" for a page that merely carries effects (`l1_1` 5190 keeps
its page): it branches on `next_view['kind']`. Pinned by an inspection
test asserting all eight fields appear in the condition. Suite 801 OK.
2. 1633 extracted the naming half as the pure `input_play.effect_status_notes(view)`:
one note per family in handler print order; the handler keeps only the
mutations. A synthetic all-family view produces exactly the seven expected
notes (`trade.scr` preview, 1 item, 2 party, 1 deferred `amulet_3`, 2
writes `intel=9, item=0`, 1 tribe relation, 1 param `REPUTATION=46`), and
`effect_status_notes(None)` is empty. The notes previously lived inside a
Tk closure and could not be tested; 1632's routing test alone could route a
family and still leave it unnamed. Suite 802 OK.
3. 1634 censused the effect-carrying closes through the stored view with
`effect_status_notes` (what the handler prints): **211** closes, **204**
single-family and **7** two-family; pinned multi `l10_1_3` reply 4456
(`result=0` + tribe relation), with `l14_1` 10383 and `l19_2` 312 as
trade + write. A standalone probe measured 140 because it omitted the
fixed session parameters; the test loop (with `dialog_enabled`,
`random_seed`, `days_from_beginning`) is authoritative and the difference
is recorded, not explained away. Suite 803 OK.
4. Acceptance check. Item 2 MET: only the bounded join moved with observing
regressions; the C104–C147 joins are not recertified here. Item 1 MET as
written: every carried family routes on the live path (eight-field branch,
gate/branch sets identical so no `placed_close` reaches the `%d` else),
the close wording is kind-branched, per-family naming is pinned
(synthetic all-family plus the 211-close census with the 4456 multi pin),
splits and slice intact, no fabricated effects, no save mutation. The one
remaining unverified link — the live Tk status line itself (foreground
window needed since 1588; this interval forbade Tk key retries by
boundary) — is a distinct capture outcome, not a failure of this routing
interval.

## Corrections and operational assessment

- Real coverage, not re-derivation: routing repair (1632) → naming
extraction plus synthetic pin (1633) → corpus-wide close census (1634) is
one dependent chain on the reply-handler path C147 left open.
- Fallback repair is by routing, stated exactly: the else still formats
`phrase_key` with `%d`, but it is unreachable for closes — the close gate
returns `None` (handled above the branch) for effect-free closes and every
`placed_close` carries an effect the branch now tests. Gate and branch
field sets were read and are identical; no `None`-as-`%d` path remains.
- Pin discipline held: entry 352/857 zero refusals, reply 269/338/0/0 and
`--slice` (10082/[10086, 568]) intact throughout; floors 33/34/35 track the
new routing/naming/census tests.
- Control/boundary discipline held: bounded headless/function-level
observation with verified cleanup plus bounded product corrections only;
no game launch, input injection, debugger, authoritative/legacy writes.
Calculated PORT_ONLY only; the native tribe-relation table stays
unmodelled — stated, not claimed. Reply/dismiss Tk steps stay
function-level only; native session/save/world parity stays open.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the residual
is one narrow live-capture run with a stated contract below.

## Why close completed rather than extend or revise

The r1 target's substance is durably delivered: the exact C147 residual
(family-only views bypassing status naming, `%d`-on-`None` close fallback)
is fixed at the model level — eight-field branch, kind-branched wording,
pure naming function with synthetic pin, 211-close census with multi pin —
with splits/slice intact and no fabricated state. Extending spends ceiling
starts on live-pixel wording while the capture is a clean distinct
outcome; revising keeps the same outcome for more words. The interval spent
its N=3 budget honestly at 3/10 with the routing line worth keeping, so:
close COMPLETED at 3/10 with seven ceiling starts intentionally unused,
stop the routing line here, and carry the live status-line capture as the
narrow successor below.

## Next slice (RE-C149 r1)

RE-C149 r1/G2/N3, baseline 1634, review baseline 1634, interval 0/3,
next 1635, review by 1638 (then 3/10), hard ceiling 10. Capture the LIVE
Tk status line for effect-carrying reply closes: drive the viewer reply
path with foreground input (`p` plus a digit reply) on the pinned anchors
(tribe-only `l10_1_3` 4456, param page `l1_1` 5190, writes-only Alfey
13764, trade+write `l14_1` 10383), screenshot the status line showing the
named effects, and pin one captured status-string regression through the
stored-view anchors — with the unchanged evaluator splits (entry 352/857
zero refusals; reply 269/338/0/0) and the `--slice` regression. Do NOT
model native tribe tables or drain timing; an uncapturable consumer closes
partial with the explicit reason. Ordered alternative, not a co-target:
native save/world parity, actor/AI or a G5 surface, none of which the
dialogue path reaches. Out of scope: a second outcome in the same
interval, party-path work (Kotar-only, zero in placed), trade-panel rework
beyond reuse, corpus recounts beyond the split pins, all-Saves rescans,
node-tag switch beyond the join, operand/tag semantics beyond reuse,
route-cause retries, panel position-mapping retries, screen-join retries,
save-menu hunt, whole VM, debugger re-arm/single-step beyond a single
observation, live patching, native actor activation/AI/follow/combat, live
pose/proximity, native close/audio/world parity beyond the applied join,
new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C148 recertification beyond reuse. Bounded foreground Tk observation
with verified cleanup plus one bounded product correction only; runtime
copies only under `runtime/disposable/work`, never `base`; no
authoritative/legacy writes; run outputs under `project_root/runs/`. Only
operator clears STOP. The C104–C148 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C148/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C148/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C148/closure.json`. Reporter inputs:
`reviews/archive/RE-C148/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C148-r1-to-RE-C149.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C148-r1-to-RE-C149.json`. ONE verified existing
@task C148 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1635. No reporter for a superseded revision (none in this
interval). Default verifies authentic completed bridge/actual agent_id
and verify-transition, preserves 1632–1634 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1634, then activates successor RE-C149 r1/G2/N3. New
review baseline 1634, interval 0/3, next 1635, review by 1638. C147
CLOSED PARTIAL finalr1 preserved; C146–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C148
current_revision: 1
final_revision: 1
original_baseline: 1631
review_baseline: 1634
counted: 3/10
N: 3
interval: 3/3
next: 1635
review_by: 1638
hard_ceiling: 10
preserved_iterations: [1632, 1633, 1634]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C148-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C148/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C148/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C148/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C148-r1-to-RE-C149.pre-transition.json
receipt: reviews/transitions/RE-C148-r1-to-RE-C149.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C148
reporter: one_verified_existing_@task_C148_reporter_before_1635
next_cycle:
  cycle_id: RE-C149
  type: live Tk status-line capture for effect-carrying reply closes — drive the viewer reply path with foreground input and screenshot the named status
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1634
  review_baseline: 1634
  latest_review: reviews/review-RE-C148-r1.md
state_next: RE-C149 r1/G2/N3 at 0/10, review baseline 1634, interval 0/3, next 1635/by 1638
unresolved_blocker: routing and naming verified by branch inspection plus synthetic views plus the stored-view 211-close census, but the live Tk status line itself is still not captured (foreground window needed since 1588; this interval forbade Tk key retries); tribe effect recorded not modelled (handler 0x14040078, constant 0.0); reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
