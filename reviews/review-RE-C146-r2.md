# RE-C146 r2 review — views carry the writes with stored-view proof; writes-only status routing stays open; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C146`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All five canonical
starts/reports 1624–1628 preserved verbatim (COMPLETED x5). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1623,
final review baseline 1628, counted 5/10 (r1 1624–1626 + r2 1627–1628).
Five ceiling starts intentionally unused. No r3.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r2 plan/REPORTS/status, assignment and all five
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the five
body_sha256/started_utc values: 1624 `024005de...` start
`2026-11-04T02:01:11.398797+00:00` COMPLETED; 1625 `1215a4fc...` start
`2026-11-04T04:32:37.798591+00:00` COMPLETED; 1626 `47fd9692...` start
`2026-11-04T05:06:28.883462+00:00` COMPLETED; 1627 `274fa95f...` start
`2026-11-04T06:02:17.095139+00:00` COMPLETED; 1628 `90d9a36c...` start
`2026-11-04T06:50:41.446723+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C146; no other pending
gates. Evidence `evidence/product-iteration-1624/1625/1626/1627/1628.json`
all present; `runs/iteration1627-c146/` and `runs/iteration1628-c146/`
each hold an iteration report, and 1628 additionally holds the standalone
`measure_view_path.py` plus its JSON note. Selectively verified in code
(read-only): `view_effects` publishes `state_writes`
(`replay/placed_dialogue.py` lines 114–116); `placed_dialogue_view`
carries it (line 145); the close gate keeps writes-only closes
(line 225) and the reply-close `placed_close` carries it (line 242);
`choose_placed_reply` merges the view's writes into the re-entry (lines
284–288); the reply handler calls `choose_placed_reply(view, selected)`
with the STORED view (input_play lines 4487–4488) and names
`next_view` writes (lines 4562–4567) INSIDE the outer
trade/item/party condition (lines 4510–4512). Diff 1624–1628 confirms the
product movement is exactly the view-carry (+3/−1 in placed_dialogue),
the 1625 naming lines, and the tests. Suites `793 -> 794 -> 795 -> 796
-> 797` and floor `27 -> 29` are reported, not rerun here; `--slice`
unchanged and evaluator splits unchanged per all five REPORTS bodies
(entry 352/857 zero refusals; reply 269/338/0/0). Cycle file touches are
port + tests + evidence + REPORTS per REPORTS bodies. Working-tree
modifications outside this cycle preserved untouched. Reviewer writes
only this review, the archive copies, the closure/reporter-inputs, the
transition receipts, the successor plan plus fresh REPORTS header, and
the prepend-only GLOBAL/USER entries below.

## What the r2 interval actually did (versus the r2 plan)

1. 1627 fixed the real defect the r2 plan asked for: the VIEW did not
carry `state_writes`, so the viewer's own reply path carried nothing —
1624's tests passed only because they called `choose_placed_reply` on
the PAGE. Both view builders now carry the field, and the close gate
includes it, so a close whose only effect is a write stays a
`placed_close`: `l2_2` `P72_Alfey` reply 13764 records
`L23_alfey_povtor = 3.0` and now returns a close view instead of
`None`. After: view `(('item', 0.0), ('intel', 9.0))`, re-entry
`{'LastPhrase': 2061.0, 'LastAnswer': 2063.0, 'item': 0.0, 'intel':
9.0}`. Suite 796 OK.
2. 1628 measured on the VIEW path with the same fixed session parameters
as the suite: 352 views open, 205 replies carry a write, 17 produce a
different view. The standalone script measured 348/197/13 because it ran
WITHOUT those parameters (`dialog_enabled`, `random_seed`,
`days_from_beginning`); its JSON records that note and the test is the
durable pin. The carried total (205) now agrees between the page path
(1625) and the view path, and the view path is the one the viewer
takes. Suite 797 OK.
3. Acceptance check. Item 1 NOT MET as written, on one precise residual:
the naming half is routed, not joined. The `state_writes` naming lines
sit inside the outer `trade_panel_requested/item/party` condition, so a
writes-only next view — exactly the Alfey 13764 `placed_close` this
cycle pins — falls to the generic `else` and is never named; and no
test pins a status string, so the naming has no observing regression.
The 1627 close-test comment ("which is what the reply handler's status
names") overstates this: the write travels in the view, but the live
handler does not name it on that path. Item 2 MET: only the bounded
join moved with observing regressions; the C104–C145 joins are not
recertified here.

## Corrections and operational assessment

- Real view-layer defect fixed, not re-derived: 1627's stored-view probe
exposed that 1624's shipped write-carrying was inert on the real path;
the fix is three lines (two builders + close gate) with the close-case
pin updated to the measured `placed_close` for the stated reason.
- Self-caught parameter discipline held: the 348/197/13 standalone
divergence was traced to missing session parameters and recorded in its
own JSON instead of being explained away; the suite-parameterised test
is the pin.
- No fragmentation: evaluator merge (1624) → impact census (1625) →
handler-call pin (1626) → view-carry fix (1627) → view-path measure
(1628) is one dependent chain on the same write-persistence path.
Arithmetic/session/census/admission arms and the Zemfira/Alfey routes
did not drift.
- Control/boundary discipline held: bounded headless/function-level
observation with verified cleanup plus bounded product corrections
only; no game launch, input injection, debugger,
authoritative/legacy writes. Calculated PORT_ONLY only; the native
variable-manager persistence is modelled, not observed — stated, not
claimed. Reply/dismiss Tk steps stay function-level only; native
session/save/world parity stays open.
- Pin discipline held: entry 352/857 zero refusals, reply 269/338/0/0
and `--slice` (10082/[10086, 568]) intact throughout; floors 27 → 29
track the new view-carry tests.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual is a narrow status-routing nicety plus the last recorded
family without a surface, both with stated contracts below.

## Why close partial rather than extend or revise

The r2 target's substance is durably delivered: both viewer views carry
the writes, the close gate keeps writes-only closes, and the view path
is measured against the stored view with two purpose-built regressions
plus the corpus pin. What stays open is narrow: naming writes-only
next views in the live status needs its own small branch (the elif's
"reply closed the conversation" wording assumes close/trade semantics,
so widening the condition would mislabel ordinary pages), and the
`set-tribes-relation` family (27 replies) is the last recorded effect
without a surface. Extending spends ceiling starts on status wording
while the tribes family waits as a clean distinct outcome; revising
keeps the same outcome for more words. The interval spent its N=2
budget honestly at 5/10 with the view-carry worth keeping, so: close
PARTIAL at 5/10 with five ceiling starts intentionally unused, stop the
state-write line here, and carry the remaining surface work as the
narrow successor below.

## Next slice (RE-C147 r1)

RE-C147 r1/G2/N3, baseline 1628, review baseline 1628, interval 0/3,
next 1629, review by 1632 (then 3/10), hard ceiling 10. Surface the last
recorded placed effect family without one: the `set-tribes-relation`
policy record (27 replies; handler 0x14040078 works on three GLOBALS and
returns the 0.0 constant — recorded, not modelled). Name the recording
run at the evaluator level, carry it through `view_effects` to BOTH
builders with the close gate (a policy-only close becomes a view, like
item/deferred/writes), name it in the reply-handler status with a
fail-closed contract and no save mutation, and verify against the ACTUAL
stored viewer view through the exact handler call shape — with the
unchanged evaluator splits (entry 352/857 zero refusals; reply
269/338/0/0) and the `--slice` regression. Do NOT invent tribe-relation
table semantics or native drain timing; an unjoinable consumer closes
partial with the explicit reason. Ordered alternative, not a co-target:
the writes-only status-naming branch left open here. Out of scope: a
second family in the same interval, party-path work (Kotar-only, zero in
placed), trade-panel rework beyond reuse, corpus recounts beyond the
split pins, all-Saves rescans, node-tag switch beyond the join,
operand/tag semantics beyond reuse, route-cause retries, panel
position-mapping retries, screen-join retries, save-menu hunt, whole
VM, debugger re-arm/single-step beyond a single observation, live
patching, native actor activation/AI/follow/combat, live
pose/proximity, native close/audio/world parity beyond the applied
join, new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C146 recertification beyond reuse. Bounded static RE plus bounded
headless/function-level observation with verified cleanup plus one
bounded product correction only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy
writes; run outputs under `project_root/runs/`. Only operator clears
STOP. The C104–C146 joins are not recertified here.

## Handoff

Final r2 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C146/task-plan-r2.md`. ALL FIVE reports BEFORE
reset: `reviews/archive/RE-C146/iteration-reports-before-close-r2.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C146/closure-r2.json`. Reporter inputs:
`reviews/archive/RE-C146/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C146-r2-to-RE-C147.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C146-r2-to-RE-C147.json`. ONE verified existing
@task C146 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1629. No reporter for a superseded revision (r1 revision
closure stays historical). Default verifies authentic completed
bridge/actual agent_id and verify-transition, preserves 1624–1628
canonical COMPLETED bodies, Iteration1411/history/lessons and all
accounting, aligns sole STATE/NEXT at 1628, then activates successor
RE-C147 r1/G2/N3. New review baseline 1628, interval 0/3, next
1629, review by 1632. C145 CLOSED PARTIAL finalr1 preserved; C144–C102
verdicts unchanged (see entries below). Reviewer does not edit
STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage or
commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C146
current_revision: 2
final_revision: 2
original_baseline: 1623
review_baseline: 1628
counted: 5/10
N: 2
interval: 2/2
next: 1629
review_by: 1632
hard_ceiling: 10
preserved_iterations: [1624, 1625, 1626, 1627, 1628]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C146-r2.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C146/task-plan-r2.md}
  - {kind: reports, path: reviews/archive/RE-C146/iteration-reports-before-close-r2.md}
  - {kind: closure, path: reviews/archive/RE-C146/closure-r2.json, cycle_closed: true}
recovery: reviews/transitions/RE-C146-r2-to-RE-C147.pre-transition.json
receipt: reviews/transitions/RE-C146-r2-to-RE-C147.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C146
reporter: one_verified_existing_@task_C146_reporter_before_1629
next_cycle:
  cycle_id: RE-C147
  type: set-tribes-relation surface — carry one recorded tribe-relation effect through both viewer views and name it in the reply-handler status, verified against the stored viewer view
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1628
  review_baseline: 1628
  latest_review: reviews/review-RE-C146-r2.md
state_next: RE-C147 r1/G2/N3 at 0/10, review baseline 1628, interval 0/3, next 1629/by 1632
unresolved_blocker: both viewer views carry state_writes with stored-view proof and the close gate keeps writes-only closes, but writes-only next views bypass the status-naming branch (outer trade/item/party condition) with no status-string regression, and the 1627 close-test comment overstates the naming; set-tribes-relation (27 replies) is the last recorded placed family without a surface; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
