# Review RE-C639 r2 - four starts executed (2914-2917, all partial): the appender is a gate-less copy/merge from a registry object's list, and the accept/reject decision for that list is FUN_1404f980's return inside FUN_140549a0's table loop - but the specific IDSPEC arm with the requirement/level comparison is not isolated, the per-record required-level source is still unbound, and no port change landed, so the cycle closes PARTIAL at the hard maximum (10 counted starts) with successor RE-C640/G3 taking the FUN_1404f980 arm isolation (and the conditional fix only on a bound rule)

**Verdict: ACCEPT 2914-2917 as executed and recorded within their stated
scopes, with the qualifications below (2914's retained-log scope and the
unexecuted FUN_14007fb0/FUN_1400dec0 leg, 2915's inferred registry-object
type, 2916's store-filtered census scope, 2917's other-caller scopes).
Decide close_partial: RE-C639 closes PARTIAL at revision 2 (10 unique
counted starts: 2908-2913 r1 + 2914-2917 r2, all partial; no completed,
failed, interrupted or unfinished starts). The r2 plan pre-registered
this review as the close in every outcome, the hard maximum is now
reached, and the close rule's PARTIAL branch fires: the downstream
comparison and its per-record level source remain unbound and no port
change landed. No in-cycle extension is available (`counted_iterations
< 10` fails); a rename would escape the ceiling. G3 stays PARTIAL; G4
stays PARTIAL untouched (no calculator/combat scope in this cycle). No
user action required.**

## What is actually achieved (2914-2917)

- Iteration 2914 (partial, appender characterized from the retained
  decompile): FUN_14050dd0 is a copy/merge - it requires a non-null
  source object with flags bit 2 at +0x14, iterates that object's
  records at +0x110c with count +0x14f4 (stride 0x14), skips records
  whose flag 0x20 is set, finds a free destination slot via the
  param_1+0xc bitmap (growing through FUN_14058654), and writes each
  kept record into param_1+4. No level comparison is inside the
  appender. Qualification: the method is a re-read of the retained
  `runs/re-2904-ghidra.log`, not the fresh srv_p3 characterization the
  r2 first leg asked for, and the leg's second half (the
  FUN_14007fb0/FUN_1400dec0 operands and writers) never ran in r2 -
  the trace instead followed the source-list builder, which is where
  the next three starts went. The exact `_displayed_con`
  recomputation owed by 2909 also never ran.
  `evidence/rl5-c639-appender-characterized-20261221.json`.
- Iteration 2915 (partial, source object identified): the container
  is the second argument param_1; `this` only supplies the index
  this+0x14, validated against the registry DAT_14088dc4 (count
  +0x256c, bitmap +0x2568, table +0x2564), and the source object is
  table[index] - the appender merges that object's modifier list
  (+0x110c, count +0x14f4, flags +0x14 bit 2) into the sheet
  container. Qualification recorded in the evidence: the object's
  type (person/actor) is inferred from the registry's known role,
  not re-proven in this start.
  `evidence/rl5-c639-source-object-20261221.json`.
- Iteration 2916 (partial, count writers censused): +0x14f4 has 22
  references with stores in 7 functions (FUN_14018848 x2,
  FUN_1404f980, FUN_1401d8bc, FUN_14018f7c, FUN_1401798c,
  FUN_1401792c, FUN_1401757c). FUN_1401792c (body
  [1401792c, 14017988]) is a plain bounded appender - it increments
  the count only when count < 0x32 and count < capacity (+0x14f8) and
  copies five dwords at stride 0x14 into +0x110c - with no
  requirement/level comparison in its body (reviewer re-read of
  `runs/re-2916-ghidra-1792c.log`, confirming the guard and the
  absence of any comparison), so the filter is in its caller.
  Scope is the store-filtered FindDispRefs census named in the
  evidence. `evidence/rl5-c639-count-writers-20261221.json`.
- Iteration 2917 (partial, filter chain located): FUN_1401792c's
  main caller FUN_140549a0 (body [140549a0, 14054ee0], 7 call sites)
  iterates a table at param_1+0x4cc4 (count +0x4cc8, stride 0x18),
  builds a stack record from each entry (entry dword 0 as the id,
  entry dword at +0x14 ORed with 0x400 as flags, a rounded
  base + per-unit * FUN_14009ebc(...) value at +4, and for ids
  0x4a-0x4d a further computed argument), resolves each entry with
  FUN_1404f980, and appends through FUN_1401792c only when its
  return is 0 (reviewer re-read of `runs/re-2917-ghidra-549a0.log`
  lines 140-185, confirming the loop, the `iVar6 == 0` gate and the
  append call). So the accept/reject gate for this chain is
  FUN_1404f980's return - the IDSPEC resolver - not either appender.
  Qualification: FUN_1401792c has other callers (FUN_1404f980 itself
  x3, FUN_14055c58 x2, FUN_14057cf0 x1, self x1), so this binds the
  FUN_140549a0 chain only; entry-field semantics beyond the decompile
  read (which field is the required level, if any) are not bound.
  `evidence/rl5-c639-filter-chain-20261221.json`.

