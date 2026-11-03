# RE-C140 r1 review — one recorded placed move as a real current-owner record with packaged weight; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C140`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1604–1606 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1603,
final review baseline 1606, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1604 `308983cb...` start
`2026-11-03T16:16:47.926916+00:00` COMPLETED; 1605 `31f4c631...` start
`2026-11-03T16:47:36.953402+00:00` COMPLETED; 1606 `e5368513...` start
`2026-11-03T17:16:11.057958+00:00` COMPLETED — all three body hashes
recomputed from the REPORTS text here and matched. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C140; no other pending gates.
Evidence `evidence/product-iteration-1604/1605/1606.json` exist. Selectively
verified in code (read-only): `apply_person_item_moves` builds the record
from the packaged template's own header fields, deliberately distinct from
the cap-one `apply_person_item_commands` triple (`replay/inventory.py` lines
207–279); the viewer reply handler applies the moves to
`state['current_person_owner']` and clears the stale carried weight
(`replay/input_play.py` lines 4520–4538); `placed_effect_caption` appends the
carried total when the caller computed it (`replay/placed_dialogue.py` lines
29–66); the caption calls the module-level
`input_play.placed_effect_text(state)`, which computes the total from the
binding and caches it (`replay/input_play.py` lines 6038–6063). Suites
`786 -> 787 -> 787 -> 788` and floors `18 -> 19 -> 19 -> 20` are reported,
not rerun here; `--slice` unchanged and evaluator splits unchanged per all
three REPORTS bodies. Cycle file touches are port + tests + evidence +
REPORTS/STATE per REPORTS bodies; working-tree modifications outside this
cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1604 made ONE recorded placed move a real current-owner record and settled
the design by measurement: a dialogue move carries no cap-one restriction, so
the second path `apply_person_item_moves` takes the record header from the
packaged `.itm` template instead of pinning the 0x19/0x28/1 triple. Anchor
`l10_1` (210,125) reply 7629: `SWR_1_02_1` (532) becomes
`CurrentItem(kind=0x00, reference=532, amount=1, raw_flags=0x84,
stack_limit=1)` and `carried_weight` goes **0 → 20** native units (2.0 kg).
A second identical move merges (amount 2) instead of duplicating; removing 2
empties the record; removing what the owner does not carry refuses; unknown
names, identity mismatches and unparseable templates refuse. Template census
pins four headers with weights (w20/w50/w0/w1). The viewer applies the moves
to the binding and clears the cached weight so the detail recomputes. One
fixture gap of the author's own (the test class had no `items` pak) repaired
in place. Suite 787 OK.
2. 1605 showed the record and the carried total in the inventory consumer:
`placed_effect_caption(commands, counts, carried=None)` appends
`Carried weight: 20 native unit(s) (2.0 kg)` after the effect and count text,
so one line states what moved, what the count query answers, and what the
owner now carries. The viewer computes the total from the updated binding via
`inventory.carried_weight` when `state['carried_weight_units']` is absent and
caches it; a missing or corrupt weight source leaves it unstated rather than
printing a partial total. One self-inflicted defect (a local named `carried`
shadowing the new parameter, `TypeError` on `/`) was caught by the first run
and renamed. Suite 787 OK.
3. 1606 exercised the live consumer instead of only the helper: the caption
block was a nested closure inside the viewer's `main`, so it could not run at
all; it now lives at module level as `input_play.placed_effect_text(state)`,
and the caption calls exactly that function. Exercised directly: the
commander-sword line with the count and the 20-unit weight, with
`state['carried_weight_units']` filled from `None` to **20** from the packaged
per-item weight through the real 1604 record (not a constant); with no
applied effect the helper returns `''`, so a stale line cannot appear. Suite
788 OK, floor 19 → 20.
4. Acceptance check. Item 1 MET as written: the recorded move creates a real
record whose header is the packaged template's own, with the packaged weight
participating in `carried_weight` and the result visible in the inventory
consumer — with observing regressions at each layer (record, caption,
consumer), evaluator splits and slice intact, and nothing fabricated
(unknown names refuse, other-owner moves are skipped, zero-amount moves stay
no-ops by the inherited counts path). Item 2 MET: only the bounded join moved
with observing regressions; the C104–C139 joins are not recertified here.

## Corrections and operational assessment

