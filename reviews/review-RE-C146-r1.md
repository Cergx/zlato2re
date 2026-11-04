# RE-C146 r1 review — re-entry carry lands, but the viewer views drop the field; revise

Decision: `revise_approach`; `cycle_id` `RE-C146`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All three
canonical starts/reports 1624–1626 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1623,
review baseline 1623, counted 3/10 (interval 3/3). Seven ceiling starts
remain. No close.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1624 `024005de...` start
`2026-11-04T02:01:11.398797+00:00` COMPLETED; 1625 `1215a4fc...` start
`2026-11-04T04:32:37.798591+00:00` COMPLETED; 1626 `47fd9692...` start
`2026-11-04T05:06:28.863462+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C146; no other pending
gates. Evidence `evidence/product-iteration-1624/1625/1626.json` exist.
Selectively verified in code (read-only): `view_effects` publishes
`state_writes` (`replay/placed_dialogue.py` lines 114–116);
`choose_placed_reply` setdefault-merges them into the re-entry (lines
273–286); the reply handler calls `choose_placed_reply(view, selected)`
with the STORED view (lines 4483–4488) and names `next_view` writes
(lines 4562–4567) behind an outer condition that excludes them (lines
4510–4512); NEITHER viewer view carries the field — `placed_dialogue_view`
(lines 137–155) and the reply-close `placed_close` view (lines 226–243)
expose trade/item/party/audio/deferred only. Suites `792 -> 793 -> 794
-> 795` and floor `24 -> 27` are reported, not rerun here; `--slice`
unchanged, entry half unchanged at 352 pages / 857 zero refusals, reply
half 269/338/0/0 per all three REPORTS bodies. Cycle file touches are
port + tests + evidence + REPORTS per REPORTS bodies. Working-tree
modifications outside this cycle preserved untouched. Reviewer writes
only this review, the archive copies, the revision closure/receipts, the
successor r2 plan plus REPORTS metadata, and the prepend-only
GLOBAL/USER entries below.

## What the r1 interval actually did (versus the r1 plan)

1. 1624 fixed a real defect at the evaluator level: the evaluator applied
writes to its own state while producing the page, but
`choose_placed_reply` carried only `LastPhrase`/`LastAnswer`, so the
reply's evaluation saw pre-write values while the native variable
manager persists them. `view_effects` now publishes `state_writes` and
`choose_placed_reply` merges them into the re-entry. Anchor: `l1_3`
(276,114) `l1.p618_svet_1zav` page 2061 reply 2063 carries
`{'intel': 9.0, 'item': 0.0}`. Measured consequences, all pins updated
with the reason: item split 4 → **6** changing replies (`l6_1_2` 15551
`QST_1_0_131` 1→0, `l9_2_1` 8750 money 64846→64845 — amounts computed
from the written variables); reply split 268/338/0/1 → **269/338/0/0**;
state writes **464** (95 pages / 310 replies). Suite 793 OK.
2. 1625 measured the impact honestly: **205** of 607 re-entries carry a
written variable; **16** change the next page on both sides (pinned
example `l11_2` reply 10058: `(10060, 10061)` → `(10060,)`); a 17th
(`l5_1` reply 2672) turns a `NoDialoguePage` into page 2673 and is
recorded separately from the both-sides count. The first count said 17;
the test measured 16 both-sides plus the error case and the pin records
the honest split. Suite 794 OK.
3. 1626 pinned the case through the reply-handler call shape: `l5_1`
(206,149) page 2671 replies (2672, 1506) — plain re-entry raises
`NoDialoguePage`, `choose_placed_reply(first, 2672)` yields page 2673.
Suite 795 OK.
4. Acceptance check. Item 1 NOT MET as written, on three precise
sub-gaps: (a) the VIEW half is missing — both viewer views drop
`state_writes` (`placed_dialogue_view` and the reply-close
`placed_close`), so no placed view carries the recording run; (b) the
status naming is dead code on real views — the naming branch reads
`next_view.get('state_writes')`, which is `None` on every view the
opener returns, and the outer condition (trade/item/party only) would
not route a writes-only page there anyway; (c) the consumer-path pin
used the RAW evaluator page, not the stored viewer view — the live
handler passes `state['placed_view']` (a field-less view), for which
`choose_placed_reply` degrades to the plain re-entry. Item 2 MET: only
the bounded join moved with observing regressions; the C104–C145 joins
are not recertified here.

## Corrections and operational assessment

- Real defect fixed at the wrong layer boundary: the 1624 merge is
correct and its corpus consequences are measured (205 carried, 16+1
changed, item split 4→6, no-page eliminated), but it is verified only
against raw pages. The field never reaches the surface the acceptance
names — the exact structural shape of the C141 r1 view-drop (consumer
proven, view missing), corrected the same way.
- Self-caught pin discipline held: the 17-vs-16 count was corrected to
the honest split in-cycle rather than repinned.
- No fragmentation: defect fix (1624) → impact census (1625) →
consumer-path pin (1626) is one dependent chain on the same
write-persistence path. Arithmetic/session/census/admission arms and
the Zemfira/Alfey routes did not drift.
- Control/boundary discipline held: bounded headless/function-level
observation with verified cleanup plus bounded product corrections
only; no game launch, input injection, debugger,
authoritative/legacy writes. Calculated PORT_ONLY only; the native
variable-manager persistence is modelled, not observed — stated, not
claimed. Reply/dismiss Tk steps stay function-level only; native
session/save/world parity stays open.
- Pin discipline held: entry 352/857 zero refusals and `--slice`
intact throughout; reply half improved to 269/338/0/0 for the stated
measured reason.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice carries the already-merged field through the two views and
re-proves the join against the stored view. Optional user actions
cannot block it.

## Why revise rather than close or extend

The planned target — one recorded state write named at the evaluator
level and visible in the placed consumer — is two-thirds met on a
different surface: the recording run is named, the re-entry merge
exists with measured corpus consequences, and a status-naming branch
exists. What is missing is the view half the acceptance explicitly
requires (both views drop the field, so the naming branch never fires
and the live handler's stored view degrades to plain re-entry), plus a
stored-view verification. Closing PARTIAL now would pay the full close
overhead (archives/transition/reporter) while the same outcome's view
half is still open and in-plan; the three starts are one dependent
chain, not three spent directions. Extending the budget without
changing the target would re-aim at the same already-merged surface
without naming the view gap the interval itself exposed. The residual
needs the same outcome with a corrected approach: carry
`state_writes` through `view_effects` into both viewer views (initial
page and reply-close, including the close gate), route the status
naming so it fires on writes-carrying views, and verify against the
ACTUAL stored viewer view — not the raw page. Decision: revise
in-cycle at 3/10 with seven ceiling starts remaining, and reselect
below.

## Next slice (RE-C146 r2)

RE-C146 r2/G2/N2, original baseline 1623, review baseline 1626, counted
3/10, new interval 0/2, next 1627, review by 1629 (then 5/10), hard
ceiling 10. The r1 chain stands — do not re-derive here: 1624 merged
the writes into the re-entry with measured corpus consequences (item
split 4→6, reply 269/338/0/0, 464 runs; suite 793 OK); 1625 pinned the
honest 205-carried / 16-both-sides + 1-error-case split (suite 794 OK);
1626 pinned the handler call shape on the raw page (suite 795 OK, floor
27). Next slice: carry `state_writes` through `view_effects` so BOTH
viewer views expose the recorded writes — `placed_dialogue_view` on the
initial page and the reply-close `placed_close` view (including the
close gate, so a writes-only close becomes a view instead of `None`) —
name the carried writes in the reply-handler status whenever the next
view carries them (fail-closed, no save mutation), and verify against
the ACTUAL stored viewer view: open via the viewer path, reply through
`choose_placed_reply(stored_view, ...)` (the exact handler call shape),
asserting the `l5_1` 2672→2673 join and the status naming; evaluator
splits (entry 352/857 zero refusals; reply 269/338/0/0) and the
`--slice` (10082/[10086, 568]) intact. Ordered alternative, not a
co-target: the `set-tribes-relation` policy family (27 effects, needs
relation-surface semantics). Out of scope: raw-page-only verification,
a second effect family in the same interval, party-path work
(Kotar-only, zero in placed), trade-panel rework beyond reuse, corpus
recounts beyond the split pins, all-Saves rescans, node-tag switch
beyond the join, operand/tag semantics beyond reuse, route-cause
retries, panel position-mapping retries, screen-join retries, save-menu
hunt, whole VM, debugger re-arm/single-step beyond a single
observation, live patching, native actor activation/AI/follow/combat,
live pose/proximity, native close/audio/world parity beyond the applied
join, new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C145 recertification beyond reuse. Bounded headless/function-level
observation with verified cleanup plus bounded product corrections
only; runtime copies only under `runtime/disposable/work`, never
`base`; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C145 joins
are not recertified here.

## Handoff

Superseded r1 plan BEFORE this revision:
`reviews/archive/RE-C146/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C146/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C146/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C146-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C146-r1-to-r2.json`. No reporter for
this in-cycle revision. Default verifies authentic completed bridge/actual
agent_id and verify-revision; preserves 1624–1626 canonical bodies
(COMPLETED x3), Iteration1411/history/lessons and all accounting; aligns
sole STATE/NEXT at 1626 (RE-C146 r2/G2/N2 at 3/10: r1 re-entry/status/
corpus joins preserved, suite 795 OK, floor 27; view-carry through both
views plus stored-view verification open; successor r2/G2/N2
view-carry plus stored-view proof, review baseline 1626, interval 0/2,
next 1627/by 1629); then revises to r2. No REPORTS reset, no cycle
activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: revise_approach
cycle_id: RE-C146
current_revision: 1
next_revision: 2
original_baseline: 1623
review_baseline: 1623
counted: 3/10
review_budget_N: 2
interval: 0/2
next: 1627
review_by: 1629
hard_ceiling: 10
preserved_iterations: [1624, 1625, 1626]
acceptance_met: false
cycle_closed: false
cycle_remains_open: true
project_complete: false
review_path: reviews/review-RE-C146-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C146/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C146/iteration-reports-before-r2.md}
  - {kind: closure, path: reviews/archive/RE-C146/revision1-closure.json, cycle_closed: false}
recovery: reviews/transitions/RE-C146-r1-to-r2.pre-revision.json
receipt: reviews/transitions/RE-C146-r1-to-r2.json
receipt_kind: in_cycle_plan_revision
closed_cycle: null
reporter: none
state_next: RE-C146 r2/G2/N2 at 3/10, review baseline 1626, interval 0/2, next 1627/by 1629
unresolved_blocker: re-entry merge lands with measured corpus consequences but both viewer views drop state_writes, so the status-naming branch never fires on real views and the live handler's stored view degrades to plain re-entry; consumer-path pin used the raw page, not the stored view
user_only_blocker: null
```
