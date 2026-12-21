# Review RE-C636 r1 - four starts executed (2883-2886, all partial): the retained dumps lack the vtable fields and the extended observer/driver are built but the live session never ran, so the runtime read has had zero attempts - revise_approach in-cycle to r2 with the live session as its explicit first leg (cycle stays open, starts 2883-2886 preserved, N=4, review baseline 2886), closing honestly at the r2 review in every outcome

**Verdict: ACCEPT 2883-2886 as executed and recorded
within their stated scopes. Decide revise_approach:
RE-C636 does NOT close at this review. It stays open
as r2 (`reviews/transitions/RE-C636-r1-to-r2.json`,
`cycle_remains_open:true`, no reporter, no closed-cycle
activation) with N=4 and review baseline 2886; cycle
baseline 2882 and starts 2883-2886 (all partial) are
preserved verbatim. Rejected alternative: closing
PARTIAL now and reopening the identical live read as a
new cycle. The r1 close rule's PARTIAL branch fires
when "the runtime read binds no instance/vtable after
its bounded attempts" - that condition has not
occurred, because the bounded live attempt has not
been made at all (zero sessions). Preparation is not
an attempt, and recording it as one would rename the
same outcome per missing edge. No port change in r1.
G3 stays PARTIAL; G4 stays PARTIAL untouched - C636
never touches calculator/combat scope (see G4 below).
No user action required.**

## What is actually achieved (2883-2886)

- Iteration 2883 (partial, retained-data check): the
  C622 hit log `runs/re-2821/observer/hits.jsonl`
  (4832 PUMP records) carries ecx (the sheet object)
  and +0x2c/+0x30/+0x3c, count, array, mask and
  r0-r19 - but NOT [this] or [this+0x40]. The
  sub-object vtable therefore cannot be read from
  retained data; the plan's named fallback (one
  bounded disposable session extending the C622
  observer) is required. Positive control stands in
  the same log: count 30 at L20 vs 20 at L19.
  `evidence/rl5-c636-retained-dump-check-20261221.json`.
- Iteration 2884 (partial, preparation): 
  `runs/re-2884/ObservePump.cs` is the C622 pump
  source copied verbatim (original untouched) plus
  one edit at the PUMP dump emitting
  `"v0",U(obj),"v40",U(obj+0x40)` beside the existing
  fields (independently re-read at line 355).
  `evidence/rl5-c636-observer-extension-prepared-20261221.json`.
- Iteration 2885 (partial, preparation): the extended
  source builds cleanly - csc Framework v4.0.30319,
  `-platform:x86` (the `//platform` form is rejected
  through bash; absolute Windows paths required) -
  to `runs/re-2885/ObservePump.exe` (51.5K,
  independently listed). 
  `evidence/rl5-c636-observer-built-20261221.json`.
- Iteration 2886 (partial, preparation):
  `runs/re-2886/capture.py` is the C622 driver with
  exactly two substitutions (observer exe
  `runs/re-2885/ObservePump.exe`, output dir
  `runs/re-2886/observer`); the points file
  (14007fb0) and the `<pid> <seconds>` CLI are
  unchanged. No game was launched; the C622 launch
  recipe must be re-read before the live session.
  `evidence/rl5-c636-capture-driver-prepared-20261221.json`.

What is NOT achieved: the v0/v40 VALUES. No slot
target has been named, no decompile has run, the
gate and the 30->20 population drop remain unbound,
and the conditional fix leg correctly never ran.
Every r1 claim is bounded preparation plus one
negative retained-data check - accurate as recorded,
and none of it is the runtime read the cycle exists
to make.

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE
header through Iteration 2886 and its sole NEXT,
LOOP, GLOBAL_PLAN, the r1 TASK_PLAN (whole, incl.
close rule), REPORTS 2883-2886, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C636 r1, review
pending, reporting null) and `re_workflow.py status`
(`review_pending`), the C635 r2 review, the C635
r1-to-r2 revision receipt/disposition as format
precedent, and `tools/re_workflow.py`
`verify_revision` requirements. All four evidence
records re-read against their disclosed scopes.
Static spot checks by the reviewer: the observer
edit at `runs/re-2884/ObservePump.cs:355` emits
v0/v40 in the PUMP dump; `runs/re-2885/ObservePump.exe`
exists (51.5K); `replay/hero_card.py` still carries
the two `word + level // 4` sites (lines 185, 262) -
port unchanged, consistent with every r1 report.
Precedent for the live leg: the C622 session did
run this same manager-entry point with the sheet
open (4832 hits, clean detach), so the r2 session
is a changed-observer repeat of a proven delivery
route, not a first-of-kind gamble. No tests, game
or builds run by the reviewer; the parent runs
checks after the owners finish.

## Why r2 and not a PARTIAL close (fragmentation)

