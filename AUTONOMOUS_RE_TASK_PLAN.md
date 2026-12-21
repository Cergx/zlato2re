<!-- re-plan {"cycle_id":"RE-C640","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence, IDSPEC-arm half - C639 closed PARTIAL at ten counted starts (2908-2917, all partial; hard maximum reached): r1 re-verified the FUN_14050dd0 appender bind, refuted the level-independent group requirement and the whole word + level // k family, and withdrew the C622 30-at-L20 premise; r2 traced the chain to FUN_1404f980, the IDSPEC resolver whose return gates FUN_140549a0 appends into the source-object list, but the specific requirement/level arm and the per-record required-level source stay unbound and no port change landed; C640 isolates that arm, binds its operands and source, then fixes the implicated consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2917,"review_baseline":2917,"N":6,"latest_review":"reviews/review-RE-C639-r2.md"} -->
# RE-C640/G3 - The level-4 worn-effect divergence, IDSPEC-arm half: isolate the FUN_1404f980 requirement/level arm, bind its operands and the per-record required-level source, then the fix only on a bound rule

[Review C639 r2](reviews/review-RE-C639-r2.md) · [Review C639 r1](reviews/review-RE-C639-r1.md) · [C639 closure](reviews/archive/RE-C639/closure.json) · [C639 r2 final plan](reviews/archive/RE-C639/task-plan-r2.md) · [C639 reports](reviews/archive/RE-C639/iteration-reports.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C639 closed PARTIAL at the hard maximum of ten
counted starts (2908-2913 r1 + 2914-2917 r2, all partial;
no port change).** r1 re-verified FUN_14050dd0 as the
population appender through param_1 (= owner this+0x40),
refuted the level-independent group requirement for ref 76
(exact `_displayed_con` recomputation still owed since
2909) and the whole `word + level // k` family for k>=2,
showed the 15:50 row level-invariant in captured first
records, and withdrew the C622 30-at-L20 premise (205109
retained PUMP records, count always 20). r2 executed the
decompile legs r1 never ran - but along the source-list
builder, not the downstream manager: FUN_14050dd0 is a
gate-less copy/merge from a registry object's modifier
list at +0x110c (count +0x14f4, stride 0x14, skip flag
0x20; source = table[this+0x14] of DAT_14088dc4); the
+0x14f4 stores sit in 7 functions and FUN_1401792c is a
plain bounded appender (cap 0x32, capacity +0x14f8) with
no comparison; and FUN_140549a0's table loop
(param_1+0x4cc4, stride 0x18) appends through
FUN_1401792c only when FUN_1404f980 returns 0. So the
accept/reject gate for that chain is the IDSPEC resolver
FUN_1404f980 - but its specific requirement/level arm is
not isolated, its operands are unnamed, and the
per-record required-level source (19 for ref 76, 20 for
297/381, <=5 for worn 6) has no named field. The
FUN_14007fb0/FUN_1400dec0 operand leg never ran. The L4
port divergence stands shown and unbound (C634: base =
native (8, 8, 20, 13, 9, 7, 11), `effective_stats` applies
worn rows (8, 10, 22, 14, 11, 9, 11); `hero_card.py` still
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

Isolate the FUN_1404f980 arm that rejects on
requirement/level, bind both operands and the per-record
required-level source, then - only on a bound rule - fix
the implicated port consumer at the named level points.
N=6 (workflow default min(6, 10-0); baseline and review
baseline 2917). One coherent outcome; no
preparation-only, scoping-only or one-question-per-start
starts; no re-tracing of the 2914-2917 caller chain; no
new offline rival families (the group-requirement and
`level // k` refutations stand for their scopes); no
formula fits against unrefuted rivals; no invented
records; no use of the withdrawn 30->20 premise; the
measured relocation gate (`_group_gated_worn_mods`) is not
conflated with effect application.

- **Arm isolation (first leg, fresh srv_p3).** Decompile
  FUN_1404f980 whole and map its arms by the entry shape
  the FUN_140549a0 loop passes (stack record built from
  the stride-0x18 table entry: entry dword 0, flags at
  +0x14 ORed with 0x400, the rounded base + per-unit value
  at +4, the computed argument for ids 0x4a-0x4d, and the
  `&local_1c` out-slot). Find the arm(s) that return
  non-zero on a requirement/level mismatch for the entries
  resolving the worn/backpack records, and name: the
  hero-level operand (its field and writer), the
  per-record required-level operand (its field and
  writer), and every early-return the arm can take.
  Separate by scope the other FUN_1401792c callers
  (FUN_1404f980's own internal append sites x3,
  FUN_14055c58 x2, FUN_14057cf0 x1): a claim binds only
  the FUN_140549a0 chain unless its arm is shown shared.
  Hand-compute predictions at the retained points (L1, L4,
  L10, L15, L18, L19, L20 native sheets; worn 6 from
  [5,10], worn 76 from 19, backpack 297/381 from 20 per
  C634 rejoin) BEFORE any fit, using the exact
  `_displayed_con` (candidate excluded) - this closes
  2909's approximation. Separate present-but-excluded rows
  (76 at L4) from absent rows (e.g. 297 at L19) using
  retained rows with the population named, never the
  count-30 figure. Exclusions claim only their decompiled
  scope with the positive control named.
- **Required-level source bind (second leg, static).**
  Bind where the arm's required-level operand lives,
  against named positive controls: candidate sources are
  a template field for refs 6/76/297/381 (via the
  `load_item_stats` / .itm fields), an IDSPEC entry field
  in the FUN_140549a0 table (the stride-0x18 entry
  dwords), or a field of the resolved record the arm
  reads. A source binds only if it reads 19 for ref 76,
  20 for 297/381 and <=5 for worn 6 (or the exact bracket
  the retained points prove) AND, with the hero level
  compared directly, reproduces every retained native
  point over the same produced rows. No fit against a
  source that fails any control; a negative binds only
  its searched scope with its positive control (the known
  field values) named. The FUN_14007fb0/FUN_1400dec0
  operand/writer leg runs only if the decompiles name
  that manager/predicate as the consumer the arm feeds;
  otherwise it is recorded as not implicated, not chased.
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
  comparison reads at runtime, or the required-level
  field's runtime value): ONE bounded native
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
2. Arm isolation; required-level source bind; conditional
   fix/acceptance or conditional discriminator;
   contingency. Script, harness and in-session fixes live
   inside the start that uses them. Legs may span starts
   when the decompile requires it; starts are not quotas
   per question.
3. Early review on acceptance, on a refuted arm
   characterization that materially invalidates the route,
   or on the proven boundary (arm/source unbindable after
   the bounded legs); in any case after the sixth start
   above 2917 (2923), when the interval budget N=6 is
   spent. The review then decides extend / revise /
   close under the workflow; no outcome is pre-registered
   as a forced close.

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
hard maximum of ten counted starts, 2908-2917). Review
baseline **2917** (factual STATE high-water covered by
the C639 r2 review). Revision 1 of a fresh cycle. N = **6**,
the workflow default min(6, 10-0). First possible start
**2918**; review due when the sixth start above 2917 is
consumed (2923) or earlier on acceptance/boundary. Cycle
hard maximum 10 unique starts.

## Close rule

COMPLETED only if the FUN_1404f980 requirement/level arm
is isolated (operands and writers named) and the
per-record required-level source is bound reproducing
every retained point over the same produced rows, and the
port consumer reproduces the hand rule at the named level
points (L4 exclusion, L20 inclusion control, base sheet
unchanged, L19 where the rule speaks), with a product fix
at the implicated site only if a shown divergence over
the same produced rows required it. PARTIAL otherwise -
the arm refuted or unisolated after the bounded legs, the
level source unbound, or the only route forward beyond
the one conditional discriminator - level dependence then
stays a named boundary with the exclusion table recorded,
and the gate parks (reopening only on a level source or
arm named by other static/runtime evidence). No rival
families beyond the decompiles and sources named here
(and the one conditional discriminator), no invented
records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
