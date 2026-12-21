# Review RE-C636 r2 - eight starts executed (2883-2890, all partial): the offline vtable candidate was bound then REFUTED, the launcher/picker recipe was pinned, but the live session still never ran (zero live attempts in eight starts), so the cycle closes PARTIAL as its r2 plan pre-registered, and successor RE-C637/G3 (N=6) takes the staging orchestration plus the live read as one combined first leg

**Verdict: ACCEPT 2887-2890 as executed and recorded within their stated
scopes. Decide close_partial: RE-C636 closes PARTIAL at revision 2
(`reviews/archive/RE-C636/closure.json`, status `partial`; transition
`reviews/transitions/RE-C636-to-RE-C637.json`). Eight unique starts
2883-2890, all partial, no completed/failed/interrupted/unfinished start;
the remaining two ceiling starts are surrendered with the cycle, not
transferred. No port change in either revision. The r2 plan
pre-registered that this review closes the cycle in every outcome, and
its PARTIAL branch applies - with one correction to its wording: the
live read was not attempted and repelled, it was never attempted at all.
Rejected alternative: an in-cycle r3 with the two remaining ceiling
starts. Two starts cannot carry the coherent successor outcome (write
the staging orchestration, run the live read through it, decompile-bind
the named slots, conditionally fix and accept at L4/L20/L19, plus a
contingency), and compressing them into two would repeat exactly the
preparation fragmentation r1 and r2 already exhibit. G3 stays PARTIAL;
G4 stays PARTIAL untouched - C636 never touches calculator/combat scope.
No user action required.**

## What is actually achieved (2887-2890)

- Iteration 2887 (partial, offline): of the 35 triple-field container
  writers, exactly one (FUN_140358d4) appears as a dword in a data
  section - at 0x14092ee8 inside the .data1 table 0x14092ed8, all twelve
  dwords code pointers - so slot 0x10 of that table is FUN_140358d4,
  exactly the slot FUN_14007e20 dispatches with (this+0x40). Recorded
  correctly as a CANDIDATE: the live instance's vtable was not read.
  `evidence/rl5-c636-vtable-slot-bind-20261221.json`.
- Iteration 2888 (partial, static refutation): the 0x14092ed8 candidate
  is REFUTED as the sheet sub-object's vtable. FUN_140358d4 is
  `__thiscall(this, param_1, param_2, param_3)` - four arguments against
  the one-argument (this+0x40) dispatch - and its only 0x44 access is a
  stack local (`local_20 + 0x44 = 0`), not a container write on this.
  The 2887 intersection was coincidental; recorded as such.
  `evidence/rl5-c636-slot-bind-refuted-20261221.json`.
- Iteration 2889 (partial, scoping): the launcher CLI is bound -
  `tools/_native_menu_input.py --steps` takes KEY / SCAN:KEY /
  CLICK@x:y*count / BURST@x:y*15 / HOVER@x:y / DOUBLE@x:y, and
  `--interactive-seconds` keeps the game alive for a concurrent attach.
  The live session was NOT executed: picker coordinates and attach
  timing were not yet pinned. `evidence/rl5-c636-live-leg-scoped-20261221.json`.
- Iteration 2890 (partial, recipe pinned): picker coordinates, the
  post-launch save-staging rule, the held-I sheet open and the WM_CLOSE
  close were pinned from the project picker-navigation measurements.
  The remaining gap is named exactly: a scripted orchestration that
  stages the variant save between the launcher's picker clicks
  (`--steps` has no inline sleep or file copy) before the observer
  attach. `evidence/rl5-c636-live-recipe-pinned-20261221.json`.

What is NOT achieved: the v0/v40 VALUES. Across all eight starts
(2883-2890) zero live sessions ran, no sheet-instance vtable RVA has
been named, no slot target bound, no decompile-bind ran, and the
conditional fix leg correctly never ran. The gate and the 30->20
population drop remain unbound; the L4 port divergence stands shown
(C634: base equals native (8, 8, 20, 13, 9, 7, 11), `effective_stats`
applies worn rows (8, 10, 22, 14, 11, 9, 11)).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2890 and its sole NEXT, LOOP, GLOBAL_PLAN, the r2 TASK_PLAN
(whole, incl. close rule), REPORTS 2883-2890, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C636 r2, review pending, reporting
null) and `re_workflow.py status` (`review_pending`), the C636 r1
review and the C635 r2 closure/transition as format precedent, and
`tools/re_workflow.py` `verify_transition` requirements. All four r2
evidence records re-read against their disclosed scopes. Spot checks
by the reviewer: `runs/re-2885/ObservePump.exe` (51.5K) and
`runs/re-2886/capture.py` exist; the launcher help at
`tools/_native_menu_input.py:781` carries the CLI tokens 2889 claims;
`replay/hero_card.py` still carries both `word + level // 4` sites
(lines 185, 262) - port unchanged, consistent with every report. One
limit on verification: the picker-navigation skill cited by 2890 is
not resolvable in the reviewer's session, so the 2890 coordinates are
accepted as recorded, not independently re-measured; the successor's
first leg must verify them against live picker frames before relying
on them. No Ghidra re-run by the reviewer: the 2888 refutation stands
on its recorded decompile (arity plus stack-local field access) and
is not reopened. No tests, game or builds run by the reviewer; the
parent runs checks after the owners finish.

