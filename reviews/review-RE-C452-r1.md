# RE-C452 r1 final review — CLOSED PARTIAL; select the production graphical branch7635 lifecycle

**Decision: `close_partial` → RE-C453 r1/G5/N2.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline/review baseline2574; starts2575–2576,
2/2 interval and2/10 cycle. Canonical outcomes are `completed`/`partial`;
no failed, interrupted or unfinished ID exists. Eight unused ceiling starts
do not transfer. One C452 reporter is required after verified C453 activation.

## Actual behavior retained

Iteration2575 resumed exact C450 schema26
`b1a6eff711f62a5eeb5346a71b4cb57189c78713d106f109ca65ca6800e00d24`
in parent10752/child24212. The real Inventory and Restart controls kept one
Toplevel identity, replaced Hero995/sword532×2/P543 MON5 with explicit
no-owner/unavailable rows, cleared selection/detail, published
`Carried total unavailable`, and left the document unchanged. Recorded focused
result: `1 OK6.448s`.

Iteration2576 used parent13216, held child2480 and distinct fresh child13496;
all recorded return0. The held child repeated the exact Restart result. Both
altered schema26
`2d7b3466af69e970ffe7b003d8c04b5ce3ea0ab2ed3281db1ab8ade2a415191e`
and the unchanged valid schema26 were then refused through the real Load
control with the named capital-provenance error. Toplevel identity, no-owner
rows/recipients/detail/total, session snapshot and document hashes stayed
exact. Close/reopen retained the no-owner state.

The fresh child restored page-free with complete rows
`1. Деньги  x995` and `2. Качественный стальной меч  x2`, the sole P543 MON5
recipient row and exact packaged sword detail. It made zero `choose` calls and
left the valid document byte-identical. Reviewer JSON comparison confirms
held/fresh complete rows, recipients and detail equality; the held total is
exactly `Carried total: 40 native units (4 kg) from 2 owned row(s)`.
Recorded checks, not rerun: C452 focused `1 OK12.135s`; C451+C450
`2 OK25.738s`; evidence validator `failures:0`.

## First unmet predicate and route decision

**Valid post-Restart Load into the same Toplevel is not achieved.**
`PlacedTerminalSession.walk_load_post_8390_position` accepts only the exact
reached capital entry or a fresh `l10_1` launch at target `(14,142)` with no
entry (`replay/placed_terminal.py:2998–3021`). `journey_restart` calls
`session.walk_restart()` and reprepares the existing panel
(`replay/input_play.py:8391–8420`); it does not create that fresh capital
session. The earned post-8390 launcher is constructed only on startup from an
already-resumed schema26 (`replay/input_play.py:9192–9196`). The current product
therefore has no supported same-process control that restores the required
capital provenance after Restart. Traveling the full route or adding a new
session/launcher replacement is outside C452's bounded scope; weakening the
guard is incorrect. Close partial rather than rename the missing edge.

The checked-in harness now compares complete held/fresh row lists and compares
the earned total to a literal, but it does not capture the fresh total label or
assert cross-child recipient/detail equality. Its manifest records only test
and `input_play` hashes after execution, not a prelaunch full source/resource
set. Exact recipient/detail equality above is a reviewer artifact finding.
These limits prevent strict-harness/full-provenance acceptance without erasing
the observed Restart/refusal/fresh behavior.

All behavior remains production-Tk PORT_ONLY with real widgets, programmatic
events and mocked mainloop. No physical pointer/screenshot, native/captured
parity, equipment/use/drop/transfer, P251 child55/Diary, P333, P382/P618 or
whole-game completion is claimed. No repeated equivalent failure or measured
performance bottleneck occurred; optimization is UNMEASURED.

## RE-C453 r1/G5/N2 — production graphical schema26 branch7635 lifecycle

C384 already accepts ordinary-terminal branch7635 codec/Save/fresh restore,
and C450 accepts the production graphical lifecycle only for branch7634.
Complete the second authored branch through the actual graphical consumer,
not another codec or Restart-provenance campaign. Baseline/review baseline2576;
next2577; review by2578; N2:

1. **2577 — earn and visibly Save branch7635.** In a distinct background-safe
   gated Tk child, resume exact C449 schema29
   `c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c`.
   Play rendered7644→7646→8390, assert the sole sword532 1→2 owner delta at
   7646, choose emitted reply7635, reach7648 and dismiss. Use the real Save
   control to write strict schema26 branch7635 with exact Hero812×995+532×2,
   committed map, ordered P251 requests and sole P543 MON5. Hold the C450
   branch7634 document as the wrong-branch control; require exact view/session/
   file preservation and valid same-control retry.
2. **2578 — distinct fresh graphical no-regrant reader.** Resume the exact
   branch7635 bytes in a distinct child. Require page-free restore at the saved
   walker, zero `choose` calls before/through restore, exact inventory rows/
   recipients/detail/40-unit total and unchanged bytes. Reopen Commander7644
   and prove no second sword/payment/request/ledger/progression delta. Strengthen
   retained complete-row/recipient/detail/total and prelaunch source/resource/
   document predicates; run only C453, C450 and shared schema26 consumers once
   after the last edit.

No new save schema, launcher/viewer/owner model, reward, equipment action,
native producer, physical proof tail, aggregate suite or optimization claim.
Authoritative, legacy and base roots remain immutable. No user action is
required. G3/G5 and `project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim final plan and pre-reset reports are
`reviews/archive/RE-C452/task-plan-r1.md` SHA-256
`1436e86d44f2bb590e7d8765a5d69f61c654cd35e7b17f53fc6a384940e783f9`
and `reviews/archive/RE-C452/iteration-reports.md` SHA-256
`07af14420644935a019a02fc589158e15310c72da7194361749bed660ee54299`.
`reviews/archive/RE-C452/closure.json` records the partial outcome, range2575–2576
and count2/10. Recovery preimage:
`reviews/transitions/RE-C452-to-RE-C453.pre-transition.json`. Reporter inputs:
`reviews/archive/RE-C452/reporter-inputs.json`. Ready close receipt LAST:
`reviews/transitions/RE-C452-to-RE-C453.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs `verify-transition`, aligns sole STATE/NEXT without
rewriting owner edits, then runs `activate`. Dispatch and acknowledge one C452
reporter before begin2577. Preserve starts2575/2576, outcomes completed/partial,
immutable finish/evidence bytes and all archives. This review ran no test,
build, formatter, game, debugger, input, capture, activation, reporter, agent
or git mutation.

Recommended sole Current NEXT: **RE-C453 r1/G5/N2 (baseline/review baseline2576;
next2577, review by2578): earn/save schema26 branch7635 through the real
production Tk consumer, prove held wrong-branch refusal/valid retry and a
distinct fresh graphical no-regrant reader with exact inventory continuity.
PORT_ONLY. RE-C452 CLOSED PARTIAL at2/10; activation/reporter gate before2577.**
