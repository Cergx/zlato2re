# RE-C145 r1 review — deferred quest request reaches both views and the real-surface refusal; live consumer routing stays open; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C145`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1621–1623 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1620,
final review baseline 1623, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256 values from the active file (1621 `723ca933...`, 1622
`2af5243f...`, 1623 `12729be3...`); bodies match the run reports and the
evidence JSONs `evidence/product-iteration-1621/1622/1623.json`.
Selectively verified in code (read-only): `view_effects` publishes
`deferred_commands` dicts-only (`replay/placed_dialogue.py` lines 87–114);
`placed_dialogue_view` carries it (lines 134–142); the reply-close builder
treats deferred as an effect that defeats the `None` close (lines 214–222)
and carries it (lines 233–237); `apply_deferred_requests` enqueues through
`QuestRegistrations.enqueue` with stated queued/refused/no-surface outcomes
(`replay/input_play.py` lines 6068–6091) and the reply handler calls it
inside the trade/item/party branch (lines 4562–4570); the placed viewer
builds the real packaged surface at startup with `quest_surface_error`
fail-closed (`replay/input_play.py` lines 802–816). Tests pin the anchor
and the four outcomes (`tests/test_placed_dialogue.py` lines 871–954).
Suite 790 → 791 → 792 and floor 22 → 24 are reported, not rerun here;
`--slice` unchanged and evaluator splits unchanged per all three REPORTS
bodies (entry 352 pages zero refusals; reply 268/338/0/1). Cycle file
touches are port + tests + evidence + REPORTS per REPORTS bodies.
Working-tree modifications outside this cycle preserved untouched. Reviewer
writes only this review, the archive copies, closure/reporter-inputs, the
transition receipts, the successor plan plus fresh REPORTS header, and the
prepend-only GLOBAL/USER entries below.

## What the r1 interval actually did (versus the r1 plan)

1. 1621 carried the corpus's single deferred request into BOTH views at
the dict level and verified against the ACTUAL VIEW:
`open_placed_dialogue('l91', (52,31),
state_overrides=choose_placed_reply(first, 15869))` returns
`kind='placed_dialogue'`, page 6626, with exactly
`{'command_id': 0x07000001, 'reference': 'amulet',
'stage_reference': 'amulet_3'}`; the initial page 15868 carries an empty
tuple, so the field is present rather than missing. `view_effects`
publishes `deferred_commands` (dicts only); both builders carry it; a
close whose only recorded effect is a deferred request now yields a
`placed_close` instead of `None`; the viewer status code names the
requested stage. The corpus has exactly one such command, so this anchor
is the whole family — no sampling claim. Suite 791 OK, floor 22 → 23,
`--slice` unchanged, evaluator splits unchanged.
2. 1622 made the request CONSUMABLE through the existing native-shape
rule. The record is exactly `STAGE_ENABLE = 0x07000001` with a root
`reference` and a `stage_reference` child — the shape
`QuestRegistrations.enqueue` already models. `apply_deferred_requests`
enqueues it and the reply handler calls it after naming the stages. Three
outcomes pinned by test: queued (registrations replaced with the enqueued
result), refused with the registrations' own reason
(`stage requires an admitted or queued root`, which is what the amulet
root hits in a fresh session), and no surface (placed viewer is PORT_ONLY
and held no registrations — the reason 1623 removes). Suite 792 OK,
floor 23 → 24.
3. 1623 replaced the hiding `no surface` answer with the rule's own
answer. The placed viewer now builds the REAL packaged surface at
startup: `QuestCatalog.from_pak(sdb.pak)`, a fresh `GameClock`, and empty
`QuestRegistrations`, stored as `state['quest_catalog']`,
`state['quests']`, `state['clock']`; a construction failure lands in
`state['quest_surface_error']` instead of crashing the viewer. With that
surface the record is answered `refused: stage requires an admitted or
queued root` — the honest answer, since a fresh session has not admitted
the `amulet` root. The test now pins all four outcomes (queued, refused
by stub reason, no surface, real packaged surface refusal). Suite 792
OK, `--slice`/splits unchanged.
4. Acceptance check. Item 1 NOT MET as written: the recording run is
named, the `placed_close` builder carries the field, the enqueue function
plus the real-surface refusal exist, splits/slice are intact and nothing
is fabricated — but the LIVE placed-session consumer is not joined. The
anchor 6626 is a MIDDLE page (`kind='placed_dialogue'`, not a close), so
the interactive reply path (`choose_placed_reply_by_number`) takes the
`else` branch, which neither names the stages nor calls
`apply_deferred_requests` (that call lives only inside the
trade/item/party `elif`, whose outer condition does not include
`deferred_commands` or `audio_commands`). A deferred-only `placed_close`
would fall the same way. No test drives the interactive reply path with
the real surface; the applied path is exercised by unit tests (stub +
real-surface refusal), not by a real placed session; the quest surface's
DISPLAY (diary/quest panel) is not built; the native registration buffer
drain is not observed here. Item 2 MET: only the bounded join moved with
observing regressions; the C104–C144 joins are not recertified here.

## Corrections and operational assessment

