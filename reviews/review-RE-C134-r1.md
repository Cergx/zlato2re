# RE-C134 r1 review — observed Tk TALK-key admission of the session-input join; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C134`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1586–1588 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1585,
final review baseline 1588, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1586 `0d487aa6...` start
`2026-11-03T05:02:33.335785+00:00` COMPLETED; 1587 `64ab2104...` start
`2026-11-03T05:33:43.124261+00:00` COMPLETED; 1588 `d17dad1c...` start
`2026-11-03T06:01:52.789497+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`; no other pending gates; `active_cycle`
RE-C134.
Evidence `evidence/product-iteration-1586/1587/1588.json` exist. Selectively
verified in code (read-only): `input_play.dialogue_phrase_texts`
lazy sdb.pak open; `overlay_dialogue` font-shrink re-wrap with shared
`line_height` for measure and draw; `choose_placed_reply` via
`native_reentry_state` plus `configured_session_inputs` through
`placed_view_at_player_pixels`. Suites `766 -> 767 -> 768` and floors
`9 -> 10 -> 11` are reported, not rerun here. Cycle file touches are port +
tests + evidence + REPORTS/STATE per REPORTS bodies; working-tree
modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1586 SUPPORTED the admission mechanism and found a real defect first:
real viewer on l93_4 in PORT_ONLY mode, `p` key through the exact handler,
status `page 10082, 2 replies`, captures 550x663 differ by 93,647 px in
bbox (71,132)-(479,478). The PORT_ONLY bootstrap passed `sdb_pak=None`,
so the placed key raised `AttributeError`; fixed by
`input_play.dialogue_phrase_texts(sdb_pak=None)` lazy open with a test.
`--slice` intact (10082, [10086, 568]). Anchor-scoped boundary stated:
`l1.p618_svet_1zav` cannot be admitted through this key because `p`
exists only in PORT_ONLY mode, enabled only for the l93_4 seed bootstrap.
Suite 766 OK.
2. 1587 SUPPORTED the named row: real viewer on l1_3 in PORT_ONLY mode,
seed beside cell (276,114), real `p` key, status `page 2061, 1 reply`
for `L1.P618_Svet_1Zav` — the Hero-sheet session join reaching the real
window. Captures 1920x1009 differ by 21,195 px in bbox (660,78)-(1243,220).
Two drawing defects fixed on the way: 109px fitted frame refused 206px
of text, then a blunt clamp tripped the layout's own must-not-clip
assertion; the overlay now re-wraps with a smaller readable font
(18 -> 10) until the whole text fits and refuses only when even that
cannot, and the drawing loop uses the same `line_height` it measured.
Test pins 600x109 draws (>500 changed px) and 600x10 still refuses.
Suite 767 OK, `--slice` unchanged.
3. 1588 pinned the reply/reentry half at the function level and recorded
an honest window-level limit: `configured_session_inputs('RL_5')`
through `placed_view_at_player_pixels` gives page 2061 with reply 2063,
and `choose_placed_reply` accepts that key
(`test_the_reply_path_reenters_with_the_session_inputs`). The Tk
digit/dismiss step was NOT observed: the second driver (`p`, then `1`,
then `Escape`) no longer opens the page at all, the unchanged 1587
driver now fails the same way, and probes report no key delivery — while
an isolated five-line Tk program on the same host DOES deliver `<Key>`.
The failure is the viewer window's focus/visibility in a non-foreground
process, not the port. Suite 768 OK. No viewer process left behind in
any start.
4. Acceptance check. Item 1 MET: the named consumer (l1_3
`l1.p618_svet_1zav` 2061/2063) is admitted through the landed wiring with
window capture/pixel proof, plus the slice regression intact; no
fabricated pixels. Item 2 MET: only the bounded admission moved with
its observing regressions; the C104–C133 joins are not recertified here.

## Corrections and operational assessment

