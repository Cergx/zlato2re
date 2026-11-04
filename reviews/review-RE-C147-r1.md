# RE-C147 r1 review — every recorded placed family reaches a consumer; live status routing stays open; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C147`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1629–1631 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1628,
final review baseline 1631, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1629 `5bbea39e...` start
`2026-11-04T07:56:34.901643+00:00` COMPLETED; 1630 `41cb8f69...` start
`2026-11-04T08:24:16.564807+00:00` COMPLETED; 1631 `c0307522...` start
`2026-11-04T08:52:18.982603+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C147; no other pending
gates. Evidence `evidence/product-iteration-1629/1630/1631.json` and
`runs/iteration1629/1630/1631-c147/` iteration reports are present;
contents below are taken from the canonical REPORTS bodies, not rerun
here. Selectively verified in code (read-only): `view_effects`
publishes `tribe_relations` and `person_parameters_set`
(`replay/placed_dialogue.py`, policy filters); both view builders carry
them (`placed_dialogue_view` and the reply-close `placed_close`); the
close gate includes them, so a policy-only close stays a view; the
reply-handler naming lines for both families exist inside the outer
trade/item/party condition (`replay/input_play.py` elif) with a generic
`%d`-on-`phrase_key` else fallback; the stored-view tests pin the three
tribe closes plus the param page. Suites `798 -> 799 -> 800` and floor
`30 -> 31 -> 32` are reported, not rerun here; `--slice` unchanged and
evaluator splits unchanged per all three REPORTS bodies (entry 352/857
zero refusals, reply 269/338/0/0). Cycle file touches are port + tests +
evidence + REPORTS per REPORTS bodies. Working-tree modifications
outside this cycle preserved untouched. Reviewer writes only this
review, the archive copies, the closure/reporter-inputs, the transition
receipts, the successor plan plus fresh REPORTS header, and the
prepend-only GLOBAL/USER entries below.

## What the r1 interval actually did (versus the r1 plan)

1. 1629 surfaced the last recorded effect family without a consumer:
`view_effects` publishes `tribe_relations`, both builders carry it, the
close gate includes it — `l10_1_3` (45,37) reply 4456 closes into a
`placed_close` carrying exactly one `{'command_id': 50331650, 'effect':
'set-tribes-relation'}` record instead of `None`, verified through the
STORED view via `choose_placed_reply(first, 4456)`. Suite 798 OK.
2. 1630 corrected the plan's number by measurement — the quoted "27
replies" for `set-tribes-relation` is the POLICY total (trade-panel 21 +
tribe 3 + param 3), not the tribe subset — and carried the genuinely
uncovered third family the same way: `person_parameters_set` through
both builders plus close gate, anchor `l1_1` (173,189) reply 5190
recording `{'command_id': 0x04000001, 'effect': 'set-person-parameter',
'person': 'Hero', 'parameter': 'REPUTATION', 'value': 46.0}`. The
stored view carries it; the initial page carries an empty tuple. Suite
799 OK. With this, every recorded placed effect family reaches a
consumer (items, party, trade flag, audio references, deferred quests,
state writes, tribe relations, person parameters).
3. 1631 pinned all four anchors through the stored view in one
regression: each tribe reply closes with exactly one relation record
and an empty param set; the param reply keeps a `placed_dialogue` page
with one parameter set and no relations — so both the close gate and
the page path are covered. Suite 800 OK.
4. Acceptance check. Item 2 MET: only the bounded join moved with
observing regressions; the C104–C146 joins are not recertified here.
Item 1 NOT MET as written, on a precise residual shared with C146:
the carrying half is joined, the naming half is routed — the
tribe/param naming lines sit inside the outer
trade/item/party condition, so a family-only next view falls to the
generic else and is never named, and no test pins a status string. Worse
than C146 in one code-read respect: the else fallback formats
`phrase_key` with `%d`, and a policy-only `placed_close` carries
`phrase_key=None` — so the live digit-reply path would raise TypeError
instead of naming (view swapped, `refresh()` skipped). Code-read only;
the live Tk press is untested by boundary design and the stored-view
tests do not touch the Tk handler.

## Corrections and operational assessment

- Real coverage, not re-derivation: tribe carry (1629) → census
correction plus third-family carry (1630) → all-anchor stored-view pins
(1631) is one dependent chain on the same policy-surface path.
- Self-correcting census discipline held: the plan's "27 replies"
wording was falsified by count and repaired in-interval with the reason
recorded, instead of carrying a wrong number forward.
- Pin discipline held: entry 352/857 zero refusals, reply 269/338/0/0
and `--slice` (10082/[10086, 568]) intact throughout; floors 30/31/32
track the new view-carry tests.
- Control/boundary discipline held: bounded headless/function-level
observation with verified cleanup plus bounded product corrections
only; no game launch, input injection, debugger, authoritative/legacy
writes. Calculated PORT_ONLY only; the native tribe-relation table is
unmodelled — stated, not claimed. Reply/dismiss Tk steps stay
function-level only; native session/save/world parity stays open.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual is a narrow live-routing branch plus the unmodelled native
table, both with stated contracts below.

## Why close partial rather than extend or revise

The r1 target's substance is durably delivered: both viewer views carry
both policy records, the close gate keeps policy-only closes as views,
and all four anchors are pinned through the stored view with
purpose-built regressions plus the corpus pins — with this, no recorded
placed effect family lacks a consumer. What stays open is the LIVE
reply-path half: family-only (and writes-only, deferred-only) next
views bypass the status-naming branch, the close fallback would raise
on `None`, and the tribe effect is recorded, not modelled (handler
`0x14040078` on three GLOBALS returning the 0.0 constant per the plan;
no relation value is computed). Extending spends ceiling starts on
status wording while the routing fix is a clean distinct outcome;
revising keeps the same outcome for more words. The interval spent its
N=3 budget honestly at 3/10 with the policy surface worth keeping, so:
close PARTIAL at 3/10 with seven ceiling starts intentionally unused,
stop the policy-surface line here, and carry the live-routing repair as
the narrow successor below.

## Next slice (RE-C148 r1)

RE-C148 r1/G2/N3, baseline 1631, review baseline 1631, interval 0/3,
next 1632, review by 1635 (then 3/10), hard ceiling 10. Route EVERY
carried effect family on the live digit-reply path: widen the
reply-handler naming branch (today trade/item/party only) so
tribe-relation, person-parameter, state-write and deferred closes are
named instead of falling to the generic else; repair the else fallback
so a `placed_close` (`phrase_key=None`) never formats `None` as `%d`;
pin a per-family status-string plus no-exception regression through the
stored view (tribe-only closes 4456/4649/8827, param anchor 5190,
writes-only Alfey 13764, deferred-only hermit 15869) — with the
unchanged evaluator splits (entry 352/857 zero refusals; reply
269/338/0/0) and the `--slice` regression. Do NOT model native tribe
tables or drain timing; an unroutable consumer closes partial with the
explicit reason. Ordered alternative, not a co-target: static RE of the
native `RS_SetTribesRelation` handler (`0x14040078`, three globals)
toward a modelled tribe delta — no placed reader is known, so it stays
an alternative until the live path names what is recorded. Out of
scope: a second outcome in the same interval, party-path work
(Kotar-only, zero in placed), trade-panel rework beyond reuse, corpus
recounts beyond the split pins, all-Saves rescans, node-tag switch
beyond the join, operand/tag semantics beyond reuse, route-cause
retries, panel position-mapping retries, screen-join retries, save-menu
hunt, whole VM, debugger re-arm/single-step beyond a single
observation, live patching, native actor activation/AI/follow/combat,
live pose/proximity, native close/audio/world parity beyond the applied
join, new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C147 recertification beyond reuse. Bounded static RE plus bounded
headless/function-level observation with verified cleanup plus one
bounded product correction only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy
writes; run outputs under `project_root/runs/`. Only operator clears
STOP. The C104–C147 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C147/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C147/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C147/closure.json`. Reporter inputs:
`reviews/archive/RE-C147/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C147-r1-to-RE-C148.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C147-r1-to-RE-C148.json`. ONE verified existing
@task C147 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1632. No reporter for a superseded revision (none in this
interval). Default verifies authentic completed bridge/actual agent_id
and verify-transition, preserves 1629–1631 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1631, then activates successor RE-C148 r1/G2/N3. New
review baseline 1631, interval 0/3, next 1632, review by 1635. C146
CLOSED PARTIAL finalr2 preserved; C145–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C147
current_revision: 1
final_revision: 1
original_baseline: 1628
review_baseline: 1631
counted: 3/10
N: 3
interval: 3/3
next: 1632
review_by: 1635
hard_ceiling: 10
preserved_iterations: [1629, 1630, 1631]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C147-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C147/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C147/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C147/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C147-r1-to-RE-C148.pre-transition.json
receipt: reviews/transitions/RE-C147-r1-to-RE-C148.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C147
reporter: one_verified_existing_@task_C147_reporter_before_1632
next_cycle:
  cycle_id: RE-C148
  type: live reply-path routing for every carried effect family — name tribe/param/writes/deferred closes in the reply-handler status and repair the close fallback, verified against stored views
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1631
  review_baseline: 1631
  latest_review: reviews/review-RE-C147-r1.md
state_next: RE-C148 r1/G2/N3 at 0/10, review baseline 1631, interval 0/3, next 1632/by 1635
unresolved_blocker: both viewer views carry tribe_relations and person_parameters_set with stored-view proof and the close gate keeps policy-only closes, but the naming lines sit inside the outer trade/item/party condition so family-only next views bypass live status naming with no status-string regression, the else fallback formats phrase_key None with %d (code-read TypeError on policy-only placed_close), and the tribe effect stays recorded not modelled (handler 0x14040078, constant 0.0); reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
