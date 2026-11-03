# RE-C135 r1 review — reply re-entry joined without Tk focus; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C135`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1589–1591 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1588,
final review baseline 1591, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1589 `15c2f403...` start
`2026-11-03T06:42:41.615027+00:00` COMPLETED; 1590 `2f1bafe5...` start
`2026-11-03T07:09:36.614561+00:00` COMPLETED; 1591 `f09e1914...` start
`2026-11-03T07:38:52.476612+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C135; no other pending gates.
Evidence `evidence/product-iteration-1589/1590/1591.json` exist. Selectively
verified in code (read-only): `choose_placed_reply` via `native_reentry_state`
plus `configured_session_inputs` through `placed_view_at_player_pixels`;
`HANDLED_COMMANDS` name-first refusal before argument parsing;
`RS_PASS_TO_TRADE_PANEL` 0x0700000D recorded as a `trade-panel` effect;
`_check_write_name` creation rule for syntactically valid identifiers with
non-identifier refusal preserved. Suites `768 -> 771 -> 773` and floors
`49/51` are reported, not rerun here. Cycle file touches are port +
tests + evidence + REPORTS/STATE per REPORTS bodies; working-tree
modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1589 SUPPORTED the named re-entry with its real outcome instead of a
non-null check: page 2061 with reply (2063,) → `choose_placed_reply` →
`{'LastPhrase': 2061.0, 'LastAnswer': 2063.0}` — exactly the two values the
server writes on a reply — and the re-entry evaluation returns no phrase
and no replies, so the conversation closes and the viewer's
`next_view is None` branch is the correct one. The same page comes out of
`placed_view_at_player_pixels` with `configured_session_inputs`, so the
viewer entry and the function-level join agree. Nothing needs Tk focus,
which is exactly the 1588 limitation. Suite 768 OK; `--slice` still prints
the l93_4 guardian page 10082 with replies [10086, 568].
2. 1590 measured the reply half over the whole placed corpus (607 re-entries)
and fixed two real defects of reporting, not of semantics: the generic
tag-50 arm parsed arguments before deciding whether it models the command,
so `RS_SetPersonParameterI` (three arguments) reported "too many arguments"
and hid which command was unsupported; `HANDLED_COMMANDS` now refuses an
unmodelled command by name first. `RS_PassToTradePanel` 0x0700000D takes no
arguments and only opens the trade window, so it is recorded as an effect
(`{'command_id':..., 'effect':'trade-panel'}`) with no invented trade state.
Split moved 260/309/**37**/1 → 261/328/**17**/1. Residual named:
`RS_SetPersonParameterI` x3, `RS_SetTribesRelation` x3, ten absent-variable
writes, non-numeric item counts. Suite 771 OK, floors 49/28.
3. 1591 closed the ten absent-variable refusals with packaged evidence plus a
product rule: the five names are written and read inside their own graphs
(`L10_ruler_povtor` 2/2, `L10_smith_povtor` 2/2, `L11_ruler_povtor` 2/2,
`uznik1` 4/4, `L06_P16_Witch_povtor1` 2/2), none is in slot1's 945 variables
exact or case-insensitive, so the first visit must create the value the
second visit reads. `_check_write_name` writes existing names as before,
creates any other syntactically valid identifier, and still refuses a
non-identifier with the same message. Split → **263 further pages /
334 closes / 9 refusals / 1 no-page**; the placed corpus stays 352 pages
with zero refusals. Residual named: `RS_SetPersonParameterI` x3,
`RS_SetTribesRelation` x3, `RS_AddTime` x1, non-numeric item counts x2.
Suite 773 OK, floors 49/51.
4. Acceptance check. Item 1 MET: the named consumer (`l1.p618_svet_1zav`
reply 2063 to its close) is joined through the exact re-entry path with
packaged anchors, plus the slice regression intact; no fabricated pages.
Item 2 MET: only the bounded re-entry moved with its observing regressions;
the C104–C134 joins are not recertified here.

## Corrections and operational assessment

- One real diagnostic defect caught by the corpus: argument-count-first
refusal hid the unmodelled command name; fixed by name-first refusal with a
synthetic diagnostics pair.
- One real coverage defect: the no-argument trade-panel request was refused
instead of recorded; fixed as a recorded effect (21 re-entries moved).
- One real semantic rule with packaged write/read proof in five graphs plus
save-absence proof: script writes create syntactically valid variables, as
the native manager does; non-identifiers still refuse.
- No fragmentation: named re-entry → corpus measure with diagnostics fix →
creation rule is one dependent chain on the same reply path. The
arithmetic/session/census/admission arms and the Zemfira/Alfey routes did
not drift.
- Control discipline held: package and save reads plus unit tests only; no
game launch, input injection, debugger, authoritative/legacy writes.
Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY joins;
session inputs stay caller inputs with fail-closed refusals.
- Honest residual, all named: `RS_SetPersonParameterI` x3,
`RS_SetTribesRelation` x3, `RS_AddTime` x1, non-numeric item counts x2,
1 no-page. Reply/dismiss in the window remain function-level only (the 1588
focus limitation, unchanged and not retried here).
- The three assignment-suggested handler VAs for the successor
(`RS_SetPersonParameterI` 0x140409D4, `RS_SetTribesRelation` 0x14040078,
`RS_AddTime` 0x14040F34) were NOT verified in this review — no static read
was performed here and no run in this interval references them. The
successor binds its chosen anchor before modelling.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is one modelled command arm with the corpus pin, plus existing tests.
Optional user actions cannot block it.

## Why close completed rather than extend or revise

The planned target — join the reply half without Tk focus, with an
observing regression and the `--slice` regression — is met and exceeded:
the named re-entry is pinned with its real close outcome, the whole-corpus
split is measured (607 re-entries), two diagnostic defects and one semantic
rule are fixed with observing regressions, the slice stays intact, and the
placed corpus holds 352 pages with zero refusals. Extending spends ceiling
starts on command arms the plan explicitly scoped as the successor, not this
interval. Revising keeps the same outcome while trading a distinct successor
for rewording. Decision: close COMPLETED at 3/10 with seven ceiling starts
intentionally unused, and reselect below.

## Next slice (RE-C136 r1)

RE-C136 r1/G2/N3, baseline 1591, review baseline 1591, interval 0/3,
next 1592, review by 1595 (then 3/10), hard ceiling 10. Bind and model ONE
reply-side unmodelled command — suggested first `RS_SetPersonParameterI`
(the assignment-supplied 0x140409D4 must be verified, not assumed), with
`RS_SetTribesRelation` and `RS_AddTime` as ordered alternatives, not
co-targets — land it with an observing regression, move the corpus split
(263/334/9/1) with the reason, keep the placed 352 pages at zero refusals
and the `--slice` (10082/[10086, 568]) intact. The non-numeric item counts
need a shape check first and are not a co-target. Out of scope: Tk
key/digit/Escape retries, a second command in the same interval, corpus
recounts beyond the split pin, all-Saves rescans, node-tag switch beyond the
join, operand/tag-21/6/8/13/14/15/16/17/18/id-0/party-name/parameter/clock
semantics beyond reuse, route-cause retries, panel position-mapping retries,
screen-join retries, save-menu hunt, whole VM, debugger re-arm/single-step
beyond the single observation, live patching, native actor
activation/AI/follow/combat, live pose/proximity, native close/audio/world
parity beyond the recorded join, new slot/schema, trade/door/equipment/
travel, parked campaign or C100–C135 recertification beyond reuse. Bounded
headless/function-level observation with verified cleanup plus one bounded
product correction only; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C135 joins are
not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C135/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C135/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C135/closure.json`. Reporter inputs:
`reviews/archive/RE-C135/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C135-r1-to-RE-C136.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C135-r1-to-RE-C136.json`. ONE verified existing
@task C135 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1592. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1589–1591 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1591, then activates successor RE-C136 r1/G2/N3. New review baseline
1591, interval 0/3, next 1592, review by 1595. C134 CLOSED COMPLETED
finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED
COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130
CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1
preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL
finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED
PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123
CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved;
C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL
finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED
COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114
CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL
finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED preserved. Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C135
current_revision: 1
final_revision: 1
original_baseline: 1588
review_baseline: 1591
counted: 3/10
N: 3
interval: 3/3
next: 1592
review_by: 1595
hard_ceiling: 10
preserved_iterations: [1589, 1590, 1591]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C135-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C135/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C135/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C135/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C135-r1-to-RE-C136.pre-transition.json
receipt: reviews/transitions/RE-C135-r1-to-RE-C136.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C135
reporter: one_verified_existing_@task_C135_reporter_before_1592
next_cycle:
  cycle_id: RE-C136
  type: reply-side unmodelled command arm joined
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1591
  review_baseline: 1591
  latest_review: reviews/review-RE-C135-r1.md
state_next: RE-C136 r1/G2/N3 at 0/10, review baseline 1591, interval 0/3, next 1592/by 1595
unresolved_blocker: reply/dismiss Tk steps function-level only (non-foreground focus limit with isolated-Tk control); native session/save/world parity stays open
user_only_blocker: null
```
