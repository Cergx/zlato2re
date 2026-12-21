# Review RE-C640 r1 - six starts executed (2918-2923, all partial): the FUN_1404f980 requirement/level arm was not found in the arms read - its top guards are a flag-bit getter check, its stat comparisons are value scaling, and it also generates records; the manager predicate FUN_1400dec0 is a per-record time-window check, so the level-dependent exclusion is still unbound and no port change landed - the cycle stays open as r2 (revise_approach, sheet stat summation) with N=4, closing at the r2 review in every outcome

**Verdict: ACCEPT 2918-2923 as executed and recorded within their stated
scopes, with the qualifications below (2918-2921 read specific regions of
the 434-line FUN_1404f980 log, not a proof that no unread arm compares a
level; 2921's clock/phase reading of the (*DAT_14088e14)+0xc getter is
inferred from C622/C623, not re-proven; 2922's hour/minute packing is
inferred from nibble widths; 2923's census is an offline intersection of
retained census logs with no function decompiled). Decide
revise_approach: RE-C640 does NOT close; it stays open as r2 with N=4
(min(6, 10-6 counted starts), the full remaining ceiling), review
baseline 2923 (the factual STATE high-water), cycle baseline 2917
preserved, starts 2918-2923 preserved verbatim (all partial, no port
change), no reporter, no close. The outcome is unchanged (bind the
level-dependent exclusion, fix the implicated consumer only on a bound
rule); the target is corrected by r1: the gate is neither in the
FUN_1404f980 arms read nor in the FUN_1400dec0 predicate, so r2 takes
the named next leg - the sheet stat summation that consumes the
container records (the 85 triple-field functions filtered by a
stride-0x14 record loop writing a stat array). Closing now would park
that untried leg as a fresh cycle and waste the four remaining starts.
G3 stays PARTIAL; G4 stays PARTIAL untouched (no calculator/combat scope
in this cycle). No user action required.**

## What is actually achieved (2918-2923)

- Iteration 2918 (partial, FUN_1404f980 skeleton): body
  [1404f980, 1405063f]; the first switch is on the IDSPEC id (param_3):
  0/1/2 and 0x24-0x29 go to the common caseD_0 path, 0x1f clamps via
  +0x14fc, 0x47 clears the modifier count (param_2+0x14f4 = 0) and calls
  FUN_1400e020, 0x48 sets DAT_1407fb70+0x8c, 0x4a-0x4d are summons; after
  the switch a param_3[2]&0x80 early-out leads to a second switch.
  `evidence/rl5-c640-idspec-skeleton-20261221.json`.
- Iteration 2919 (partial, second-switch negative, bounded): local_c4 =
  *param_3 (the same IDSPEC id); the stat-reading comparisons (id 0x27
  with FUN_1400cb64 slot 3 > 0xe, id 0x26 with slot 2 > 0xe, gated by
  DAT_1407fc64+0x8c) multiply the computed value - damage/value scaling,
  not requirement checks (reviewer re-read of
  `runs/re-2918-ghidra-4f980.log` lines 355-363, confirming the multiply
  and the absence of a return/gate there).
- Iteration 2920 (partial, caseD_0 record generation): FUN_1404f980 also
  generates modifier records - local_c4 == 0 appends id 0x50 via
  FUN_1401792c(param_2, ...), local_c4 == 1 appends 0x50 with amount
  0x1b (reviewer re-read of the same log, lines 367-410, confirming the
  two FUN_1401792c appends). No requirement/level comparison appears in
  these arms. `evidence/rl5-c640-record-generation-20261221.json`.
- Iteration 2921 (partial, top guards read): the IDSPEC entry is
  param_3 = (id, value, flags, x, y); flags bits 2 and 4 gate on a
  getter at (*DAT_14088e14)+0xc compared with float constants, returning
  0 on mismatch (reviewer re-read of the same log, lines 89-111: entry
  layout local_c4/local_c0/local_bc and both flag-bit getter checks). The
  getter is the same DAT_14088e14 interface used as this_00 in the arms;
  its clock/phase semantics follow the C622/C633 bindings and are
  inferred, not re-proven here. No level operand is visible in the guard.
  `evidence/rl5-c640-top-guards-20261221.json`.
- Iteration 2922 (partial, predicate body read): FUN_1400dec0 compares
  packed nibbles of a record dword (>>8 & 0xf, & 0xf, >>0x18 & 0xf,
  >>0x10 & 0xf) against an hour value and this+0x30 (minute) - a
  per-record time-window check, not a level/requirement gate (reviewer
  re-read of `runs/re-2874-ghidra.log` lines 73-84, confirming the nibble
  comparisons against this+0x2c/this+0x30). So the modifier manager
  filters by time only; the level-dependent worn-effect exclusion must
  live downstream, in the sheet's stat summation.
  `evidence/rl5-c640-predicate-time-window-20261221.json`.
- Iteration 2923 (partial, sheet-summation census, bounded): 85
  functions in Server.dll reference all three container fields (+0x44,
  +0x48, +0x4c) in the retained census logs, so the triple reference
  alone does not identify the summation; the next filter is a
  stride-0x14 record loop adding amounts into a stat array. No function
  was decompiled in this step.
  `evidence/rl5-c640-summation-census-20261221.json`.

