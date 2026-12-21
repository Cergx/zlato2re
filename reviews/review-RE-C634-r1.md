# Review RE-C634 r1 - four starts executed (2870-2873): the level-scaled and single-threshold rivals and the clock reading are REFUTED, the L4 port divergence is SHOWN, and the manager FUN_14007fb0 is EXCLUDED as the sheet-effect gate site (no level argument, only four calls), so the gate sits at list population - revise_approach to RE-C634 r2 in-cycle (4 of 10 cycle starts consumed, starts preserved)

**Verdict: ACCEPT 2870-2873 as executed and recorded within
their stated scopes; the r1 outcome is NOT met (no bound
application rule, no consumer fix or acceptance pin), and
RE-C634 does not close at this review. Decide
revise_approach: RE-C634 stays open as r2 with N=3
(shortened from the workflow default min(6, 10-4)=6 for
the concrete remaining shape: one static appender-bind
start on two named candidates, one conditional start -
native discriminant only if the static leg leaves named
rivals undiscriminated, otherwise surrendered to the fix
leg - and one conditional defect-fix/acceptance start),
review baseline 2873 (the factual STATE high-water),
cycle baseline 2869 preserved, starts 2870-2873 preserved
verbatim, no reporter and no cycle close. Early review
on acceptance (after 2876 at the latest) or on a
proven boundary; at the r2 review RE-C634 closes
honestly in every outcome with the remaining ceiling
surrendered. G4 stays PARTIAL; G3 stays PARTIAL. No user
action required.**

