<!-- re-plan {"cycle_id":"RE-C640","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence, sheet-summation half - C639 closed PARTIAL at ten counted starts (2908-2917, all partial; hard maximum reached): r1 re-verified the FUN_14050dd0 appender bind, refuted the level-independent group requirement and the whole word + level // k family, and withdrew the C622 30-at-L20 premise; r2 traced the chain to FUN_1404f980, the IDSPEC resolver whose return gates FUN_140549a0 appends into the source-object list, but the specific requirement/level arm and the per-record required-level source stayed unbound and no port change landed; C640 r1 (2918-2923, all partial) then read FUN_1404f980's arms and found no hero-level comparison in the regions read (skeleton/first switch, second-switch value scaling, caseD_0 record generation, top flag-bit getter guards) and read FUN_1400dec0 as a per-record time-window check, so the level-dependent exclusion moved downstream to the sheet stat summation - 85 triple-field functions censused, not discriminating; C640 r2 filters that census by a stride-0x14 summation loop, binds any required-level source it reads, then fixes the implicated consumer only on a bound rule with L4/L19/L20/base acceptance","global_milestone":"G3","baseline_iteration":2917,"review_baseline":2923,"N":4,"latest_review":"reviews/review-RE-C640-r1.md"} -->
# RE-C640/G3 r2 - The level-4 worn-effect divergence, sheet-summation half: identify the sheet stat summation (stride-0x14 loop over the 85 triple-field functions), bind its operands and the per-record required-level source, then the fix only on a bound rule

