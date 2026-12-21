# Review RE-C637 r1 - six starts executed (2891-2896, all partial): the staging orchestration was delivered, runs and self-cleans, and the launcher gained the I key, but repeated live attempts never loaded the picker slot (the load click and ENTER are pixel-identical no-ops; row geometry is verified within 1 px and x=768, outside the measured text band, is the prime suspect), so v0/v40 were never captured and the observer's zero hits without a positive control stay inconclusive - close PARTIAL as the r1 plan pre-registered, successor RE-C638/G3 takes proven picker select/load mechanics (in-band click) plus the live read

**Verdict: ACCEPT 2891-2896 as executed and recorded within their stated
scopes. Decide close_partial: RE-C637 closes PARTIAL at revision 1
(`reviews/archive/RE-C637/closure.json`, status `partial`; transition
`reviews/transitions/RE-C637-to-RE-C638.json`). Six unique starts
2891-2896, all partial, no completed/failed/interrupted/unfinished start;
the remaining four ceiling starts are surrendered with the cycle, not
transferred. No port (gameplay) change; the one code change, the
launcher I-key tables in 2892, is harness tooling. The r1 plan
pre-registered that this review closes the cycle in every outcome, and
its PARTIAL branch fires in every element: the live read binds no
instance/vtable after its bounded attempts (and the one materially
changed retry), no slot was ever named so no decompile-bind ran, the
comparison operands stay unbound, and the only route forward is
picker-mechanics runtime evidence beyond the delivered orchestration.
Rejected alternative: an in-cycle r2 spending the four remaining
ceiling starts on the untried in-band click. The successor outcome is
genuinely replaced, not the same attempt renumbered: C637 assumed the
2890 recipe's select/load coordinates work in the interactive runtime,
and 2892-2896 proved they do not - so RE-C638's coherent outcome is a
frame-verified picker select/load route (the in-band click
discriminating the x=768 suspect) carrying the live read, the bind and
the conditional fix. G3 stays PARTIAL; G4 stays PARTIAL untouched -
C637 never touches calculator/combat scope. No user action required.**

## What is actually achieved (2891-2896)

- Iteration 2891 (partial, live attempt): the staging orchestration
  exists and runs end-to-end - `runs/re-2891/live_capture.py` launches
  via `tools/_native_menu_input.py`, waits for GAME_WINDOW_READY,
  stages the save, attaches `runs/re-2886/capture.py` concurrently and
  self-cleans in a finally taskkill of the launcher tree - but the
  launcher's step dialect rejected both `KEY:I` and a bare `I`
  (KeyError). No capture was made and no game was left running.
  `evidence/rl5-c637-live-attempt-step-dialect-20261221.json`.
- Iteration 2892 (partial, live retry): after adding I to the launcher
  VK/SCANCODE tables (VK 0x49, SCANCODE 0x17; py_compile passes), the
  launcher delivered all steps (GAME_WINDOW_READY, six actions, held-I
  included) and the observer attached to the right pid, but
  ObservePump exited 0 with ZERO PUMP hits. With no positive control
  (count-30) this is INCONCLUSIVE: timing miss, short held-I and
  picker-not-loading were not separated.
  `evidence/rl5-c637-live-retry-inconclusive-20261221.json`.
- Iteration 2893 (partial, diagnosis): the launcher manifest shows the
  frame after the load-button click (index 3) IDENTICAL to the row
  click (index 2) - distinct_colors 2018, content_ratio 0.823893 both -
  so the session never entered gameplay and the zero hits are a
  session-state effect, not attach timing. Fix candidates recorded:
  verify the row highlight, check the picker page, re-measure the load
  button. The conclusion rests on identical frame statistics; no image
  was inspected. `evidence/rl5-c637-live-run-diagnosis-20261221.json`.
- Iteration 2894 (partial, pixel confirmation): step-002 and step-003
  screenshots are BYTE-IDENTICAL (md5 e817ae2c...), so the load-button
  click (618,693) is a pixel-level no-op, while step-001 to step-002
  differs - the row click did change the picker. Recorded limits stand:
  this does not say whether the row was actually selected.
  `evidence/rl5-c637-load-click-noop-20261221.json`.
