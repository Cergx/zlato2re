<!-- re-plan {"cycle_id":"RE-C634","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence - the port sheet effect rule is correct at the measured level-20 points but contradicted below level 20 (native level-4 sheet excludes worn effect 8/ref 6, effect 11/ref 76 and both failing backpack records, 2801-2803; no current candidate explains the low-level points) - retained-points rejoin across L1/L4/L10/L15/L18/L19/L20, static bind of the worn-row entry into the modifier-manager predicate (operands +0x2c/+0x30/+0x3c bound in C621/C622, appender unbound), one native discriminant at a named level/clock point only if the static legs leave rivals undiscriminated, conditional consumer fix at the implicated site only on a shown divergence over the same produced rows, acceptance at named level points in the real sheet consumer; capacity branch not mixed in","global_milestone":"G3","baseline_iteration":2869,"review_baseline":2869,"N":4,"latest_review":"reviews/review-RE-C633.md","cycle_hard_max":10,"next_iteration":2870} -->
# RE-C634 r1/G3 - The level-4 worn-effect divergence: bind the worn-row application rule across the retained level points, then fix the consumer only on a shown divergence

[Review C633](reviews/review-RE-C633.md) · [C633 closure](reviews/archive/RE-C633/closure.json) · [C633 r1 final plan](reviews/archive/RE-C633/task-plan-r1.md) · [C633 reports](reviews/archive/RE-C633/iteration-reports.md) · [Review C632](reviews/review-RE-C632.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**Predecessor RE-C633 closed PARTIAL at three starts
(2867-2869; cycle baseline 2866, seven ceiling starts
surrendered).** The full accessory template census is
complete: 9 of 153 header 15/17 templates carry 25 rows
with clock-gate-bit patterns, but the patterns lie inside
flags&63, the activation subtype encoding - only
subtype-1 rows apply on the native sheet (measured) and a
subtype-1 row cannot carry any gate bit, so no counted
worn row can be clock-gated; template 76's rows are
already dropped by the port's subtype filter, and the
retained immunity_sum native sheet corroborates (76's
subtype-4 effect-44 row unapplied at the night clock where
a gate reading would count it). The 2868 'fix justified'
statement was withdrawn by 2869; FUN_1400dec0's single
caller inside the modifier manager stands for runtime
status records, already modelled. Product-level
clock-gated worn rows park on the plan's rival (b); no
port change landed and none is implicated. The 0x20
re-apply branch stays model-pinned and PARKED at product
level per C630; the Training cross-record stage stays
unobservable per C629; the tick tail stays parked after
C631. The trigger_11 pedestrian edge stays PARKED per
C628; the capacity branch stays PARKED per C627. G3 and G4
remain PARTIAL.

## Outcome

The worn-row application rule is bound across the seven
retained native level points (L1 2803, L4 2801, L10 2804,
L15 2806, L18 2807, L19 2808, L20 base/multi-fail 2799-2800)
and the port consumer reproduces it at named level
points. The divergence to close: at level 20 the native
sheet includes gate-passing records (2800 narrowed
inclusion to gate-passing records; worn 6 applied at
L18/L19/L20 brackets, 76 applied from L19), but at level 4
the native sheet (8, 8, 20, 13, 9, 7, 11) excludes worn
effect 8 on ref 6, worn effect 11 on ref 76 (header 15;
con words 13 and 3), and both failing backpack records
297/381 even though they pass the level-4 gate arithmetic
(2801) - word+level//4 contradicted (7+1 <= 10 yet
excluded), a level-independent word+5 fits the three
backpack points but not ref 76. The sheet-effect gate's
level dependence is unmeasured and its native structure
unidentified (C619/C623 boundary). The plan first rejoins
every retained point offline - per record: worn/backpack,
template word, requirement stat and displayed value, level,
save clock (phase operands +0x2c/+0x30 are clock state per
C622, not level), applied or not - against pre-registered
rival rules (level-scaled word, per-record word threshold,
clock/phase operand reading, worn-vs-backpack split), each
refuted or carried per point, no formula fit beyond what
the retained points can refute. Then the static leg binds
how worn rows enter the modifier-manager predicate
(FUN_1400dec0's sole caller FUN_14007fb0, 2868): which
record list, which operands (+0x2c/+0x30/+0x3c bound in
C621; container bound, appender unbound in C622), and
whether the low-level exclusion is a predicate operand
effect or a list-population effect (C622: record count
30 -> 20 between L20 and L4 with exactly the gated rows
missing - population, appender unlocated). Only if the
offline legs leave two rivals undiscriminated does one
native discriminant run: a disposable-work sheet read at
one named level/clock point that separates them, under
standing authorization derived afresh from AGENTS.md and
the live STATE mode (no inherited offline-only limit from
C633, no inherited launch cap). Then, only on a shown
divergence over the same produced rows, fix the implicated
consumer site (the sheet-effect gate in `hero_card` /
`input_play` saved-view totals) pinned by a
failing-then-passing consumer test at named level points
(the retained L4 exclusion point and the L20 inclusion
control); if the port already reproduces the bound rule,
the acceptance is the pin and no product change lands.
Direct seeding of records is not consumer acceptance. No
invented saves beyond the retained crafted set's method,
no widened gates, no constant fits against unrefuted
rivals. The capacity x1.1 branch is a separate object and
is not mixed into this divergence. N=4 is shortened from
the workflow default 6 for the concrete risk that this
rule already resisted C619-C623: one retained-points
rejoin start, one static consumer-bind start, one native
discriminant start only if needed, one conditional
defect-fix/acceptance start; unused starts are surrendered
on early review.

- **Retained-points rejoin first (offline, one start, 2870).**
  Tabulate every record at the seven retained level points
  from the retained evidence/fixtures (2800-2808, immunity_sum
  for the L20 accessory rows): group (worn/backpack),
  reference, template requirement word and stat, displayed
  stat value, hero level, save clock hour/phase, effect ids
  and amounts, applied-or-not on the native sheet, and the
  port's current prediction per record. Positive controls
  pinned before trusting the table: the L20 multi-fail point
  (2800, port matches), the base slot1 sheet, and the
  dword 7/8/9 group-gate triple (relocation is a separate
  gate - do not conflate effect application with group
  relocation). Pre-register the rivals before scoring:
  (a) a single per-record word-vs-displayed rule with a
  level term separates worn from backpack application at
  every retained point; (b) worn rows apply by a different
  rule than backpack rows (e.g. worn application is a
  manager-list population effect, C622's 30 -> 20 count);
  (c) the exclusion operand is clock/phase state, not level
  (the +0x2c/+0x30 reading from C622), so the apparent level
  dependence is the crafted saves' clocks; (d) no candidate
  separates all points - the rule stays a named boundary
  with the discriminating measurement recorded. Score every
  rival against every point; a rival surviving all points
  is the bound rule candidate, not a fit.
- **Static consumer bind (2871).** In FUN_14007fb0 and its
  record producers, bind how worn rows (template-derived,
  C633 subtype-1 pairs) enter the aggregated list and which
  operands the predicate compares them against at low
  level: the appender/population step C622 left unlocated
  (count 30 at L20 vs 20 at L4, gated rows missing), the
  +0x2c/+0x30/+0x3c operand writers, and whether worn
  template rows and backpack rows pass the same list.
  Reuse the C621/C622 bindings (sheet-object ctx, container
  +0x44/+0x48/+0x4c, stride 0x14) - do not re-derive them.
  If the bind separates the surviving rivals, record the
  separation; if not, name the one native point that would
  (level, clock, record set, expected sheet values per
  rival) and take it in the next start.
- **Native discriminant only if needed (2872, conditional).**
  One disposable-work native sheet read at the named point
  from the static leg, under standing authorization derived
  afresh from AGENTS.md and the live STATE mode at begin.
  Pre-register per-rival expected sheet values before the
  load; retain the frame/save evidence; reset the disposable
  tree and verify baseline hashes after. If no native point
  is needed, this start is surrendered unused via the
  fix/acceptance start - do not spend it inventing a
  session. If a needed discriminant is not feasible under
  standing authorization, record the exact blocker and
  finish on the boundary (the plan's PARTIAL branch).
- **Defect fix only on shown divergence (2873, conditional).**
  If the bound rule shows the port consumer mispredicting
  any retained (or newly measured) point over the same
  produced rows, fix that implicated site only (the
  sheet-effect gate / worn application in `hero_card`, or
  its saved-view consumer in `input_play`), pinned by a
  failing-then-passing consumer test asserting the native
  sheet values at the L4 exclusion point and the L20
  inclusion control, with the base slot1 sheet unchanged.
  Hand computation from the bound rule is the basis; the
  port output is the cross-check. If the port already
  matches the bound rule at every point, no product change
  lands, the acceptance pin is the result, and 2873 is the
  acceptance start. No formula fits, no gate widening, no
  other site changes; the capacity branch is untouched.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode: the offline legs (2870-2871) run
   PORT_ONLY; the conditional native discriminant (2872)
   runs only in `runtime/disposable/work` under standing
   authorization if the static leg names a point it cannot
   separate. C633's offline-only scope and any session
   launch counts are local to that cycle, not project
   policy.
2. Retained-points rejoin (2870); static consumer bind
   (2871); native discriminant only if the rivals survive
   undiscriminated (2872); conditional defect fix with
   consumer acceptance in the same outcome (2873). If the
   rejoin plus bind already bound the rule and expose the
   divergence, do not spend 2872 on a session the evidence
   does not need.
3. Early review on acceptance or boundary; in any case
   after the fourth start above 2869 (2873). At that review
   this cycle closes honestly. Unused starts surrendered.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py`
(the crafted-fixture sheet/gate pins),
`python tests/test_item_stats.py` (template rows and words),
`python tests/test_effect_rows.py` (the model gate pin, for
the status-record path only), plus
`python tools/validate_evidence.py` and workflow status for
the rejoin evidence. Offline legs are deterministic PORT_ONLY
sharing the retained native sheet points; any native
discriminant leg claims only its named point. Limits carried
stand: relocation trigger-time stays a named boundary (C617
stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8
beyond 918 unmeasured); dexterity/attention failing records
remain sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level clock-gated
rows stay PARKED per C633 rival (b). G3 remains PARTIAL after
this cycle in every outcome; G4 remains PARTIAL (connected
progression and ending open); G2 remains PARTIAL with the
trigger_11 edge parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and children
before updates. No authoritative or legacy writes, no push,
no game data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2869** (RE-C633 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review baseline
**2869** (factual STATE high-water covered by the C633 r1
review). N = **4**, shortened from the workflow default 6
for the concrete risk above (one rejoin start, one static
bind start, one conditional native discriminant start, one
conditional fix/acceptance start). First possible start
**2870**; review due when the fourth start above 2869 is
consumed (2873) or earlier on acceptance/boundary.

## Close rule

At the r1 review this cycle closes honestly: COMPLETED
only if the worn-row application rule at the divergent
low-level points is bound and the port consumer reproduces
the hand rule at named level points (the L4 exclusion point
and the L20 inclusion control, base sheet unchanged), with
a product fix at the implicated site only if a shown
divergence over the same produced rows required it.
PARTIAL if the retained points and static legs bound no
candidate (rival (d): level dependence stays a named
boundary with the discriminating measurement recorded), if
the only route to a witness is direct seeding bypassing
every producer, or if a needed native discriminant is not
feasible under standing authorization and no static leg
separates the rivals. No retreat-search reruns beyond the
named points, no invented records, no formula fits against
unrefuted rivals, no gate widening, capacity branch not
mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