- Real single-anchor join, decided by measurement not force: the one
corpus deferred (l91 hermit 15869 → 6626, `amulet`/`amulet_3`,
`STAGE_ENABLE`) is named at the evaluator level, carried through the
single `view_effects` source to both builders, and answered by the
registrations' own rule on the real packaged catalog — refused by NAME,
not hidden behind a missing surface.
- Self-caught scope discipline held: no invented quest effects, no save
mutation, no diary/panel claim, no native drain claim; the fail-closed
`native quest effect is unresolved; no quest state was changed` contract
stands; the fresh-session refusal is the registrations' reason, not a
port paraphrase.
- Routing gap is real and stays open (recorded, not fixed here): middle
pages and deferred-only closes do not reach the naming/apply code in the
live reply path. Fixing it now would require choosing apply-on-display
versus apply-on-close timing for a middle-page request with no observed
native drain — that choice would invent semantics, which the plan
forbids. It needs its own anchor/contract, not a one-line outer-condition
widening in this interval.
- No fragmentation: view-carry (1621) → consume (1622) → real surface
(1623) is one dependent chain on the same quest path. Arithmetic/session/
census/admission arms and Zemfira/Alfey routes did not drift.
- Control/boundary discipline held: bounded headless/function-level
observation per bodies; runtime copies only under `work`, never `base`;
no game launch, input injection, debugger, authoritative/legacy writes.
Calculated PORT_ONLY only; native actor/session/save/world parity stays
open.
- Pin discipline held: entry 352 / reply 268/338/0/1 and `--slice`
intact throughout; placed-deferred tests assert the new wording and the
four outcomes (floor 24).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual that matters is a narrow consumer-timing question plus the next
recorded-but-unmodelled families with visible consumers waiting.

## Why close partial rather than extend or revise

The r1 target named the single deferred request at the evaluator level
and visible in the placed-close consumer with the fail-closed contract.
Half arrived durably: the anchor is named, both view dicts carry it, the
enqueue function exists with three (now four) pinned outcomes, and the
viewer holds the real packaged surface that answers by rule. What did not
arrive is the live consumer join — interactive naming/apply for the
middle-page anchor and deferred-only closes, a real placed session
traversal, a quest display, and the native drain. Extending spends ceiling
starts re-averaging the same one-row anchor or widening the outer
condition without the missing timing contract, risking invented quest
semantics. Revising keeps the same outcome while trading the successor
choice for more words. The interval spent its N=3 budget honestly at 3/10
with deliverables worth keeping (named anchor + view carry + enqueue
rule + real-surface refusal + fail-closed status code), so: close PARTIAL
at 3/10 with seven ceiling starts intentionally unused, stop the quest
line here, and carry the visible-surface work as the narrow successor
below.

## Next slice (RE-C146 r1)

RE-C146 r1/G2/N3, baseline 1623, review baseline 1623, interval 0/3,
next 1624, review by 1627 (then 3/10), hard ceiling 10. Make ONE
recorded-but-unmodelled placed effect visible instead of re-driving the
single quest row: carry ONE placed `state_writes` anchor (463 runs:
95 pages / 309 replies — change no visible surface today) to a visible
consumer — name the recording run at the evaluator level, carry it to the
placed view, and name it in the viewer status/caption with a fail-closed
contract and no save mutation — with the unchanged evaluator splits and
slice regression. The Kotar/quest pipelines (930–928, C145) stand as reuse
reference; no quest state is mutated. Ordered alternative, not a
co-target in the same interval: the `set-tribes-relation` policy family
(27 effects, needs relation-surface semantics). Out of scope: a second
effect family in the same interval (alternatives are ordered, not
co-targets), party-path work (Kotar-only, zero in placed), trade-panel
rework beyond reuse, corpus recounts beyond the single anchor, all-Saves
rescars, node-tag switch beyond the join, operand/tag semantics beyond
reuse, route-cause retries, panel position-mapping retries, screen-join
retries, save-menu hunt, whole VM, debugger re-arm/single-step beyond a
single observation, live patching, native actor activation/AI/follow/
combat, live pose/proximity, native close/audio/world parity beyond the
applied join, new slot/schema, trade/door/equipment/travel, parked
campaign or C100–C145 recertification beyond reuse. Bounded static RE plus
bounded headless/function-level observation with verified cleanup plus
one bounded product correction only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C145 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C145/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C145/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C145/closure.json`. Reporter inputs:
`reviews/archive/RE-C145/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C145-r1-to-RE-C146.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C145-r1-to-RE-C146.json`. ONE verified existing
@task C145 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1624. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1621–1623 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1623, then activates successor RE-C146 r1/G2/N3. New
review baseline 1623, interval 0/3, next 1624, review by 1627. C144
CLOSED PARTIAL finalr1 preserved; C143–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C145
current_revision: 1
final_revision: 1
original_baseline: 1620
review_baseline: 1623
counted: 3/10
N: 3
interval: 3/3
next: 1624
review_by: 1627
hard_ceiling: 10
preserved_iterations: [1621, 1622, 1623]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C145-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C145/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C145/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C145/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C145-r1-to-RE-C146.pre-transition.json
receipt: reviews/transitions/RE-C145-r1-to-RE-C146.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C145
reporter: one_verified_existing_@task_C145_reporter_before_1624
next_cycle:
  cycle_id: RE-C146
  type: placed state-write visibility — carry one recorded state write to a visible consumer
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1623
  review_baseline: 1623
  latest_review: reviews/review-RE-C145-r1.md
state_next: RE-C146 r1/G2/N3 at 0/10, review baseline 1623, interval 0/3, next 1624/by 1627
unresolved_blocker: single deferred amulet/amulet_3 STAGE_ENABLE named at evaluator and carried in both view dicts with real-surface refused-by-rule, but live placed-session routing stays open (middle-page 6626 and deferred-only closes bypass naming/apply in the interactive reply path; no real placed traversal, quest display, or native drain observed); state_writes/tribe-relation families recorded with no visible surface; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