What is NOT achieved: the specific FUN_1404f980 arm that compares a
requirement/level against the hero and returns non-zero is not
isolated; the per-record required-level source is unidentified (no
field or table reading 19 for ref 76, 20 for 297/381 and <=5 for worn
6 has been named); the FUN_14007fb0/FUN_1400dec0 operand/writer leg
and the exact `_displayed_con` recomputation never ran; and the
conditional discriminator and fix legs correctly never ran, because
their precondition (a bound rule) was never met. The L4 port
divergence stands shown and unbound (C634: base = native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)); `replay/hero_card.py` still carries both
`word + level // 4` sites (reviewer-confirmed at lines 185 and 262)
- port unchanged. Fragmentation note: r2's four starts each took one
hop of a real chain (appender -> source object -> count writers ->
caller filter) and named the next hop honestly, but the interval was
spent tracing callers rather than reaching the comparison, so the
planned bind legs (downstream operands, level source, fix) were
again not executed. The successor therefore starts at the named gate
function itself instead of re-tracing the chain. No optimization is
claimed or needed: the demonstrated bottleneck was interval spent on
caller tracing instead of the named decompile, which the successor
removes structurally (first leg is the FUN_1404f980 decompile).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2917 and its sole NEXT, LOOP, GLOBAL_PLAN, the r2 TASK_PLAN
(whole incl. close rule), REPORTS 2908-2917, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C639 r2, review pending), the C639
r1 review and its r1-to-r2 receipt/disposition as format precedent,
`tools/re_workflow.py` verify_transition requirements, and all four
r2 evidence records. Reviewer spot checks: `runs/re-2916-ghidra-1792c.log`
in full (bounded gate-less appender body); `runs/re-2917-ghidra-549a0.log`
lines 140-185 (table loop, FUN_1404f980 call, `iVar6 == 0` append gate);
`replay/hero_card.py` lines 160-270 (both `word + level // 4` sites at
185/262, `_group_gated_worn_mods` untouched scope); archive copies of
the r2 plan and REPORTS verified byte-identical to the live files at
archive time (sha256 60f8a40a... and 976f2b6d...). Limits: the reviewer
did not re-run Ghidra or the 2916 census (the retained decompile logs
were re-read; the census is accepted for its named FindDispRefs scope);
no tests, game or builds run by the reviewer; the parent runs checks
after the owners finish.

## Labels

- Native/captured: ref 76's row present at L4 with count 20 (2907,
  carried from C638 r2); native sheet points L1/L4/L10/L15/L18/L19/L20
  and the flip brackets (76 from 19, 297/381 from 20, worn 6 from
  [5,10]) stand for their recorded scopes (C619/C634).
- Static: FUN_14050dd0 is a gate-less copy/merge from the registry
  object's +0x110c list into the param_1 container; FUN_1401792c is a
  gate-less bounded appender into +0x110c; FUN_140549a0 appends only
  on FUN_1404f980 returning 0 - all for their decompiled scopes
  (reviewer-confirmed at the two retained logs above). The
  FUN_1404f980 accept/reject arm for the hero requirement/level is
  UNKNOWN. The withdrawn 30->20 premise supports no claim.
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. No parity anywhere in r2.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C639 in both revisions: no calculator/combat scope, no combat consumer
and no Training behaviour is in this cycle, and nothing here should be
read as G4 progress or regression. The parked neighbours stand as
recorded (0x20 status-record branch C630 - the source-record 0x20 skip
inside FUN_14050dd0 and the `| 0x400` flag OR in FUN_140549a0 are
different sites and do not reopen it; Training cross-record stage
C629; tick tail C631; trigger_11 C628; capacity branch C627, not mixed
into this divergence; product-level clock-gated template rows C633).

Successor RE-C640/G3 (prepared in this dispatch; baseline/review
baseline 2917, N=6, workflow default min(6, 10-0), first start 2918):
isolate the FUN_1404f980 arm. (1) Fresh srv_p3 decompile of
FUN_1404f980: map its arms by the entry id / IDSPEC shape the
FUN_140549a0 loop passes, and find the arm(s) that return non-zero on
a requirement/level mismatch for the entries that resolve the worn /
backpack refs - with the hero-level operand and the per-record
required-level operand both named, and the other FUN_1401792c callers
(FUN_1404f980's own append sites, FUN_14055c58, FUN_14057cf0)
separated by scope so no claim exceeds the FUN_140549a0 chain.
Hand-compute predictions at the retained points (L1, L4, L10, L15,
L18, L19, L20; worn 6 from [5,10], worn 76 from 19, backpack 297/381
from 20) BEFORE any fit, using the exact `_displayed_con` owed since
2909. (2) Bind the required-level source the arm reads (template
field, IDSPEC entry field, or the FUN_140549a0 table entry's per-level
field): it binds only if it reads 19 for ref 76, 20 for 297/381 and
<=5 for worn 6 AND, compared directly against the hero level,
reproduces every retained point over the same produced rows; the
FUN_14007fb0/FUN_1400dec0 operand leg runs only if the decompiles
name that manager/predicate as the consumer the arm feeds.
(3) CONDITIONAL: only on a bound rule, fix the implicated
`hero_card.py` site (`effect_source_mods` and, only if the bound rule
implicates the worn path, `_gated_worn_mods`;
`_group_gated_worn_mods` untouched unless the checks are proven
identical) with failing-then-passing consumer acceptance at L4
(8, 8, 20, 13, 9, 7, 11), L19 (8, 12, 20, 14, 9, 9, 11) where the rule
speaks, the L20 inclusion control, and base slot1 unchanged; only if
a material rival survives the static legs, one bounded native
discriminator under standing authorization derived afresh at begin.
(4) Contingency only. No preparation-only starts, no re-tracing of the
2914-2917 chain, no new rival families, no formula fits.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the successor, which runs statically first under standing
authorization.