[Review C640 r1](reviews/review-RE-C640-r1.md) · [Review C639 r2](reviews/review-RE-C639-r2.md) · [C639 closure](reviews/archive/RE-C639/closure.json) · [C639 r2 final plan](reviews/archive/RE-C639/task-plan-r2.md) · [C639 reports](reviews/archive/RE-C639/iteration-reports.md) · [C640 r1 final plan](reviews/archive/RE-C640/task-plan-r1.md) · [C640 r1 preserved reports](reviews/archive/RE-C640/iteration-reports-before-revision.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C640 r1 executed six counted starts (2918-2923, all
partial; no port change).** 2918 mapped the FUN_1404f980
skeleton (first switch on the IDSPEC id: 0x47 clears the
modifier count, 0x48 sets a flag, 0x4a-0x4d summons; then a
param_3[2]&0x80 early-out and a second switch). 2919 showed
local_c4 is the same id and the stat comparisons
(0x27/slot3>0xe, 0x26/slot2>0xe, gated by
DAT_1407fc64+0x8c) are value scaling, not requirement
checks. 2920 showed FUN_1404f980 also generates records
(appends id 0x50 via FUN_1401792c) with no
requirement/level comparison in the caseD_0 arms. 2921 read
the top guards: the entry is (id, value, flags, x, y) and
flags bits 2/4 gate on a (*DAT_14088e14)+0xc getter against
float constants - a clock/phase gate (inferred from
C622/C633), not a level gate. 2922 read FUN_1400dec0 as a
per-record TIME-WINDOW check (packed hour/minute nibbles
vs this+0x2c/this+0x30), so the modifier manager filters by
time only. 2923 censused 85 functions referencing all three
container fields (+0x44/+0x48/+0x4c) - not discriminating.
So the level-dependent worn-effect exclusion is in neither
the FUN_1404f980 arms read nor the manager predicate; the
named remaining site is the sheet's stat summation that
consumes the container records. The L4 port divergence
stands shown and unbound (C634: base = native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn
rows (8, 10, 22, 14, 11, 9, 11); `hero_card.py` still
carries `word + level // 4` at lines 185/262). The 0x20
status-record branch stays PARKED per C630 (the
source-record 0x20 skip in FUN_14050dd0 and the `| 0x400`
flag OR in FUN_140549a0 are different sites); Training
cross-record stage unobservable per C629; tick tail parked
after C631; trigger_11 PARKED per C628; capacity branch
PARKED per C627, not mixed in; product-level clock-gated
template rows PARKED per C633. G3 and G4 remain PARTIAL
(G4 untouched by C639/C640: no calculator/combat scope).

## Outcome

Identify the sheet stat summation that consumes the
stride-0x14 container records, bind any level/requirement
comparison it (or a helper it calls) makes with both
operands named, bind the per-record required-level source,
then - only on a bound rule - fix the implicated port
consumer at the named level points. N=4 (workflow default
min(6, 10-6 counted starts) = the full remaining ceiling;
cycle baseline 2917 preserved, review baseline 2923). One
coherent outcome; no preparation-only, scoping-only or
one-question-per-start starts; no re-tracing of the
2914-2923 caller/resolver/predicate chains (the
FUN_1404f980 and FUN_14007fb0/FUN_1400dec0 legs run only if
the summation decompiles name them); no new offline rival
families (the group-requirement and `level // k`
refutations stand for their scopes); no formula fits
against unrefuted rivals; no invented records; no use of
the withdrawn 30->20 premise; the measured relocation gate
(`_group_gated_worn_mods`) is not conflated with effect
application.

- **Summation identification (first leg, fresh srv_p3).**
  Filter the 85 triple-field functions (2923 census:
  functions referencing +0x44, +0x48 and +0x4c) by a
  stride-0x14 record loop that adds record amounts into a
  stat array (or writes per-stat totals), decompile the
  plausible sheet cluster first, and name the summation
  site the sheet actually consumes. For that site (and any
  predicate helper it calls): name every comparison on the
  record fields, the hero-level operand (its field and
  writer, if any), and the per-record required-level
  operand (its field and writer, if any). Hand-compute
  predictions at the retained points (L1, L4, L10, L15,
  L18, L19, L20 native sheets; worn 6 from [5,10], worn 76
  from 19, backpack 297/381 from 20 per C634 rejoin) BEFORE
  any fit, using the exact `_displayed_con` (candidate
  excluded) - this closes 2909's approximation. Separate
  present-but-excluded rows (76 at L4, proven present by
  2907) from absent rows (e.g. 297 at L19) using retained
  rows with the population named, never the count-30
  figure. Exclusions claim only their decompiled scope
  with the positive control named (the known field values
  / retained sheet tuples).
- **Required-level source bind (second leg, static).**
  Bind where any required-level operand the summation
  reads lives, against named positive controls: candidate
  sources are a template field for refs 6/76/297/381 (via
  the `load_item_stats` / .itm fields), an IDSPEC/table
  entry field, or a field of the consumed record. A source
  binds only if, compared directly against the hero level,
  it reproduces every retained native point over the same
  produced rows (brackets: worn 6 applies from [5,10],
  worn 76 from 19, backpack 297/381 from 20). No fit
  against a source that fails any control; a negative
  binds only its searched scope with its positive control
  (the known field values) named.
- **Conditional leg (exactly one of).**
  (i) If the rule is bound above: hand-compute its
  predictions first; if it shows the port mispredicting
  any retained point over the same produced rows, fix the
  implicated site only - the sheet-effect gate in
  `hero_card.py` (`effect_source_mods` and, only if the
  bound rule implicates the worn path, `_gated_worn_mods`;
  `_group_gated_worn_mods` untouched unless the bound
  rule proves the checks identical) - pinned by a
  failing-then-passing consumer test asserting the native
  tuples at L4 (8, 8, 20, 13, 9, 7, 11), L19
  (8, 12, 20, 14, 9, 9, 11) where the rule speaks, the L20
  inclusion control, and base slot1 unchanged. Hand
  computation is the basis; port output is the cross-check.
  Missing assertions are completed in this same pass. If
  the port already matches the bound rule everywhere, no
  product change lands and the acceptance pin is the
  result.
  (ii) Only if the static legs leave a named material
  rival they cannot separate (e.g. which operand the
  summation comparison reads at runtime, or the
  required-level field's runtime value): ONE bounded native
  discriminator through the proven recipe (pid from the
  process list, in-band picker click (175,230),
  SPACE,SPACE intro dismissal, I x4 with settle 15 s,
  sheet-open verified against a gameplay frame before
  relying on hits, same-hit container/ctx dump, firing
  positive control, clean detach, WM_CLOSE of owned
  processes only, verified reset). Runtime scope derives
  afresh from AGENTS.md and the live STATE mode at begin;
  no inherited launch cap or offline-only limit is
  carried as policy, and the session runs only to
  discriminate the rival named.
- **Contingency.** Material-change completion only (e.g.
  fix acceptance after a discriminator leg, or a
  changed-method retry of a recorded failed leg). If
  unused, starts are surrendered and review is requested
  early on acceptance or on the proven boundary instead
  of inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh from
   AGENTS.md and the live STATE mode: the first legs are
   static; at most one bounded native discriminator
   (conditional leg ii, only on the condition above) is
   planned. No inherited launch cap or offline-only limit
   from any earlier cycle is carried as policy.
2. Summation identification; required-level source bind;
   conditional fix/acceptance or conditional
   discriminator; contingency. Script, harness and
   in-session fixes live inside the start that uses them.
   Legs may span starts when the decompile requires it;
   starts are not quotas per question.
3. Early review on acceptance, on a refuted summation
   characterization that materially invalidates the route,
   or on the proven boundary (summation/source unbindable
   after the bounded legs); in any case after the fourth
   start above 2923 (2927), when the interval budget N=4
   is spent and the cycle hard maximum of 10 counted
   starts is reached. The r2 review then closes the cycle
   in every outcome (COMPLETED on a bound rule landed with
   consumer acceptance, PARTIAL otherwise); no outcome
   extends this cycle further.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (the crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the leg evidence. Static decompiles claim only their
decompiled scope with the positive control named; the
2903/2907 live reads are native observations of bounded
scope and support no parity claim by themselves. The
withdrawn 30->20 composition premise supports nothing.
Limits carried stand: relocation trigger-time stays a
named boundary (C617 stop rule - effect application is
not relocation timing); exemplar-based class model
(classes 9/15/17 and header 8 beyond 918 unmeasured);
dexterity/attention failing records remain sheet-vacuous;
the capacity branch stays PARKED per C627 and is not this
divergence; product-level clock-gated template rows stay
PARKED per C633; the 0x20 status-record branch stays
PARKED per C630; the Training cross-record stage stays
unobservable per C629; the tick tail stays parked after
C631; trigger_11 stays PARKED per C628. G3 remains PARTIAL
after this cycle in every outcome short of a bound rule
landed with consumer acceptance; G4 remains PARTIAL
untouched (connected progression and ending open; this
cycle does not touch calculator/combat scope); G2 remains
PARTIAL with trigger_11 parked. RL_24/P55/Diary (C8) and
the retaliation route stay parked. Withdraw root and
children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2917** (RE-C639 closed PARTIAL at the
hard maximum of ten counted starts, 2908-2917; preserved
unchanged by this revision). Review baseline **2923**
(factual STATE high-water covered by the C640 r1 review).
Revision 2. N = **4**, the workflow default
min(6, 10-6 counted starts 2918-2923) - the full remaining
ceiling. First possible start **2924**; review due when
the fourth start above 2923 is consumed (2927) or earlier
on acceptance/boundary. Cycle hard maximum 10 unique
starts; the r2 review closes the cycle in every outcome.

## Close rule

COMPLETED only if the sheet stat summation (or the
predicate helper it calls) is identified with its
level/requirement comparison operands and writers named,
the per-record required-level source is bound reproducing
every retained point over the same produced rows, and the
port consumer reproduces the hand rule at the named level
points (L4 exclusion, L20 inclusion control, base sheet
unchanged, L19 where the rule speaks), with a product fix
at the implicated site only if a shown divergence over
the same produced rows required it. PARTIAL otherwise -
the summation refuted or unidentified after the bounded
legs, the level source unbound, or the only route forward
beyond the one conditional discriminator - level
dependence then stays a named boundary with the exclusion
table recorded, and the gate parks (reopening only on a
level source or summation site named by other
static/runtime evidence). No rival families beyond the
decompiles and sources named here (and the one conditional
discriminator), no invented records, no formula fits,
capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
