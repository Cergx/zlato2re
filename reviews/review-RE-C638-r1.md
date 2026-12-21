# Review RE-C638 r1 - six starts executed (2897-2902, all partial): the in-band picker click proves the route and a disclosed run outside the ledger captures the live owner vtable (0x140928c0, slot 0x10 = 0x14050dd0) and corrects the sub-object premise, but the decompile-bind leg was never attempted - revise_approach in-cycle to r2 with the decompile as its explicit first leg (cycle stays open, starts 2897-2902 preserved, N=4, review baseline 2903), closing honestly at the r2 review in every outcome

**Verdict: ACCEPT 2897-2902 as executed and recorded within their stated
scopes, and ACCEPT the disclosed outside-ledger capture 2903 as recorded
(not a counted start). Decide revise_approach: RE-C638 does NOT close at
this review. It stays open as r2
(`reviews/transitions/RE-C638-r1-to-r2.json`,
`cycle_remains_open:true`, no reporter, no closed-cycle activation) with
N=4 and review baseline 2903; cycle baseline 2896 and counted starts
2897-2902 (all partial) are preserved verbatim. Rejected alternative:
closing PARTIAL now and reopening the identical decompile-bind as a new
cycle. The r1 close rule's PARTIAL branch fires when the live read binds
no instance/vtable after its bounded attempts, no named slot appends, or
the comparison stays unbound with only a route beyond the cycle's legs
remaining - none of those has been established for the named slot,
because 0x14050dd0 has never been decompiled. No port change in r1.
G3 stays PARTIAL; G4 stays PARTIAL untouched - C638 never touches
calculator/combat scope (see G4 below). No user action required.**

## What is actually achieved (2897-2902, plus disclosed 2903)

- Iteration 2897 (partial, picker-route proof): the in-band row click
  at (175,230) inside the measured text band, followed by the load
  button, produced real frame changes (index 3: 2533 colors / ratio
  1.0 - load started; indices 4-5: 2793/2804), unlike the x=768
  attempts whose frames stayed byte-identical. The picker route is
  therefore proven. The observer still logged zero PUMP hits because
  the I steps landed during loading (settle 6 s) - the sheet was never
  open at attach. No v0/v40 captured.
  `evidence/rl5-c638-inband-click-proves-route-20261221.json`.
