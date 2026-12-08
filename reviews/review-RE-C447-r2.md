# RE-C447 r2 final review — CLOSED PARTIAL at4/10; select the bounded schema29 graphical reader repair

**Decision: `close_partial` → RE-C448 r1/G5/N2.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline2558; r2 review baseline2561; final interval
2562,1/1; cycle4/10. Canonical outcomes remain2559`completed`,
2560`completed`,2561`partial`,2562`partial`; no failed, interrupted or
unfinished ID exists. Six unused ceiling starts do not transfer. This is a
genuine outcome close, not a revision or rename to escape the interval.

## Actual behavior and accepted scope

Strict schema29`calculated-placed-commander-post-7651-close-v1` remains
unchanged. The retained producer document
`runs/iteration2561-c447/gui-good.journey` has SHA-256
`c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c`.
The direct codec artifact remains15/15. The current gated producer artifact is
child PID5176, parent3500, return0, with11/11 named checks true. It used rendered
Journey controls through7649/7651, saved the same document, refused an altered
held Load and retried the valid document. Its four recorded source hashes match
the current`replay/input_play.py`,`replay/placed_checkpoint.py`,
`replay/placed_session.py` and`replay/placed_terminal.py` bytes.

The current ordinary CLI artifact is held child PID12316 and fresh child
PID10032, parent4044, both return0, with19/19 named checks true. The fresh child
restored page-free at2454,1186, reached7644 and selected7645; only committed
`L12`changed1→2, with exact ordered requests, Hero reference/amount rows and
P543 ledger. The artifact contains no implementation-source hash set, so its
post-final-edit timing is assignment-reported rather than independently
hash-bound. Both CLI and producer checks remain named projections, not complete
all-state/resource equality. Producer`same_pid_artifact` is self-equality and
`raw_streams` accepts empty stderr.

R2 added the`POST_7651_PROFILE` import and`context=='l10_1'` classification in
`open_journey_panel`, but the planned startup loader branch is still absent.
`replay/input_play.py:8838-8876` handles several profiles and then falls through
to`walk_load_journey_position`; it never calls
`walk_load_post_7651_position(..., startup=True)` there. The retained fresh-mode
harness also launches`l10_1` (`schema29_gui_child.py:211-213`), while Journey
launcher buttons are created only for scene`l1_3`
(`replay/input_play.py:9156-9198`). These two concrete route/dispatch gaps
explain why no fresh Toplevel/7644→7645 artifact exists; no successful fresh
graphical reader is accepted.

All retained behavior is PORT_ONLY production-widget/CLI behavior. No physical
pointer, screenshot, native/captured/admitted parity or whole-game completion
is claimed. Optimization is UNMEASURED; no user-only action blocks the successor.

## First missing predicate and RE-C448 executable interval

The first missing predicate is one distinct fresh graphical OS child that
starts through the existing`l1_3` earned post-7651 launcher, opens the existing
Journey Toplevel, restores page-free at`l10_1`/`L10_1_e_L10_5`, walker2454,1186,
shared Restart2400,1125, reaches rendered Commander7644 and invokes rendered
7645 exactly once. The real choose handler must return a closed page; only
committed`L12`may change1→2, with requests, owner, ledger, walker/origin, party,
Diary/registration and source bytes unchanged under an explicit authored
metadata allowlist.

**RE-C448 r1/G5/N2; baseline/review baseline2562; next2563; review by2564.**

1. **2563 — correct the retained fresh route and finish the missing dispatch.**
   Retain one pre-change fresh-mode refusal with raw streams. Change only the
   fresh harness scene to`l1_3` and add the explicit`POST_7651_PROFILE` branch
   calling`walk_load_post_7651_position(..., startup=True)` in
   `open_journey_panel`. Update the directly affected Journey assertion in
   `tests/test_tk_journey_panel.py`; run only that focused file after the last
   edit. Do not rerun the stale commander suite or alter codec/save guards.
2. **2564 — prove the intended fresh graphical consumer.** Run one distinct
   background-safe child through the corrected harness and exact
   `gui-good.journey` bytes. Require exactly one earned launcher and one Journey
   Toplevel, then use rendered controls to reach7644 and invoke7645 once.
   Retain PID/parent/argv/return, raw stdout/stderr, current source/resource/
   document hashes, handler count/return, initial/page/after snapshots and a
   fresh`runs/iteration2564-c448/manifest.json`. Compare complete declared
   state with the authored allowlist. If the same no-Toplevel failure repeats
   after both corrections, retain the exact status and request early review;
   do not broaden scope or manufacture another start.

No new save schema, guard loosening, second viewer/launcher, synthetic state,
manual reward, item transfer/equipment, P382/P618, full P251 child55/Diary,
P333 continuation, native absent-root allocation, native/captured/physical
parity or optimization claim. G5 and`project_complete:false` remain
PARTIAL/incomplete.

## Archives and default handoff

Verbatim final r2 plan and pre-reset reports are archived as
`reviews/archive/RE-C447/task-plan-r2.md` and
`reviews/archive/RE-C447/iteration-reports-r2.md`. `closure.json` records
`cycle_closed:true`, outcome`partial`, range2559–2562 and count4/10. Reporter
inputs are`reviews/archive/RE-C447/reporter-inputs.json`; recovery preimage is
`reviews/transitions/RE-C447-to-RE-C448.pre-transition.json`. The ready close
receipt is`reviews/transitions/RE-C447-to-RE-C448.json`, written last after the
new C448 report header is reset.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the completed review/pending state, runs
`verify-transition`, aligns STATE/NEXT without rewriting owner edits, then runs
`activate`. Dispatch and acknowledge one RE-C447 reporter before begin2563.
Preserve starts/reports2559–2562 and all immutable archives. This review ran no
test, build, formatter, game, debugger, input, capture, activation, reporter,
agent or git mutation.

Recommended sole Current NEXT: **RE-C448 r1/G5/N2 (baseline/review baseline2562;
next2563, review by2564): correct the fresh schema29 harness to the earned l1_3
launcher, add the missing post-7651 startup dispatch, then prove one distinct
fresh graphical reader reaches rendered7644→7645 exactly once with complete
declared-state/raw-provenance preservation. PORT_ONLY. RE-C447 CLOSED PARTIAL
at4/10; activation/reporter gate before2563.**

Unresolved blocker: none user-only. The fresh reader has two bounded technical
defects; native/captured/physical parity remains parked.