This is the end-of-interval review the r1 plan
pre-registers ("in any case after the fourth start
above 2869 (2873)"). The r1 plan's close rule says the
cycle closes at this review; this review supersedes
that line for the reasons recorded under "Cycle
disposition" - the outcome is neither achieved nor
replaced, the missing edge is now specific, and closing
here would only rename the same outcome into a
successor with reset accounting.

## What is actually achieved (r1 interval, four starts)

- Iteration 2870 (partial, offline; start recorded late,
  disclosed in place): rejoin of the retained level
  points. Worn ref 6 applies from a low level (bracket
  [5,10], excluded at L4, present from L10), worn ref 76
  (header 15, con words 13/3) only from level 19,
  backpack ref 297 from level 20 (ref 381 excluded at
  L4 with 297 and in the L20 inclusion set).
  `evidence/rl5-c634-rejoin-table-20261221.json`.
- Iteration 2871 (partial, offline): clock rival
  REFUTED for the sheet-effect gate - all seven retained
  level saves (L1/L4/L10/L15/L18/L19 crafted saves plus
  the multi-fail source) carry the identical BT_INFO
  clock 1125-09-11 21:14 (`load_world` +
  `load_info_clock`), so the phase operands
  (+0x2c/+0x30) cannot explain ref 76 applying from
  level 19 and 297/381 from 20.
  `evidence/rl5-c634-clock-constant-20261221.json`.
- Iteration 2872 (partial, offline): shown divergence
  at L4 - `hero_card` on
  `runs/re-2801-crafted-level4.sav` returns base stats
  (8, 8, 20, 13, 9, 7, 11), exactly the native sheet
  tuple, while `effective_stats` applies worn rows
  (8, 10, 22, 14, 11, 9, 11). The port's sheet-effect
  gate (`effect_source_mods`, `word + level // 4`) is
  the refuted level-scaled rival, so the conditional-fix
  leg is triggered but the replacement rule is unbound.
  `evidence/rl5-c634-port-vs-native-l4-20261221.json`.
- Iteration 2873 (partial, static): FUN_14007fb0
  (srv_p3 headless decompile, body
  [14007fb0, 1400888a]) iterates its container (dword
  fields [0x11] base, [0x12] count, [0x13] byte table -
  byte offsets 0x44/0x48/0x4c, the C621 container) and
  gates each record by `FUN_1400dec0(manager, record)`
  with NO level argument; the whole function makes only
  four calls (FUN_1404c048 x2, FUN_1406aa40,
  FUN_1400dec0, plus self-recursion), so the
  requirement-word comparison is not inside it.
  `evidence/rl5-c634-manager-static-20261221.json`.

Rival accounting after r1: level-scaled word
(`word + level // 4`) REFUTED at the L4 point (word+1
satisfies the arithmetic yet every tested row is
excluded); single per-record word threshold REFUTED
(word+5 fits the backpack points, not ref 76 with words
13/3 against a level-19 threshold); clock/phase
operand reading REFUTED for the sheet-effect gate
(constant clock, level-tracking application; the
FUN_1400dec0 clock operands still stand for runtime
status records per C633); worn-vs-backpack split
SURVIVES as a description (worn 6 from [5,10], worn 76
from 19, backpack 297/381 from 20), not as a bound
rule; manager-aggregation site EXCLUDED by 2873.

## Independent check performed

Workflow status (RE-C634 r1, review pending on the
four-start interval, reporting null), REPORTS
2870-2873 (four starts, four partial reports, accounting
consistent), the r1 plan, STATE through Iteration 2873
(Current NEXT: C634 r1, N=4, baseline/review baseline
2869), and all four evidence records re-read. Static
reads by the reviewer: `replay/hero_card.py` - the two
`word + level // 4` sites are `_gated_worn_mods`
(load-time clothing con gate, headers 12/14 only) and
`effect_source_mods` (the backpack sheet-effect input,
lines 229-267), and `_group_gated_worn_mods` (line 270+)
is a DIFFERENT measured gate (group relocation, explicit
template requirement) that this divergence must not
conflate with effect application; the C621 container
evidence (sheet +0x44 array / +0x48 count / +0x4c mask,
stride 0x14, and the unexamined candidate FUN_140017e0
with three write-shaped `MOV [EDX+0x44],EAX` hits); the
C622 runtime captures (record count 30 at L20 vs 20 at
L4/L19 with exactly the gated rows missing - ref 6 and
76 rows present at L19, ref 297 absent - so the
thresholds are reproduced at list POPULATION, appender
unlocated); and the C623 writer-watch negative (no
write to +0x48 in the sheet window, so population is at
load or outside the attach window). Cross-check: the
2873 container dword indices [0x11]/[0x12]/[0x13] are
exactly the C621 byte offsets 0x44/0x48/0x4c, so the
manager leg and the container leg describe the same
list. No tests, game or builds run by the reviewer;
the parent runs checks after the owners finish.

## Corrections and fragmentation assessment

- No executed claim is corrected this interval; the
  2870 late-start disclosure stands in place. 2872's
  "fix leg triggered" is accepted only as a divergence
  statement: the implicated gate arithmetic is refuted,
  but no replacement rule is bound, so no fix is
  justified yet and none landed.
- Fragmentation is the risk to name honestly: this
  rule resisted the C619/C620 field hunts, the
  C621/C622 appender and operand routes (vtable route
  negative, writer-watch window negative), and C623's
  timing route, before C634 spent four starts reaching
  eliminations. The eliminations are real progress -
  three rival families and one site are now excluded
  with named evidence, and the population seat is the
  only structural location left standing - but they are
  not a bind. r2 therefore authorizes no open-ended
  hunt: two named static candidates with positive
  controls, at most one pre-registered native
  discriminant, then fix-or-close. If r2 binds nothing,
  the cycle closes PARTIAL at the r2 review and this
  gate is not re-opened without a genuinely new static
  lead (a named function or writer), exactly as the
  C633 parked branches were closed rather than extended.

## Cycle disposition

RE-C634 does not close at this review. The r1 plan
revision and the pre-revision reports (2870-2873) are
archived verbatim under `reviews/archive/RE-C634/`
before any live-file edit, with a revision record
declaring `cycle_closed:false`; REPORTS is not reset -
only its header metadata advances to revision 2 (review
baseline 2873, N=3), preserving every start and report.
Default applies this with `revise`, never `activate`;
no reporter runs for a superseded revision. This
supersedes the r1 plan's "closes honestly at the r1
review" line: that line assumed the r1 legs would
either bind the rule or prove the boundary, and they
instead excluded the named rivals and the named site
while leaving one specific unchecked candidate
(FUN_140017e0, C621) and one specific unchecked census
(sheet-anchored load-time writers of +0x44/+0x48, C623)
standing. Preserving the consumed starts in-cycle is
the honest accounting for that state; renaming the
same outcome into a successor would reset the count
without changing the work.

## What is NOT established (labels)

- Product level (port, calculated): at L4 the port
  applies worn rows the native sheet excludes
  (effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11)); at L20 the port matches the
  retained native points (2800). No port change landed
  in r1.
- Native level (captured/admitted sheets): the seven
  retained level points stand as captured evidence;
  the thresholds (6 from [5,10], 76 from 19, 297/381
  from 20) are reproduced in the runtime record-list
  population (C622), not only on the sheets.
- Static level: the manager FUN_14007fb0 aggregates
  records through FUN_1400dec0 with no level or stat
  comparison (2873); the appender/population step and
  every operand writer for the sheet-effect comparison
  remain unbound.
- PORT_ONLY: every r1 comparison is offline PORT_ONLY
  sharing the retained native sheet points; no native
  session ran in r1.

## Next coherent outcome (RE-C634 r2/G3, N=3, baseline 2869 preserved, review baseline 2873)

Bind the population step: identify the appender that
fills the sheet record list (+0x44/+0x48/+0x4c, stride
0x14) and the requirement/level comparison it applies
per record - or prove the two named candidates below
excluded within their stated scopes - then, only on a
bound rule, fix the implicated consumer site with
acceptance at named level points. Early review on
acceptance or on the proven boundary; at the r2 review
RE-C634 closes honestly in every outcome (7 of 10
cycle starts if all three are spent; the remaining
ceiling surrendered, never transferred).

