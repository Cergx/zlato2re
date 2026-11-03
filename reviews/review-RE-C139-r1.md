# RE-C139 r1 review — placed item effects applied to the Hero counts and named in the caption; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C139`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1601–1603 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1600,
final review baseline 1603, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1601 `47051330...` start
`2026-11-03T14:17:00.301715+00:00` COMPLETED; 1602 `0ff23642...` start
`2026-11-03T14:49:14.438665+00:00` COMPLETED; 1603 `af530562...` start
`2026-11-03T15:18:06.107503+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C139; no other pending gates.
Evidence `evidence/product-iteration-1601/1602/1603.json` exist. Selectively
verified in code (read-only): `apply_item_commands` applies the Hero side of
recorded `item_commands` to the counts map in order, skips another person's
side, refuses unknown names and non-numeric amounts, floors outgoing moves
at zero, starts unknown-but-packaged grants from zero, and treats
zero-amount moves as no-ops without materialising a zero key
(`replay/dialogue_entry.py` lines 292–339); `placed_effect_caption` names
the Hero move with the count the consumer now reports and names the paired
other-owner move separately, with empty commands yielding the empty string
(`replay/placed_dialogue.py` lines 29–61); the viewer reply handler applies
the Hero side into `state['hero_item_counts']` and records
`state['placed_applied_effect']`, and the inventory caption renders the
effect caption from it (`replay/input_play.py` lines 1313–1321 and
4508–4526); the corpus pin measures 6 applied / 4 changed / 0 refused with
the four changed anchors named
(`tests/test_placed_dialogue.py` lines 483–649). Suites
`783 -> 784 -> 785 -> 786` and floors `15 -> 16 -> 17 -> 18` are
reported, not rerun here; `--slice` unchanged and evaluator splits
unchanged per all three REPORTS bodies. Cycle file touches are port +
tests + evidence + REPORTS/STATE per REPORTS bodies; working-tree
modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1601 applied ONE recorded placed item effect to the Hero counts-side
owner and corrected both of my first-pin mistakes by measurement: the
corpus has 9 recorded item moves over 6 replies whose owners are not all
the Hero (the anarchists agent's two `MON_1_0_1` moves name
`L10.P543_Anarchists_Agent`, correctly skipped as another inventory), and
the anchor that fits is `l4_2` (181,131) `l4_1.p308_provider` reply 5546
with the packaged pair `Hero in 1 MON_1_0_1` plus
`L4_1.P308_Provider out 1 MON_1_0_1` under **distinct** command ids
(0x05000004 add, 0x05000005 transfer — the first pin guessed they
matched). Hero money 64846 → 64847.0 through the viewer handler into
`state['hero_item_counts']`. The strict binding was not used because it
accepts only kind 0x19 / flags 0x28 / limit 1, while the placed corpus
moves money (kind 0x12), swords (kind 0x00) and quest items with flags
0x80000028. Suite 784 OK.
2. 1602 made the applied Hero effect visible in the inventory consumer:
`placed_effect_caption` renders the Hero move with the count the consumer
reports and names the paired other-owner move separately
(`MON_1_0_1 +1`, `now 64847`, `-1 to L4_1.P308_Provider`); the viewer
inventory caption renders it from `state['placed_applied_effect']`; empty
commands yield the empty string so no stale effect can show. Two
self-inflicted CRLF-matcher defects (a duplicated `def` header, a count
lookup that re-split the rendered text) were repaired in place and each
re-checked. Suite 785 OK.
3. 1603 closed the remaining two refusals and pinned the corpus-wide
application: grants of uncarried items start from zero only for the 1848
packaged technical names (invented names still refuse); zero-amount moves
(`l6_1_2` 15551, `l9_2_1` 8750) are no-ops that do not materialise a zero
key; corpus measurement is **6 applied / 4 changed / 0 refused**
(`l10_1` 7629 SWR_1_02_1 0→1, `l10_2` 7742 money 64846→64841, `l102`
5022 SWR_2_14_1 0→1, `l4_2` 5546 money 64846→64847). The first pin claimed
five changed; the test was corrected to the measured four with the two
no-ops named. Suite 786 OK.
4. Acceptance check. Item 1 NOT MET as written: the plan required the
effect applied through `apply_person_item_commands` into a Hero
`ScriptPersonOwnerBinding`/`CurrentInventory` and made visible through
the owner binding plus carried weight / name-count caption. What landed
is the counts-side consumer the native `RS_GetItemCountI` /
`RS_TestPersonHasItem` queries read (`hero_item_counts`), plus the
inventory-caption text. The record-side owner (`CurrentInventory` list),
`carried_weight`, and the strict binding still refuse exactly these
shapes: the strict path gates on kind 0x19 / flags 0x28 / limit 1, while
the corpus moves money (0x12), swords (0x00) and flags 0x80000028 —
verified read-only in `replay/inventory.py` lines 207–233, not rerun or
altered. The caption shows counts text, not owner records. The corpus
measurement and consumer coverage (6/4/0 with observing regressions) are
real progress on the same target, which is why this closes PARTIAL rather
than extending: the remaining gap is a distinct record-side design
decision, not a rewording of the joined counts rule. Item 2 MET: only the
bounded join moved with observing regressions; the C104–C138 joins are
not recertified here.

## Corrections and operational assessment

- One real root-shape correction, decided by measurement not force: the
strict record binding refuses the placed corpus shapes (kind/flags
gate), so the join went through the counts consumer the count queries
read, with the mismatch stated and pinned rather than hidden.
- Self-caught pin discipline held twice: distinct command ids in 1601,
4-not-5 changed in 1603 — each corrected to the measurement.
- No fragmentation: apply → caption → corpus pin is one dependent chain
on the same viewer path. The arithmetic/session/census/admission arms
and the Zemfira/Alfey routes did not drift.
- Control discipline held: bounded headless/function-level observation
with verified cleanup plus one bounded product correction; no game
launch, input injection, debugger, authoritative/legacy writes.
Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
counts-side join; the native `CurrentInventory` record list, carried
weight, trade window, tribe table, added time and non-hero inventories
stay unmodelled and the views say so.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice applies one recorded move to the record-side owner or states the
anchor-scoped reason it stays counts-only. Optional user actions cannot
block it.

## Why close partial rather than extend or revise

The planned target — one recorded placed effect applied to the Hero
inventory owner **through the record-side binding and visible in that
consumer** — is met only on the counts side, and the record side refuses
the corpus shapes by a measured kind/flags gate, not by an unattempted
step. Extending spends ceiling starts refining an already-joined
counts rule or rewording the same refusal. Revising keeps the same
outcome while trading a distinct record-side successor for rewording.
The residual needs its own design decision (bind one recorded move to a
real `CurrentInventory` record with the packaged weight participating in
`carried_weight`, or state the anchor-scoped reason it stays
counts-only). Decision: close PARTIAL at 3/10 with seven ceiling starts
intentionally unused, and reselect below.

## Next slice (RE-C140 r1)

RE-C140 r1/G3/N3, baseline 1603, review baseline 1603, interval 0/3,
next 1604, review by 1607 (then 3/10), hard ceiling 10. The counts
consumer now owns the effects; the `CurrentInventory` list and carried
weight still refuse the money and sword shapes. Next slice: make ONE
recorded placed move create a real current-owner record (with the
packaged weight participating in `carried_weight`) with an observing
regression — anchor to be measured in-cycle, evaluator splits and the
`--slice` (10082/[10086, 568]) intact — or the exact anchor-scoped
reason the record side stays refused (kind/flags gate, template gap,
owner ambiguity). Ordered alternative, not co-target: leave the
inventory family and take a G5 surface. Out of scope: a second effect
family in the same interval, party-path work (Kotar-only, zero in
placed), trade-panel rework beyond reuse, corpus recounts beyond the
split pins, all-Saves rescans, node-tag switch beyond the join,
operand/tag-21/6/8/13/14/15/16/17/18/id-0/party-name/parameter/clock
semantics beyond reuse, route-cause retries, panel position-mapping
retries, screen-join retries, save-menu hunt, whole VM, debugger
re-arm/single-step beyond a single observation, live patching, native
actor activation/AI/follow/combat, live pose/proximity, native
close/audio/world parity beyond the applied join, new slot/schema,
trade/door/equipment/travel, parked campaign or C100–C139 recertification
beyond reuse. Bounded headless/function-level observation with verified
cleanup plus one bounded product correction only; no
authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP. The C104–C139 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C139/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C139/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C139/closure.json`. Reporter inputs:
`reviews/archive/RE-C139/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C139-r1-to-RE-C140.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C139-r1-to-RE-C140.json`. ONE verified existing
@task C139 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1604. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1601–1603 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1603, then activates successor RE-C140 r1/G3/N3. New review baseline
1603, interval 0/3, next 1604, review by 1607. C138 CLOSED COMPLETED
finalr1 preserved; C137 CLOSED COMPLETED finalr1 preserved; C136 CLOSED
COMPLETED finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved;
C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1
preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL
finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED
COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127
CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved;
C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5
preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL
finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED
COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118
CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED
finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED
PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3;
C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED preserved. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C139
current_revision: 1
final_revision: 1
original_baseline: 1600
review_baseline: 1603
counted: 3/10
N: 3
interval: 3/3
next: 1604
review_by: 1607
hard_ceiling: 10
preserved_iterations: [1601, 1602, 1603]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C139-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C139/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C139/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C139/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C139-r1-to-RE-C140.pre-transition.json
receipt: reviews/transitions/RE-C139-r1-to-RE-C140.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C139
reporter: one_verified_existing_@task_C139_reporter_before_1604
next_cycle:
  cycle_id: RE-C140
  type: one recorded placed move as a real current-owner record with packaged weight in carried_weight
  global_milestone: G3
  N: 3
  revision: 1
  baseline_iteration: 1603
  review_baseline: 1603
  latest_review: reviews/review-RE-C139-r1.md
state_next: RE-C140 r1/G3/N3 at 0/10, review baseline 1603, interval 0/3, next 1604/by 1607
unresolved_blocker: CurrentInventory record list and carried_weight refuse the placed corpus money/sword shapes (strict kind 0x19/flags 0x28/limit 1 gate); trade window/tribe table/added time/non-hero inventories unmodelled; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