- One real root-shape decision, settled by measurement not force: the strict
cap-one binding cannot serve dialogue moves (kind/flags gate), so the record
side is a deliberate second path reading the template header, with the
distinction stated and pinned rather than hidden.
- Self-caught pin discipline held twice: the missing `items` pak fixture in
1604 and the `carried` shadowing in 1605 — each caught by the first run and
corrected to the measurement.
- No fragmentation: record → caption → live consumer is one dependent chain
on the same viewer path. The arithmetic/session/census/admission arms and the
Zemfira/Alfey routes did not drift.
- Control discipline held: bounded headless/function-level observation with
verified cleanup plus bounded product corrections; no game launch, input
injection, debugger, authoritative/legacy writes. Captured/admitted/PORT_ONLY
labels unchanged: calculated PORT_ONLY record-side join; the native trade
window, tribe table, added time and non-hero inventories stay unmodelled and
the views say so; carried weight still states no maximum.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next slice
carries one recorded placed audio command through the viewer path or states
the anchor-scoped reason it stays dropped. Optional user actions cannot block
it.

## Why close completed rather than extend or revise

The planned target — one recorded placed move as a real current-owner record
with packaged weight in `carried_weight`, visible in the inventory consumer —
is met on both items with three layers of observing pins, and the honest
limits are residual effect families (trade request, audio, tribe/time), not
unattempted steps of this join. Extending spends ceiling starts refining an
already-joined record rule or rewording the same coverage. Revising keeps the
same outcome while trading a distinct successor family for rewording. The
residual needs its own design decision with its own anchor and consumer.
Decision: close COMPLETED at 3/10 with seven ceiling starts intentionally
unused, and reselect below.

## Next slice (RE-C141 r1)

RE-C141 r1/G6/N3, baseline 1606, review baseline 1606, interval 0/3, next
1607, review by 1610 (then 3/10), hard ceiling 10. The inventory family now
owns its effects end to end (counts, records, weight, caption) with three
layers of pins. The next observable gap is the placed audio family: the
evaluator already publishes `audio_commands`, the Kotar path already plays
them through the existing DARE backend into the audio consumer, but
`placed_dialogue_view` drops them — so no placed reply is ever heard or
named. Next slice: carry ONE recorded placed audio command through the
placed-dialogue viewer path and play/name it via the existing backend and
consumer with an observing regression — anchor to be measured in-cycle,
evaluator splits and the `--slice` (10082/[10086, 568]) intact — or the exact
anchor-scoped reason it stays dropped (no audio on the measured pages,
backend gap, consumer gap). Ordered alternative, not co-target: carry the
traded item through the recorded trade-panel request (needs native trade
semantics — the larger subsystem, so it stays second). Out of scope: a second
effect family in the same interval, party-path work (Kotar-only, zero in
placed), trade-panel rework beyond reuse, corpus recounts beyond the split
pins, all-Saves rescans, node-tag switch beyond the join,
operand/tag-21/6/8/13/14/15/16/17/18/id-0/party-name/parameter/clock semantics
beyond reuse, route-cause retries, panel position-mapping retries,
screen-join retries, save-menu hunt, whole VM, debugger re-arm/single-step
beyond a single observation, live patching, native actor
activation/AI/follow/combat, live pose/proximity, native close/audio/world
parity beyond the applied join, new slot/schema, trade/door/equipment/travel,
parked campaign or C100–C140 recertification beyond reuse. Bounded
headless/function-level observation with verified cleanup plus one bounded
product correction only; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C140 joins are not
recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C140/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C140/iteration-reports-before-close.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C140/closure.json`. Reporter inputs:
`reviews/archive/RE-C140/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C140-r1-to-RE-C141.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C140-r1-to-RE-C141.json`. ONE verified existing @task
C140 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE
1607. No reporter for a superseded revision (none exists). Default verifies
authentic completed bridge/actual agent_id and verify-transition, preserves
1604–1606 canonical COMPLETED bodies, Iteration1411/history/lessons and all
accounting, aligns sole STATE/NEXT at 1606, then activates successor RE-C141
r1/G6/N3. New review baseline 1606, interval 0/3, next 1607, review by 1610.
C139 CLOSED PARTIAL finalr1 preserved; C138–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C140
current_revision: 1
final_revision: 1
original_baseline: 1603
review_baseline: 1606
counted: 3/10
N: 3
interval: 3/3
next: 1607
review_by: 1610
hard_ceiling: 10
preserved_iterations: [1604, 1605, 1606]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C140-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C140/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C140/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C140/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C140-r1-to-RE-C141.pre-transition.json
receipt: reviews/transitions/RE-C140-r1-to-RE-C141.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C140
reporter: one_verified_existing_@task_C140_reporter_before_1607
next_cycle:
  cycle_id: RE-C141
  type: one recorded placed audio command carried through the placed-dialogue viewer path and played through the existing DARE backend
  global_milestone: G6
  N: 3
  revision: 1
  baseline_iteration: 1606
  review_baseline: 1606
  latest_review: reviews/review-RE-C140-r1.md
state_next: RE-C141 r1/G6/N3 at 0/10, review baseline 1606, interval 0/3, next 1607/by 1610
unresolved_blocker: native trade window, tribe table, added time and non-hero inventories unmodelled; carried weight states no maximum; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