- One real bootstrap defect caught by the window that a function test
could not see: None sdb pak in PORT_ONLY mode, fixed with lazy open.
- Two real drawing defects caught by the named row: fitted-frame refusal
and measure/draw line-height desync, fixed with font-shrink re-wrap and
shared line height.
- One honest non-defect recorded with a control: Tk key delivery into
the viewer fails when the process is non-foreground; the isolated Tk
control delivers, so mechanism is proven and the limit is
focus/visibility, not the port. No retry-spin; the reply/dismiss Tk
step is left function-level with no window claim.
- No fragmentation: l93_4 admission -> named l1_3 admission -> reply
function pin is one dependent chain on the same viewer path. The
arithmetic/session/census arms and Zemfira/Alfey routes did not drift.
- Control discipline held: project-local Tk viewer only, no game launch,
input injection, debugger, authoritative/legacy writes. Captured/
admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY joins; Hero
sheet/census/session stay caller inputs with fail-closed refusals.
- Honest residual: the reply and dismissal Tk steps are function-level
only; synthetic Tk delivery depends on foreground focus, so further Tk
key retries are not the next slice.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is focus-independent (reply re-entry page without Tk) plus
existing tests. Optional user actions cannot block it.

## Why close completed rather than extend or revise

The planned target — ONE observed Tk TALK-key admission of the
session-input join with pixel proof and a stated boundary — is met and
exceeded: two window-level admissions (l93_4 10082 and the named l1_3
2061), three real defects fixed with observing regressions, slice
intact, and the reply half pinned at the function level with the Tk
limit reproduced and controlled. Extending spends ceiling starts on Tk
key retries the 1588 control already scopes to foreground focus.
Revising keeps the same outcome while trading a distinct successor for
rewording. Decision: close COMPLETED at 3/10 with seven ceiling starts
intentionally unused, and reselect below.

## Next slice (RE-C135 r1)

RE-C135 r1/G6/N3, baseline 1588, review baseline 1588, interval 0/3,
next 1589, review by 1592 (then 3/10), hard ceiling 10. Join the reply
half 1588 left function-level WITHOUT Tk focus: through the exact
`choose_placed_reply` reentry (`LastPhrase`/`LastAnswer`) plus
`placed_view_at_player_pixels`/`open_placed_dialogue_at` with
`configured_session_inputs` and `state_overrides=reentry`, prove the
re-entry page (or close) for `l1.p618_svet_1zav` reply 2063 with an
observing regression and the `--slice` intact — or the exact
anchor-scoped reason it stays function-level. Ordered alternative (not
a co-target): native save/world parity for ONE joined effect (tipograf
`item` arithmetic store or one povtor write) with its exact save anchor.
Out of scope: further Tk key/digit/Escape retries, corpus recounts,
all-Saves rescans, node-tag switch beyond the join, operand/tag-21/6/8/
id-0/party-name/parameter/clock semantics beyond reuse, route-cause
retries, panel position-mapping retries, screen-join retries, save-menu
hunt, whole VM, debugger re-arm/single-step beyond the single
observation, live patching, native actor activation/AI/follow/combat,
live pose/proximity, native close/audio/world parity beyond the recorded
join, new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C134 recertification beyond reuse. Bounded headless/function-level
observation with verified cleanup plus one bounded product correction
only; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C134 joins are
not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C134/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C134/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C134/closure.json`. Reporter inputs:
`reviews/archive/RE-C134/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C134-r1-to-RE-C135.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C134-r1-to-RE-C135.json`. ONE verified existing
@task C134 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1589. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1586–1588 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1588, then activates successor RE-C135 r1/G6/N3. New review baseline
1588, interval 0/3, next 1589, review by 1592. C133 CLOSED COMPLETED
finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED
PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129
CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1
preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL
finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED
PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122
CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1
preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL
finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED
PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115
CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113
CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL finalr3; C111 CLOSED
PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/
C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED
preserved. Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C134
current_revision: 1
final_revision: 1
original_baseline: 1585
review_baseline: 1588
counted: 3/10
N: 3
interval: 3/3
next: 1589
review_by: 1592
hard_ceiling: 10
preserved_iterations: [1586, 1587, 1588]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C134-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C134/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C134/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C134/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C134-r1-to-RE-C135.pre-transition.json
receipt: reviews/transitions/RE-C134-r1-to-RE-C135.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C134
reporter: one_verified_existing_@task_C134_reporter_before_1589
next_cycle:
  cycle_id: RE-C135
  type: placed reply re-entry page joined without Tk focus
  global_milestone: G6
  N: 3
  revision: 1
  baseline_iteration: 1588
  review_baseline: 1588
  latest_review: reviews/review-RE-C134-r1.md
state_next: RE-C135 r1/G6/N3 at 0/10, review baseline 1588, interval 0/3, next 1589/by 1592
unresolved_blocker: reply/dismiss Tk steps function-level only (non-foreground focus limit with isolated-Tk control); native session/save/world parity stays open
user_only_blocker: null
```