- Iteration 2895 (partial, ENTER attempt): switching the load step to
  ENTER changed nothing - frames after the row click stay identical
  (2018 colors, 0.823893) through ENTER and I - so neither the load
  button nor ENTER acts on the clicked row; the row selection itself
  is in doubt. The live picker frame is the same screen family as the
  retained C622 reference (mean abs diff 6.41, 78% of pixels within
  12), not an identical layout. Next ideas recorded: double-click the
  row, check a page switch, locate the rows in this runtime.
  `evidence/rl5-c637-enter-attempt-20261221.json`.
- Iteration 2896 (partial, geometry check): the bright-text profile
  (x 45..330) of the live picker frame gives row centers
  143/231/319/405/493/580 vs the picker-navigation skill's expected
  142/230/318/406/494/582 - within 1 px. Geometry is right and the
  y=230 click targeted row 2; the select/load mechanics fail, with the
  click x=768 (outside the measured text band) the prime suspect.
  Clicking inside the band at (175,230) is named as the next
  materially different attempt - untried, not refuted.
  `evidence/rl5-c637-row-geometry-check-20261221.json`.

What is NOT achieved: the v0/v40 VALUES. Across all six starts no
sheet-instance vtable RVA has been named, no slot target bound, no
decompile-bind ran, and the conditional fix leg correctly never ran.
The gate and the 30->20 population drop remain unbound; the L4 port
divergence stands shown (C634: base equals native (8, 8, 20, 13, 9, 7,
11), `effective_stats` applies worn rows (8, 10, 22, 14, 11, 9, 11)).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2896 and its sole NEXT, LOOP, GLOBAL_PLAN, the r1 TASK_PLAN
(whole, incl. close rule), REPORTS 2891-2896, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C637 r1, review pending, reporting
null) and `re_workflow.py status` (`review_pending`), the C636 r2
review and the C636 closure/transition as format precedent, and
`tools/re_workflow.py` `verify_transition` requirements. All six r1
evidence records re-read against their disclosed scopes. Spot checks
by the reviewer: `runs/re-2891/live_capture.py` exists with the
launch/stage/attach flow and the finally taskkill cleanup (its STEPS
line still carries the 2895 ENTER variant); `tools/_native_menu_input.py`
carries `"I": 0x49` (VK table, line 39) and `"I": 0x17` (SCANCODE
table, line 134), confirming 2892's tool change; `replay/hero_card.py`
still carries both `word + level // 4` sites (lines 185, 262) - port
gameplay unchanged, consistent with every report. Limits on
verification: the picker-navigation skill cited for the expected row
centers is not resolvable in the reviewer's session, and no picker
image was re-measured by the reviewer, so the 2896 centers and the
C622-frame similarity are accepted as recorded, not independently
recomputed; 2893's conclusion rests on frame statistics and 2894's
md5 identity, which are mutually corroborating as recorded. No Ghidra
re-run: no slot was ever named, so there was nothing to decompile.
No tests, game or builds run by the reviewer; the parent runs checks
after the owners finish.

## Why close PARTIAL now, and why a successor (fragmentation, honestly)

Stated plainly: r1 fragmented its live leg. The plan put the
orchestration and the live read (plus harness fixes) inside the first
start and allowed one materially changed retry; execution instead
spent 2891 on the step dialect, 2892 on the retry (inconclusive for
want of a control), then 2893-2896 on successive single-question
diagnostics - manifest statistics, an md5 pair, an ENTER session, a
geometry profile - each narrowing the failure but none bundling the
discriminating attempt into the session that raised the question.
That pattern is exactly what the successor forbids: discrimination
(fallbacks inside the session, selection verified before load) is
inside the first start, not a new start per question.

The narrowing is nonetheless real and cumulative, and it changes the
outcome honestly. Delivered: a working self-cleaning orchestration
(2891), the launcher I key (2892), proof the session never left the
picker (2893-2894), proof ENTER is also a no-op on the clicked row
(2895), and proof the row geometry is right within 1 px with x=768
outside the text band as the prime suspect (2896). Not delivered: a
loaded slot, a sheet frame in gameplay, one PUMP hit. The live read
was attempted - in 2891 (dialect-rejected), 2892 (delivered steps,
zero hits, no control) and 2895 (ENTER variant, zero hits) - unlike
C636, where it was never attempted at all; the plan's bounded attempts
including the retry are spent, and then some.