What is NOT achieved: no requirement/level arm was isolated in
FUN_1404f980 (the regions read are 2918-2921's named scopes; unread
regions of the body are not proven level-free, and r2 does not re-trace
them unless the summation names this resolver again); the per-record
required-level source is still unbound (no field reading the retained
brackets - worn 6 from [5,10], worn 76 from 19, backpack 297/381 from
20 - has been named); and the sheet stat summation itself is not
identified (the 85-function census is not discriminating). The exact
`_displayed_con` hand recomputation owed since 2909 still has not run,
because no candidate rule has survived to hand-compute against. The L4
port divergence stands shown and unbound (C634: base = native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)); `replay/hero_card.py` still carries both
`word + level // 4` sites (reviewer-confirmed at lines 185 and 262) -
port unchanged. Fragmentation note: r1's six starts each took one
region of a real chain (skeleton -> second switch -> record generation
-> top guards -> predicate -> census) and named the next hop honestly,
but the interval was spent reading the resolver the C639 review named
rather than reaching a comparison, so the planned source-bind and
conditional fix/discriminator legs again never ran. The successor
therefore starts at the named consumer (the summation) instead of
re-reading the resolver; the FUN_1404f980/FUN_1400dec0 legs run only if
the summation decompiles name them. No optimization is claimed or
needed: the demonstrated bottleneck was interval spent on caller/
resolver tracing instead of the named consumer decompile, which r2
removes structurally (first leg is the stride-0x14 summation filter).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2923 and its sole NEXT, LOOP, GLOBAL_PLAN, the r1 TASK_PLAN
(whole incl. close rule), REPORTS 2918-2923, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C640 r1, review pending), the C639 r2
review as predecessor, `tools/re_workflow.py` verify_revision
requirements, and all six r1 evidence records. Reviewer spot checks:
`runs/re-2918-ghidra-4f980.log` lines 89-111 (entry layout and both
flag-bit getter guards) and lines 355-410 (0x27/0x26 value scaling and
the two 0x50 record-generation appends via FUN_1401792c);
`runs/re-2874-ghidra.log` lines 73-84 (FUN_1400dec0 nibble comparisons
against this+0x2c/this+0x30); `replay/hero_card.py` lines 185 and 262
(both `word + level // 4` sites); archive copies of the r1 plan and
REPORTS verified byte-identical to the live files at archive time
(sha256 ea8055a4... and ea8440d1...). Limits: the reviewer did not
re-run Ghidra or the 2923 census (the retained logs were re-read; the
census is accepted for its named retained-log intersection scope); no
tests, game or builds run by the reviewer; the parent runs checks after
the owners finish.

## Labels

- Native/captured: ref 76's row present at L4 with count 20 (2907,
  carried from C638 r2); native sheet points L1/L4/L10/L15/L18/L19/L20
  and the flip brackets (76 from 19, 297/381 from 20, worn 6 from
  [5,10]) stand for their recorded scopes (C619/C634).
- Static: FUN_1404f980's read arms contain no hero-level comparison -
  skeleton/first switch (2918), second-switch value scaling (2919),
  caseD_0 record generation (2920), top flag-bit getter guards (2921) -
  for their decompiled scopes (reviewer-confirmed at the retained log
  above); FUN_1400dec0 is a per-record time-window check against
  this+0x2c/this+0x30, not a level gate (2922). The level-dependent
  exclusion site (sheet stat summation) and the per-record
  required-level source are UNKNOWN. The withdrawn 30->20 premise
  supports no claim.
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. No parity anywhere in r1.

## G4 and the r2 lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C640 in both revisions: no calculator/combat scope, no combat consumer
and no Training behaviour is in this cycle, and nothing here should be
read as G4 progress or regression. The parked neighbours stand as
recorded (0x20 status-record branch C630 - the source-record 0x20 skip
inside FUN_14050dd0 and the `| 0x400` flag OR in FUN_140549a0 are
different sites and do not reopen it; Training cross-record stage
C629; tick tail C631; trigger_11 C628; capacity branch C627, not mixed
into this divergence; product-level clock-gated template rows C633).

RE-C640 r2/G3 (prepared in this dispatch; cycle baseline 2917 preserved,
review baseline 2923, N=4 = min(6, 10-6 counted starts), first start
2924, review due after 2927 or earlier on acceptance/boundary, and the
r2 review closes the cycle in every outcome because the hard maximum of
10 is then reached): (1) filter the 85 triple-field functions by a
stride-0x14 record loop that adds amounts into a stat array and
decompile the plausible sheet cluster first; name the summation site,
its hero-level operand (field and writer) and any per-record
required-level operand it reads, hand-computing predictions at the
retained points (L1, L4, L10, L15, L18, L19, L20; worn 6 from [5,10],
worn 76 from 19, backpack 297/381 from 20) BEFORE any fit, using the
exact `_displayed_con` (candidate excluded) owed since 2909. Separate
present-but-excluded rows (76 at L4) from absent rows (e.g. 297 at L19)
using retained rows with the population named, never the count-30
figure. (2) Bind the required-level source the summation reads
(template field, IDSPEC/table entry field, or a record field): it binds
only if, compared directly against the hero level, it reproduces every
retained point over the same produced rows; the FUN_1404f980 and
FUN_14007fb0/FUN_1400dec0 legs run only if the summation decompiles name
them. (3) CONDITIONAL: only on a bound rule, fix the implicated
`hero_card.py` site (`effect_source_mods` and, only if the bound rule
implicates the worn path, `_gated_worn_mods`; `_group_gated_worn_mods`
untouched unless the checks are proven identical) with
failing-then-passing consumer acceptance at L4 (8, 8, 20, 13, 9, 7, 11),
L19 (8, 12, 20, 14, 9, 9, 11) where the rule speaks, the L20 inclusion
control, and base slot1 unchanged; only if a material rival survives the
static legs, one bounded native discriminator under standing
authorization derived afresh at begin. (4) Contingency only. No
preparation-only starts, no re-tracing of the 2914-2923 chains, no new
rival families, no formula fits.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block r2, which runs statically first under standing authorization.