Stated plainly: r1 fragmented. The r1 plan put the
retained check, the fallback extension and the live
session inside its first leg; r1 spent four starts
on the check and three preparation steps (extend,
build, driver) and zero on the session itself. That
is the local-obstacle-as-iteration pattern this
workflow forbids, and r2 forbids it explicitly: the
live session (including re-reading the C622 recipe
and fixing local harness/delivery problems within
the start) is the first r2 start, and preparation
does not get its own starts again.

But fragmentation of preparation is not a failed
measurement. Three facts decide against closing:
(1) the decisive observation has never been
attempted - closing would mislabel untried as
refuted; (2) the route is proven in kind - C622
bound this instance at this point with this driver
shape, and the only changes since are one dump
field (builds) and two driver substitutions
(recorded diff); (3) authority is current - STATE
mode `USER_AWAY_RUNTIME_ALLOWED` and the standing
AGENTS.md authorization cover launching the
disposable runtime, attaching the observer and the
bounded sheet-open read, so the live leg needs no
new permission and no user action. A close now
would only buy a new cycle ID for the identical
next start. r2 therefore keeps the cycle, preserved
accounting and the hard maximum (10; at most 8 used
if r2 spends all four), and closes honestly at the
r2 review in every outcome - after the live attempt
has actually been made.

## What is NOT established (labels)

- Product level (port, calculated): the L4
  divergence stands shown and unbound (port
  effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), C634); at L20 the port
  matches the retained native points (2800). No port
  change in r1.
- Native level (captured/admitted): seven retained
  level points and the C622 population counts (30 at
  L20, 20 at L4/L19) stand.
- Static/runtime level: sub-object at this+0x40 with
  its own vtable (2880/C635); no scanned static form
  installs it (2882); the vtable address and every
  slot target remain unknown. r1 adds only that the
  retained dumps do not contain the two dwords.
- PORT_ONLY: every r1 comparison was offline; no
  native session ran in r1.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains
PARTIAL and untouched by C636 in both revisions:
no calculator/combat scope, no combat consumer and
no Training behaviour is in this cycle, and nothing
in r1 or r2 should be read as G4 progress or
regression. The parked neighbours stand as recorded
(0x20 branch C630, Training cross-record stage
C629, tick tail C631).

Successor lead: immediately, start 2887 - the live
v0/v40 capture with the built observer and prepared
driver (re-read the C622 launch recipe first, within
the same start). After C636 closes at the r2 review
(in every outcome), the next cycle is chosen at that
close from the GLOBAL_PLAN ledger: on a bound
vtable/appender the lead is the consumer fix the
bound rule implicates; on an unbound live read the
gate parks for real (reopening only on a writer
named by other runtime evidence or a population
writer-watch whose positive control fires during
population) and the successor takes a different
milestone lead - it does not get another
preparation or vtable-census cycle.

## r2 shape (prepared in this dispatch)

- 2887 live session: re-read the C622 launch recipe
  within the start; disposable work runtime, load
  base slot1 (L20), open sheet, attach
  `runs/re-2886/capture.py` with the re-2885 exe;
  same-hit positive control (count 30, +0x44/+0x48/
  +0x4c sane); record v0/v40 raw and normalised to
  module RVAs (Server.dll base from the session
  modules) plus slot dwords 0x0-0x14 as RVAs or the
  resolved table RVA; clean detach, verified reset.
  Local harness/delivery fixes are inside this
  start. Runtime scope derives afresh from AGENTS.md
  and live STATE at begin.
- 2888 decompile-bind (or, if 2887 bound no vtable,
  the one contingency live retry with a materially
  changed method): named slots in srv_p3, slot 0x10
  first, against the C621 container control;
  appends/not per candidate, comparison operands and
  writers, level source. Client.dll only on a named
  xref from a named candidate.
- 2889 conditional fix/acceptance (legs shift by the
  contingency rule in the plan): only on a bound
  rule, hand-compute predictions at the retained
  points, fix the implicated `hero_card.py` site
  only, pinned by a failing-then-passing consumer
  test at L4/L20/L19 as the bound rule speaks.
- 2890 contingency on the success path (L4
  confirmation read or a material-change retry of a
  failed leg), else surrendered with early review
  on acceptance/boundary. N=4 shortened from
  min(6, 10-4)=6 for this shape and the gate's
  history (C619-C635 plus r1's four preparation
  starts). No further preparation-only starts.

Close rule (r2): at the r2 review the cycle closes
honestly in every outcome. COMPLETED only if the
live read names the sub-object vtable RVA, the
decompile legs bind the appender and its
requirement/level comparison (or exclude every
named slot in decompiled scope with the positive
control named AND the bound comparison nevertheless
identified), and the port consumer reproduces the
hand rule at the named points with a fix only where
a shown divergence over the same produced rows
required it. PARTIAL if the live read binds nothing
after its bounded attempts, no named slot appends,
operands stay unbound, or the only route forward is
beyond the planned read - then the gate parks under
the reopening condition above.

## User assistance

None required. `UA-C023-ATTACH` remains deferred
and optional; it does not block the r2 live leg,
which runs under standing disposable-runtime
authorization with focus/cleanup rules per AGENTS.md.