- Iteration 2898 (partial, launch focus): launch blocked by foreground
  ownership ("could not focus GX-Class HWND 13960666; foreground is
  HWND 131822"); no input was delivered and no game/DXWnd process was
  left. The sheet-timing fix remained untried.
  `evidence/rl5-c638-launch-focus-blocked-20261221.json`.
- Iteration 2899 (partial, orchestration bug): the launch delivered
  all seven steps (load 2533/1.0, three I presses with frame changes
  after loading), but `live_capture.py` raised a TypeError, so the
  observer never ran and `capture.out` stayed stale from 2897.
  Recorded as an orchestration bug, not a game result.
  `evidence/rl5-c638-orchestration-typeerror-20261221.json`.
- Iteration 2900 (partial, buffering): with launcher stdout redirected
  to a file, no GAME_WINDOW_READY was detected within 90 s; Python
  buffering under redirection was not separated from a launch failure.
  `evidence/rl5-c638-orchestration-buffering-20261221.json`.
- Iteration 2901 (partial, readiness line absent): even with `-u`, no
  readiness line reaches the redirected log, so the pid cannot be taken
  from that stream in this path.
  `evidence/rl5-c638-readiness-line-absent-20261221.json`.
- Iteration 2902 (partial, observer attached): the pid from the process
  list works (18208); the observer attached but logged ZERO PUMP hits
  and no MASKWATCH_BOUND (53 ARM, 27 MASKWATCH_DEFERRED) - the sheet
  was not open despite three I presses after loading. The orchestration
  now reaches the observer with the right pid; sheet-open was the
  remaining gap.
  `evidence/rl5-c638-observer-attached-no-pump-20261221.json`.
- Outside the ledger, disclosed (not counted, no finish possible under
  review_due): iteration 2903 ran with SPACE,SPACE (intro dismissal)
  plus I x4 and settle 15 s and captured 8979 PUMP hits. First record:
  ecx 66505496, v0 336144576, v40 336125280, count 20 (the staged L4
  save control, not an L20 count-30 control). Normalised: owner vtable
  0x140928c0, its slot 0x10 = 0x14050dd0 (slots 0x0-0x24 recorded), and
  [this+0x40] = 0x1408dd60, a string area - correcting 2880: there is
  no sub-object at this+0x40; FUN_14007e20 dispatches the owner's
  vtable slot 0x10 with this+0x40 as a plain argument, and the
  container triple is an inline member of the owner.
  `evidence/rl5-c638-vtable-captured-20261221.json`.

What is NOT achieved: the decompile-bind. 0x14050dd0 was not
decompiled, no slot target has been bound as the population appender or
excluded, the requirement/level comparison remains unbound, the 30->20
drop remains unexplained, and the conditional fix leg correctly never
ran. The L4 port divergence stands shown (C634: base equals native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2903 and its sole NEXT, LOOP, GLOBAL_PLAN, the r1 TASK_PLAN
(whole, incl. close rule), REPORTS 2897-2902, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C638 r1, review pending, reporting
null), the C637 review and the C636 r1 review / r1-to-r2 receipt and
disposition as format precedent, and `tools/re_workflow.py`
`verify_revision` requirements. All six r1 evidence records and the
disclosed 2903 record re-read against their disclosed scopes. Spot
checks by the reviewer: the first PUMP record in
`runs/re-2886/observer/hits.jsonl` (line 55) matches the 2903 evidence
fields exactly (ecx 66505496, v0 336144576, v40 336125280, count 20,
array 278263056); `runs/re-2900/live_capture.py` and
`runs/re-2885/ObservePump.exe` exist; `replay/hero_card.py` still
carries both `word + level // 4` sites (lines 185, 262) - port gameplay
unchanged, consistent with every report. Limits on verification: the
2903 string-area reading at 0x1408dd60 and the ten recorded owner slot
dwords are accepted as recorded in the evidence (the reviewer did not
re-read those module bytes in-session), and the 8979-hit tag census is
the evidence record's count, corroborated by the matched first record.
No Ghidra re-run by the reviewer: decompiling 0x14050dd0 is the r2 leg,
not this review. No tests, game or builds run by the reviewer; the
parent runs checks after the owners finish.

## Why r2 and not a PARTIAL close (fragmentation, honestly)

Stated plainly: r1 fragmented its live leg. The plan put the picker
proof and the live read (including harness/delivery fixes) inside the
first start and allowed one materially changed retry; execution instead
spent 2898-2902 on successive single harness layers - focus, a
TypeError, output buffering, an absent readiness line, sheet-not-open -
each fixing one layer but none bundling the discriminating sheet-open
attempt into the session that raised the question. That pattern is what
r2 forbids: the proven recipe (SPACE,SPACE to dismiss the intro, I x4,
settle 15 s, pid from the process list) is now named in the plan, and
harness fixes live inside the start that uses them.

But fragmentation of delivery is not a failed bind. Three facts decide
against closing: (1) the decisive decompile has never been attempted -
the slot was unnamed within the counted starts, and closing would
mislabel untried as refuted; (2) the route forward is a planned leg of
this same outcome, made concrete by 2903 - decompile the named owner
slot against the corrected inline-container control, with the premise
correction (no sub-object) retiring the setter-form census route rather
than extending it; (3) the cycle has exactly the starts the remaining
legs need: counted starts total 6 of the hard maximum 10, so r2 gets
N=4 (2904-2907) for decompile-bind, one conditional discriminator or
remaining-slot pass, conditional fix/acceptance, and contingency, and
the cycle then closes at the r2 review in every outcome. A close now
would only buy a new cycle ID for the identical next start and would
strand the corrected premise outside any cycle's accounting narrative.

## What is NOT established (labels)

- Product level (port, calculated): the L4 divergence stands shown and
  unbound (port effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), C634); at L20 the port matches the retained
  native points (2800). No port change in r1.
- Native level (captured/admitted): seven retained level points and
  the C622 population counts (30 at L20, 20 at L4/L19) stand. The 2903
  capture adds one live-instance identity (owner vtable RVA, slot 0x10
  target, count-20 L4 same-hit fields) outside the counted ledger; it
  is not an L20 count-30 control and supports no parity claim.
