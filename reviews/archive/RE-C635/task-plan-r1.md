<!-- re-plan {"cycle_id":"RE-C635","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence - run the one unrun static lead from RE-C634 (51x35 caller-writer intersection), decompile whatever it names against the C621 container, then fix the implicated sheet-effect consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2876,"review_baseline":2876,"N":3,"latest_review":"reviews/review-RE-C634-r2.md"} -->
# RE-C635 r1/G3 - The level-4 worn-effect divergence: the 51x35 intersection, then the consumer fix only on a bound rule

[Review C634 r2](reviews/review-RE-C634-r2.md) · [C634 closure](reviews/archive/RE-C634/closure.json) · [C634 r2 final plan](reviews/archive/RE-C634/task-plan-r2.md) · [C634 reports](reviews/archive/RE-C634/iteration-reports.md) · [Review C634 r1](reviews/review-RE-C634-r1.md) · [Review C633](reviews/review-RE-C633.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C634 closed PARTIAL at seven starts (2870-2876, all
partial; three ceiling starts surrendered).** The rejoin
refuted the level-scaled word (`word + level // 4`) and
the single per-record threshold (worn 6 from [5,10],
worn 76 from 19, backpack 297/381 from 20), the clock
rival is refuted for the sheet-effect gate (all seven
retained saves share clock 1125-09-11 21:14), and the
L4 port divergence stands shown: base stats equal the
native sheet (8, 8, 20, 13, 9, 7, 11) while
`effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11). The modifier manager
FUN_14007fb0 aggregates through FUN_1400dec0 with no
level argument and only READS its container, so the
gate acts at record-list POPULATION (C622: count 30 at
L20 vs 20 at L4/L19, exactly the gated rows missing).
In r2, candidate FUN_140017e0 was excluded qualified
(its +0x48 stores target stack buffers, 2875 correcting
2874), the store-filtered +0x48 census narrowed to 43
store-functions then 35 triple-field functions
(+0x44/+0x48/+0x4c, incl. the item-generation hypothesis
FUN_14047284/FUN_14047784), and FUN_14007fb0's 51 callers
proved non-anchoring - but the intersection of the two
sets was not run (2876, context budget). The population
appender and its requirement/level comparison remain
unlocated (sheet +0x44 base, +0x48 count, +0x4c mask,
stride 0x14, record[0] = modifier id - C621). No port
change landed in either revision. The worn-vs-backpack
split survives as description only. The 0x20 branch
stays PARKED per C630; the Training cross-record stage
stays unobservable per C629; the tick tail stays parked
after C631; trigger_11 stays PARKED per C628; the
capacity branch stays PARKED per C627 and is not mixed
into this divergence; product-level clock-gated template
rows stay PARKED per C633. G3, G4 and G2 remain PARTIAL
(G4 untouched by C634 and by this cycle).

## Outcome

The one genuinely new static lead C634 produced is run:
the finite intersection of the 51 manager callers with
the 35 triple-field writer functions, then a decompile
bind-or-exclude of whatever it names against the C621
container positive control; then, only on a bound rule,
the port consumer reproduces it at the named level
points. N=3 is shortened from the workflow default
min(6, 10)=6 for that concrete shape and this gate's
resistance history (C619-C623, C634's seven starts): if
the intersection and decompiles bind nothing, C635
closes PARTIAL at its review and the gate parks -
reopening then only on a runtime writer-watch bound
with the sheet open (positive control firing) or a
writer named by other evidence, never on another
elimination census. No formula fits against unrefuted
rivals, no invented records, no direct seeding as
acceptance, no gate widening, and the separate measured
group-relocation gate (`_group_gated_worn_mods`) is not
conflated with effect application.

- **Caller x writer intersection (first start, 2877).**
  Intersect the 51 FUN_14007fb0 callers
  (`runs/re-2876-callers.log`, 2876) with the 35
  triple-field store-functions (2875 shortlist:
  store-filtered +0x48 AND referencing +0x44 and +0x4c).
  Record the intersection verbatim: size, members,
  and for each member whether it is in the
  item-generation family (FUN_14047284/FUN_14047784
  hypothesis). If the intersection is large, apply one
  named second discriminator before decompiling all -
  a caller that also reads the hero stat array or a
  level-bearing sheet field (the 2876 named need) -
  and record the discriminator's positive control.
  If the intersection is empty, record that the
  appender is not a manager caller writing the triple
  (population via a non-caller load-time path) - that
  empty result is the leg's result, not a reason to
  census further. Module scope is the srv_p3 project
  as in 2873-2876; Client.dll only on a named xref
  from an intersected candidate, reason recorded.
  Reuse the C621/C622 bindings and the 2875/2876 census
  logs - do not re-derive them.
- **Appender bind decompile (second start, 2878).**
  Decompile each intersected (or discriminator-kept)
  candidate against the C621 positive control: does it
  append stride-0x14 records to +0x44, increment +0x48,
  set +0x4c bits, and where (if anywhere) does it
  compare a requirement word against a displayed stat
  or a level (operand writers and level source named)?
  The generation family is tested only if the
  intersection names it. Record per candidate: appends
  or not, comparison operands and writers, level
  source. Exclusions claim only their decompiled scope
  with the positive control named. If exactly one
  appender binds with its comparison, proceed to the
  fix leg; if none binds, the fix leg is surrendered
  and review is requested on the boundary with the
  exclusion table.
- **Defect fix / acceptance (third start, 2879;
  conditional).** Only on a bound rule from leg 2878:
  hand-compute the rule's predictions at the retained
  points first. If it shows the port mispredicting any
  retained point over the same produced rows, fix the
  implicated site only - the sheet-effect gate in
  `hero_card.py` (`effect_source_mods` and, only if the
  bound rule implicates the worn path,
  `_gated_worn_mods`; `_group_gated_worn_mods` untouched
  unless the bound rule proves the checks identical) -
  pinned by a failing-then-passing consumer test
  asserting the native tuple at the L4 exclusion point
  (8, 8, 20, 13, 9, 7, 11), the L20 inclusion control,
  the base slot1 sheet unchanged, and the L19 point
  (8, 12, 20, 14, 9, 9, 11) where the bound rule speaks
  to it. Hand computation from the bound rule is the
  basis; port output is the cross-check. If the port
  already matches the bound rule everywhere, no product
  change lands and the acceptance pin is the result.
  No native discriminant leg is authorized by this
  plan: if leg 2878 leaves two rival readings that only
  a native point could separate, record them and
  request review on the boundary instead of spending
  the start inventing a session.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh from
   AGENTS.md and the live STATE mode: all C635 legs are
   static/offline (srv_p3 headless as in 2873-2876); no
   native session is authorized by this plan. No
   inherited launch cap or offline-only limit from any
   earlier cycle is carried as policy.
2. Intersection (2877); decompile bind (2878);
   conditional fix/acceptance (2879). If leg 2877 or
   2878 binds nothing, do not spend the remaining start
   inventing a rule - request review on the boundary.
3. Early review on acceptance or on the proven
   boundary; in any case after the third start above
   2876 (2879).

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (the crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the leg evidence. All legs are deterministic
PORT_ONLY sharing the retained native sheet points; no
native draw, turn or frame is claimed. Limits carried
stand: relocation trigger-time stays a named boundary
(C617 stop rule - effect application is not relocation
timing); exemplar-based class model (classes 9/15/17
and header 8 beyond 918 unmeasured);
dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level
clock-gated template rows stay PARKED per C633; the
0x20 branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the
tick tail stays parked after C631; trigger_11 stays
PARKED per C628. G3 remains PARTIAL after this cycle in
every outcome; G4 remains PARTIAL (connected progression
and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with
trigger_11 parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and
children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2876** (RE-C634 closed PARTIAL at
seven starts, three ceiling starts surrendered). Review
baseline **2876** (factual STATE high-water covered by
the C634 r2 review). N = **3**, shortened from the
workflow default 6 for the concrete shape above (one
intersection start, one decompile-bind start, one
conditional fix/acceptance start) and this gate's
resistance through C619-C623 and C634. First possible
start **2877**; review due when the third start above
2876 is consumed (2879) or earlier on acceptance/
boundary.

## Close rule

COMPLETED only if the intersection/decompile legs bind
the population appender and its requirement/level
comparison (or exclude every intersected candidate
inside decompiled scope with the positive control named
AND the bound comparison nevertheless identified), and
the port consumer reproduces the hand rule at named
level points (the L4 exclusion point and the L20
inclusion control, base sheet unchanged), with a
product fix at the implicated site only if a shown
divergence over the same produced rows required it.
PARTIAL if the intersection is empty or
non-discriminating after the one named second
discriminator, if no intersected candidate appends, if
the comparison operands stay unbound, or if the only
route forward is a native discriminant this plan does
not authorize - level dependence then stays a named
boundary with the exclusion table recorded, and the
gate parks (reopening only per the Outcome paragraph).
No further gate hunt beyond the intersection and the
decompiles it names, no invented records, no formula
fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
