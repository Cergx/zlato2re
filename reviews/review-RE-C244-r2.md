# RE-C244 r2 review — finish the same integration

Decision: **revise_approach**, not close. RE-C244 r3/G1/N3; original baseline2017,
review_baseline2021; next2022, review by2024/before2025. FOUR completed starts
2018–2021 preserved, cycle4/10, six ceiling starts remain. Late begins2020/2021
remain disclosed. acceptance_met:false/cycle_closed:false/project_complete:false.

## Original acceptance and actual behavior

1. **Bounded calculated installation supported; lifetime incomplete.** Retained
   source/tests install root482/value0/flag1, child483 incomplete, pending empty,
   localized title/description using GameClock.fresh(). Actual emitted requests
   remain distinct from calculated roots. This is PORT_ONLY, not native Journal,
   native clock or close-timing parity. Non-close admission and progress retention
   defects below still prevent full criterion1/2 acceptance.
2. **run() lifecycle supported, intended-main acceptance partial.** Existing tests
   show repeated installed diary reads, named post-close open refusal, Restart
   clearing/reopening. They construct PlacedTerminalSession and call run(StringIO),
   with fixed reply keys; main startup, output-derived choices and a fresh offered
   action after Restart remain unobserved. No OS child is required: a directly
   observed production-main in-process route is expressly allowed by r2.
3. **Exact callable restoration repaired; atomic preservation still unproved.**
   test_native_diary_root_group.py176–182 restores the captured callable before
   raising; restored_at_failure==[True] is a real predicate. But refused_state is
   appended at179, BEFORE restoration/raise and BEFORE run catches the exception.
   assertEqual(refused_state,[before]) at190 compares TWO PRE-FAULT observations,
   not first post-refusal state. It cannot detect mutation in the catch path or
   intervening product state changes. This corrects the assignment/evidence/report
   claim of refused-state equality; preserve their original bytes and append a
   factual correction. _diary_session_state200–206 also omits hero_owner,
   publication/delivery/presentation, last reply/header and relevant lifecycle
   handles; committed/view are retained aliases, not independent mutable snapshots.
   The two identical close inputs and single close/root output are useful bounded
   retry evidence, not whole affected-state atomicity. Criterion3 remains partial.

## Concrete remaining integration defects

- placed_session.py2134 still invokes _prepare_calculated_close on every candidate,
  including non-close;2155 installs its result unconditionally.
- placed_terminal.py102–122 still ignores view, opens the catalog and reconstructs
  fresh quest/diary containers from cumulative requests.124–129 still destroys
  installed calculated fields on None. Thus non-close/unrelated choices can gain
  a new fallible catalog dependency, rebuild progress or retire it accidentally.
  These are direct source findings, not reviewer-executed gameplay claims.
- Snapshot repair is real: placed_session.py1911–1917 retains all three fields;
  restore sets them back. The regression222–239 manually clears/restores roots
  and rows. It does not exercise an authored transition rollback or assert the
  restored calculated_quests value. Do not demand a broad snapshot campaign.
- resume1385–1387 refuses many incompatible live quest states. No demonstrated
  stale successful Load is claimed. Inspect only affected reachable branches;
  preserve explicit unsupported checkpoint behavior without inventing a schema.

## One concrete next action

**Complete the close-only, non-destructive installed-diary transition and observe
it through one actual production-main lifecycle.** This is the same C244 product
integration, not a proof-only successor. Enforce supported close admission; avoid
catalog work on unrelated/non-close candidates; preserve existing installed
progress on no-op/unsupported results; do not reapply cumulative requests. Bind
needed deltas to the actual emitted supported batch and existing installed state,
without broadening command semantics or newly refusing unrelated supported play.
Reuse existing snapshot/restore, Restart and checkpoint refusal contracts.

Then use the existing ordinary harness conventions for one main startup and held
loop: derive choices from emitted offers; record independent pre-fault state and
FIRST post-refusal state at the consumer boundary; include affected view/receipt,
publication/delivery/presentation, owner/committed/request/derived state and
lifecycle handles. Restore exact callable BEFORE raise, no observer rollback,
then immediately retry the identical action once without an intervening status
command. Continue installed/repeated read, named reentry refusal, Restart/empty
and one fresh output-derived offered action. A main in-process observation is
sufficient; do not spend an iteration creating a generic pipe/preload envelope.
Run narrow changed regressions/P551/request-only/save contracts after the repair.

## Operational assessment and verification scope

Reviewer read AGENTS/workflow, live plans/status/STATE header, evidence2020–2021,
relevant source and test assertions; ran workflow status only, no tests/build,
game/debugger/research, agents or git. Retained2021 root report12/12 in23.750s;
retained2020 root11/11 in21.688s, save8/8 in0.450s +31/31 in1.678s;2019
P551/restart5/5 in20.432s. These are reported scopes, not reruns or full-suite
acceptance; full terminal suite unrun. Optimization **UNMEASURED**: no comparable
performance baseline/proxy. No ablations were supplied or executed for this review.

Bottleneck: r2 repaired two local items but left its named product admission/
lifetime work unchanged and mislocated the refusal observer. Not missing native
inputs, not a reason to require a whole quest subsystem. No new F5/menu/INT3/text/
panel acquisition. Four dependent starts are not four equivalently failed probes;
finish the coherent action, review early only on actual outcome/material
invalidation/equivalent failures without useful alternative, otherwise at N3.
No user-only blocker; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.
STOP/mode/owner/roles/LOOP unchanged.

## Artifacts and parent application

Archived byte-verbatim before replacement: reviews/archive/RE-C244/task-plan-r2.md,
iteration-reports-before-r3.md, global-plan-before-r3.md, user-actions-before-r3.md.
Revision disposition: reviews/archive/RE-C244/revision2-closure.json;
recovery: reviews/transitions/RE-C244-r2-to-r3.pre-revision.json.
Ready revision receipt LAST: reviews/transitions/RE-C244-r2-to-r3.json.
No genuine cycle close; closed-cycle reporter inputs:null. REPORTS metadata only
changes; all four start/report blocks stay verbatim. STATE/status/RESULTS_RU,
implementation/tests/evidence are strategist-untouched.

Parent: verify bridge role/identity/success/actual usage/nonempty result;
verify-revision; align factual STATE/sole NEXT preserving Iteration2021/history/
lessons/all four starts and late begins; apply revise, NOT activate. Suggested
NEXT: “RE-C244 r3/G1/N3; review2021; next2022, by2024: finish close-only diary
lifetime + production-main first-post-refusal/immediate retry; PORT_ONLY.”
Append the pre-fault-vs-post-refusal correction to factual evidence/STATE without
rewriting canonical reports. No reporter, new primary, new driver or user gate.