1. **Static appender bind (first start, 2874).** Two
   named candidates only, each with the C621 container
   as positive control (base +0x44, count +0x48, mask
   +0x4c, stride 0x14, record[0] = modifier id):
   (a) FUN_140017e0, the C621 generic-container-helper
   candidate with three write-shaped
   `MOV [EDX+0x44],EAX` hits - decompile it and its
   callers: does it append stride-0x14 records,
   increment +0x48, set +0x4c bits, and where (if
   anywhere) does it compare a requirement word
   against a displayed stat or a level?
   (b) Sheet-class-anchored writers of +0x44/+0x48
   outside the manager - a write-shaped census anchored
   to the sheet object (the generic 0x44 displacement
   has 371 Server.dll references and is not by itself
   a census), following the load-time population path
   the C623 window negative implies; the BT_HERO
   loader path (FUN_1403210c / FUN_140588c8, C616) is
   followed only if a caller demonstrably feeds the
   sheet list. Module scope is the srv_p3 Server.dll
   project as in 2873; Client.dll is entered only on
   a named xref from (a) or (b), with the reason
   recorded. Record per candidate: appends or not,
   comparison operands and their writers, level source
   if any. An exclusion is claimed only inside the
   decompiled/censused scope with its positive control
   named - never as global absence. Reuse the
   C621/C622 bindings; do not re-derive them.
2. **Conditional discriminant (2875, only if needed).**
   If the bound rule follows from leg 1, this start is
   surrendered to leg 3 - do not spend it inventing a
   session. If leg 1 leaves exactly two named rivals
   undiscriminated (state them from the leg-1 result,
   e.g. the worn/backpack split travelling with the
   group vs a per-record hidden level field travelling
   with the record), run ONE native discriminant at a
   single pre-registered point that separates them -
   the standing candidates are a group-move at fixed
   level and clock (the crafted saves already share
   the 21:14 clock, 2871) or a level-fixed displayed-
   stat variation - under standing authorization
   derived afresh from AGENTS.md and the live STATE
   mode at `begin`, in `runtime/disposable/work` only,
   with per-rival expected sheet values (and record-list
   membership where readable) registered before the
   load, the frame/save evidence retained, and the
   tree reset with baseline hashes verified after. If
   no feasible point separates the survivors, record
   the exact blocker and finish on the boundary branch
   of the close rule - do not spend starts searching
   for one.
3. **Defect fix / acceptance (2876, or 2875 if leg 2 is
   surrendered).** Only on a bound rule: if it shows
   the port mispredicting any retained (or newly
   measured) point over the same produced rows, fix
   the implicated site only - the sheet-effect gate in
   `hero_card.py` (`effect_source_mods` and, only if
   the bound rule implicates the worn path,
   `_gated_worn_mods`; the separate measured group
   gate `_group_gated_worn_mods` is untouched unless
   the bound rule proves the checks identical) - pinned
   by a failing-then-passing consumer test asserting
   the native tuples at the L4 exclusion point
   (8, 8, 20, 13, 9, 7, 11) and the L20 inclusion
   control, with the base slot1 sheet unchanged and
   the L19 point (8, 12, 20, 14, 9, 9, 11) asserted
   where the bound rule speaks to it. Hand computation
   from the bound rule is the basis; port output is
   the cross-check. If the port already matches the
   bound rule at every point, no product change lands
   and the acceptance pin is the result. No formula
   fits against unrefuted rivals, no gate widening, no
   other site changes; the capacity branch is
   untouched. If no rule is bound after legs 1-2, this
   start is not spent inventing one: request review on
   the boundary with the leg-1 exclusion table.

## Close rule

COMPLETED only if the worn-row application rule at the
divergent low-level points is bound (static appender
bind or the one native discriminant) and the port
consumer reproduces the hand rule at named level
points (L4 exclusion, L20 inclusion control, base
sheet unchanged), with a product fix at the implicated
site only if a shown divergence over the same produced
rows required it. PARTIAL if legs 1-2 bind no candidate
(level dependence stays a named boundary with both
leg exclusions and any discriminant blocker recorded),
if the only route to a witness is direct seeding
bypassing every producer, or if a needed native
discriminant is not feasible under standing
authorization and no static leg separates the rivals.
No further gate hunt beyond the two named candidates
and the one discriminant, no invented records, no
formula fits, capacity branch not mixed in. At the r2
review the cycle closes honestly in every outcome.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the leg evidence. Offline legs are deterministic
PORT_ONLY sharing the retained native sheet points;
any native discriminant claims only its named point.
Limits carried stand: relocation trigger-time stays a
named boundary (C617 stop rule - effect application is
not relocation timing); exemplar-based class model
(classes 9/15/17 and header 8 beyond 918 unmeasured);
dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level
clock-gated template rows stay PARKED per C633; the
0x20 branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the
tick tail stays parked after C631; trigger_11 stays
PARKED per C628. G3 remains PARTIAL after this cycle
in every outcome; G4 remains PARTIAL (connected
progression and ending stay open - nothing in r1/r2
touches calculator/combat scope, so G4 keeps its
PARTIAL status unchanged); G2 remains PARTIAL with
trigger_11 parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and
children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