Closing PARTIAL is the pre-registered r1 outcome, and it is honest
without claiming the in-band click was refuted: it was never tried.
An in-cycle r2 was rejected for the reason the C636 r1 review gave in
the mirror case in reverse: there the decisive observation had never
been attempted, so revision preserved the cycle; here the cycle's
planned attempts were made and failed at a layer the plan assumed
settled (the 2890 select/load mechanics in the interactive runtime).
Continuing r2 would spend the cycle renaming that assumption per
missing edge. A fresh successor with the workflow-default N=6 carries
a replaced, concrete outcome - prove the picker select/load route
(frame-verified selection, then load) and run the live read through
it - which is a different deliverable from C637's orchestration
through the unproven recipe. The four surrendered ceiling starts stay
surrendered; the successor's budget is the ordinary new-interval
default, not transferred starts.

## What is NOT established (labels)

- Product level (port, calculated): the L4 divergence stands shown and
  unbound (port effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), C634); at L20 the port matches the retained
  native points (2800). No port change in r1; the only code change is
  the launcher I-key tables (2892, harness).
- Native level (captured/admitted): seven retained level points and
  the C622 population counts (30 at L20, 20 at L4/L19) stand. The r1
  live frames are picker screens only; no gameplay or sheet frame was
  captured in r1.
- Static/runtime level: sub-object at this+0x40 with its own vtable
  (2880/C635); no scanned static form installs it (2882); the offline
  table candidate 0x14092ed8 is refuted for this dispatch (2888); the
  live vtable address and every slot target remain unknown.
- PORT_ONLY: every r1 comparison was offline frame analysis; the r1
  sessions produced no admitted runtime observation of the sheet
  object (zero PUMP hits, no positive control = inconclusive, not a
  negative).

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C637: no calculator/combat scope, no combat consumer and no Training
behaviour is in this cycle, and nothing in r1 should be read as G4
progress or regression. The parked neighbours stand as recorded
(0x20 branch C630, Training cross-record stage C629, tick tail C631).

Successor RE-C638/G3 (prepared in this dispatch, N=6, baseline/review
baseline 2896): prove picker select/load mechanics and run the live
v0/v40 read through the proven route in the same first start - reuse
the re-2891 orchestration with the row click inside the measured text
band at (175,230), verify selection against the live picker frame
before the load click relies on it, fall back inside the same session
(ENTER, then double-click/page only as recorded in-session branches)
if selection or load still fails, attach the observer only after a
verified gameplay-entry frame so zero hits carry a positive-control
path, same-hit count-30 control, v0/v40 normalised to RVAs plus slot
dwords, WM_CLOSE close and verified reset; harness fixes inside the
start. Then decompile-bind the named slots against the C621 container
(slot 0x10 first), and fix the implicated `hero_card` site only on a
bound rule with L4/L20/L19 consumer acceptance. The refuted
0x14092ed8 table is not re-bound unless a live v40 RVA equals it. If
picker mechanics still fail after the bounded in-session fallbacks
and the one sequenced retry, or no named slot appends, the fix is
surrendered, review is requested early on the proven boundary, and
the gate parks - reopening only on a writer named by other runtime
evidence or a C622-observer population writer-watch whose positive
control fires during population, never on another static setter-form
census or preparation/scoping-only cycle. Runtime scope derives afresh
from AGENTS.md and live STATE at begin; no launch cap or offline-only
limit is inherited as policy.

## Close rule applied (r1)

COMPLETED required the live read to name the sub-object vtable RVA,
the decompile legs to bind the appender and its requirement/level
comparison (or exclude every named slot inside decompiled scope with
the positive control named AND the bound comparison nevertheless
identified), and the port consumer to reproduce the hand rule at the
named points. None occurred: no vtable RVA named (no PUMP hit at all),
no appender bound, comparison operands unbound, no port change. The
PARTIAL branch fires in every element: the live read bound no
instance/vtable after its bounded attempts including the retry, and
the only route forward - picker select/load mechanics in this
runtime - is the replaced successor outcome above. The gate parks in
C637, reopening only on the Outcome paragraph's conditions.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the successor's live leg, which runs under standing
disposable-runtime authorization with focus/cleanup rules per
AGENTS.md.