## Why close PARTIAL now, and why a successor (fragmentation)

Stated plainly: r2 fragmented the same way r1 did. The r2 plan put the
live session first and forbade preparation-only starts; r2 instead
spent its first start on an offline bind the plan had scheduled second
(and only after a live read), its second refuting that bind, and its
last two scoping and pinning the live leg it never ran. Eight starts,
zero live attempts, zero port change. Preparation is now genuinely
complete - observer built (2885), driver prepared (2886), candidate
route exhausted and refuted (2887-2888), launcher CLI bound (2889),
recipe pinned (2890) - and the one missing piece is a concrete tool:
the staging orchestration. That is a deliverable, not another scoping
question, and it is the successor's first leg, built and run in the
same start.

Closing PARTIAL is the pre-registered r2 outcome, and it is honest
without claiming the live read failed: the close records that the
bounded attempts in this cycle produced no instance/vtable binding,
which is true (the only binding attempt made, the offline candidate,
was refuted; the live attempt was never made because the orchestration
it needs did not exist). An r3 inside the same cycle gets only the two
remaining ceiling starts - not enough for orchestration + live read +
bind + conditional fix/acceptance + contingency - and would end at the
hard maximum with the same compression problem. A fresh successor
cycle with the workflow-default N=6 carries the identical gate question
under a new, concrete outcome (orchestration tool delivered and used),
which is a genuinely replaced outcome, not a rename to escape N: the
two surrendered ceiling starts stay surrendered.

## What is NOT established (labels)

- Product level (port, calculated): the L4 divergence stands shown and
  unbound (port effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), C634); at L20 the port matches the retained
  native points (2800). No port change in r1 or r2.
- Native level (captured/admitted): seven retained level points and
  the C622 population counts (30 at L20, 20 at L4/L19) stand.
- Static/runtime level: sub-object at this+0x40 with its own vtable
  (2880/C635); no scanned static form installs it (2882); the offline
  table candidate 0x14092ed8 is refuted for this dispatch (2888); the
  live vtable address and every slot target remain unknown.
- PORT_ONLY: every r2 comparison was offline; no native session ran
  in r2.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C636 in both revisions: no calculator/combat scope, no combat consumer
and no Training behaviour is in this cycle, and nothing in r1 or r2
should be read as G4 progress or regression. The parked neighbours
stand as recorded (0x20 branch C630, Training cross-record stage
C629, tick tail C631).

Successor RE-C637/G3 (prepared in this dispatch, N=6, baseline/review
baseline 2890): deliver the staging orchestration and run the live
v0/v40 read through it in the same first start - scripted segments
with sleeps, the L20 save staged into Saves after GAME_WINDOW_READY,
picker clicks at the 2890 coordinates verified against live picker
frames, concurrent attach of the re-2885 observer via the re-2886
driver, same-hit count-30 control, v0/v40 normalised to RVAs plus
slot dwords, WM_CLOSE close and verified reset; harness fixes inside
the start. Then decompile-bind the named slots against the C621
container (slot 0x10 first), and fix the implicated `hero_card` site
only on a bound rule with L4/L20/L19 consumer acceptance. The refuted
0x14092ed8 table is not re-bound unless a live v40 RVA equals it. If
the live leg (including its one materially changed retry) binds
nothing, or no named slot appends, the fix is surrendered, review is
requested early on the proven boundary, and the gate parks - reopening
only on a writer named by other runtime evidence or a C622-observer
population writer-watch whose positive control fires during
population, never on another static setter-form census or
preparation/scoping-only cycle. Runtime scope derives afresh from
AGENTS.md and live STATE at begin; no launch cap or offline-only limit
is inherited as policy.

## Close rule applied (r2)

COMPLETED required the live read to name the sub-object vtable RVA,
the decompile legs to bind the appender and its comparison, and the
port consumer to reproduce the hand rule at the named points. None
occurred: no vtable RVA named, no appender bound, comparison operands
unbound, no port change. PARTIAL branch fires in every element except
its "after its bounded attempts" phrasing, corrected above: the live
attempt was never made, and the only route forward - the staging
orchestration - is beyond the planned read's harness. The gate parks
in C636 and reopens only as RE-C637's concrete orchestration outcome,
under the condition stated there.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the successor's live leg, which runs under standing
disposable-runtime authorization with focus/cleanup rules per
AGENTS.md.