- Static/runtime level: 2880's sub-object premise is CORRECTED by 2903
  (container triple inline in the owner; [this+0x40] is a string area).
  The 2881-2882 setter-form scans and the 2888 refutation of
  0x14092ed8 stand only for their executed scopes and are not re-run.
  Whether 0x14050dd0 appends to the inline container, and where any
  requirement/level comparison lives, remains unknown until decompiled.
- PORT_ONLY: every r1 comparison was offline frame analysis; the one
  admitted runtime observation is the disclosed 2903 live-instance read.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C638: no calculator/combat scope, no combat consumer and no Training
behaviour is in this cycle, and nothing in r1 or r2 should be read as
G4 progress or regression. The parked neighbours stand as recorded
(0x20 branch C630, Training cross-record stage C629, tick tail C631).

Successor lead: RE-C638 closes at the r2 review in every outcome (the
hard maximum is then reached or the legs are done). The next cycle is
chosen at that close from the GLOBAL_PLAN ledger: on a bound appender
and rule, the consumer fix already landed in r2 and the lead is the
remaining G3 boundary the rule names; on an excluded slot set with
operands still unbound, the gate parks for real (reopening only on a
writer named by other runtime evidence or a population writer-watch
whose positive control fires during population) and the successor takes
a different milestone lead - it does not get another vtable-census or
preparation cycle.

## r2 shape (prepared in this dispatch)

- 2904 decompile-bind (first start, static): decompile 0x14050dd0 in
  srv_p3 (slot 0x10 of owner vtable 0x140928c0, called by FUN_14007e20
  with this+0x40 as a plain argument) against the corrected C621
  control (inline container fields at owner +0x44 base / +0x48 count /
  +0x4c mask, stride 0x14, relative to whichever base the decompile
  shows the target using). Record: appends or not, comparison operands
  and their writers, level/clock source; follow a named helper only
  inside that decompiled scope. Client.dll only on a named xref from a
  named candidate, reason recorded.
- 2905 conditional second bind / discriminator: if 2904 excluded
  0x14050dd0 in decompiled scope, decompile the remaining named owner
  slots the dispatch path names (0x0/0x4/0x8/0xc/0x14 of 0x140928c0
  first) under the same control; or, if 2904 bound an appender but
  left a material rival the retained points cannot separate, run ONE
  bounded native discriminator through the proven recipe (pid from the
  process list, SPACE,SPACE intro dismissal, I x4, settle 15 s, staged
  base slot1 L20, verified sheet-open frame, same-hit count-30 control
  and same vtable RVA). Runtime scope derives afresh from AGENTS.md and
  live STATE at begin; no launch cap is inherited as policy.
- 2906 conditional fix/acceptance (legs shift up if 2905 was not
  needed): only on a bound rule, hand-compute predictions at the
  retained points first; if the port mispredicts any point over the
  same produced rows, fix the implicated `hero_card.py` site only
  (`effect_source_mods`, and `_gated_worn_mods` only if the bound rule
  implicates the worn path; `_group_gated_worn_mods` untouched unless
  the bound rule proves the checks identical), pinned by a
  failing-then-passing consumer test at L4 (8, 8, 20, 13, 9, 7, 11),
  the L20 inclusion control, base slot1 unchanged, and L19
  (8, 12, 20, 14, 9, 9, 11) where the rule speaks. If the port already
  matches the bound rule everywhere, the acceptance pin is the result.
- 2907 contingency only (material-change retry of a recorded failed
  leg, or surrendered with early review on acceptance/boundary).
  N=4 is the full remaining ceiling (10 - 6 counted), not a shortened
  default. No preparation-only or scoping-only starts; no further
  static setter-form census.

Close rule (r2): at the r2 review the cycle closes honestly in every
outcome. COMPLETED only if the decompile legs bind the population
appender and its requirement/level comparison (or exclude every named
slot inside decompiled scope with the positive control named AND the
bound comparison nevertheless identified), and the port consumer
reproduces the hand rule at the named points with a fix only where a
shown divergence over the same produced rows required it. PARTIAL if no
named slot appends, operands stay unbound, or the only route forward is
a population writer-watch or other runtime evidence beyond these legs -
level dependence then stays a named boundary with the exclusion table
recorded, and the gate parks (reopening only per the Outcome paragraph).

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the r2 legs, which run under standing disposable-runtime
authorization with focus/cleanup rules per AGENTS.md.
