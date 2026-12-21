<!-- re-plan {"cycle_id":"RE-C634","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence - bind the list-population appender and its requirement/level comparison (manager aggregation excluded in r1), then fix the implicated sheet-effect consumer only on a shown divergence over the same produced rows","global_milestone":"G3","baseline_iteration":2869,"review_baseline":2873,"N":3,"latest_review":"reviews/review-RE-C634-r1.md"} -->
# RE-C634 r2/G3 - The level-4 worn-effect divergence: bind the population appender, then fix the consumer only on a shown divergence

[Review C634 r1](reviews/review-RE-C634-r1.md) · [C634 r1-to-r2 revision](reviews/archive/RE-C634/revision-r1-to-r2.json) · [C634 r1 final plan](reviews/archive/RE-C634/task-plan-r1.md) · [C634 pre-revision reports](reviews/archive/RE-C634/iteration-reports-before-revision.md) · [Review C633](reviews/review-RE-C633.md) · [C633 closure](reviews/archive/RE-C633/closure.json) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C634 r1 executed four starts (2870-2873, all
partial) and stays open as r2.** The rejoin refuted the
level-scaled word (`word + level // 4`, satisfied at L4
yet the rows are excluded) and the single per-record
word threshold (word+5 fits the backpack points, not
ref 76 with con words 13/3 against its level-19
threshold): worn ref 6 applies from [5,10], worn 76
only from 19, backpack 297/381 from 20 - the
worn-vs-backpack split survives as a description, not a
bound rule (2870). The clock rival is refuted for the
sheet-effect gate: all seven retained level saves share
BT_INFO clock 1125-09-11 21:14 while application tracks
level (2871). The port divergence at L4 is shown:
base stats equal the native sheet (8, 8, 20, 13, 9, 7,
11) while `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11) (2872). The modifier manager
FUN_14007fb0 is excluded as the gate site: it iterates
its container ([0x11] base, [0x12] count, [0x13] byte
table = byte offsets 0x44/0x48/0x4c) and calls
FUN_1400dec0(manager, record) per record with NO level
argument, making only four calls in the whole function
(2873). The C622 population evidence therefore pins the
seat: record count 30 at L20 vs 20 at L4/L19 with
exactly the gated rows missing (ref 6 and 76 rows
present at L19, ref 297 absent) - the thresholds act
where the sheet record list is POPULATED, and the
appender is still unlocated. No port change landed.
The 0x20 branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the
tick tail stays parked after C631; trigger_11 stays
PARKED per C628; the capacity branch stays PARKED per
C627 and is not mixed into this divergence. G3 and G4
remain PARTIAL (G4 untouched by this cycle).

## Outcome

The population appender that fills the sheet record
list (base +0x44, count +0x48, mask +0x4c, stride 0x14,
record[0] = modifier id - C621) and the
requirement/level comparison it applies per record are
bound, or the two named candidates below are excluded
inside their stated scopes with positive controls; then
the port consumer reproduces the bound rule at named
level points. The divergence to close stands as shown
in 2872. r2 authorizes no open-ended hunt: one static
appender-bind start on the two named candidates, one
conditional native discriminant start only if the
static leg leaves named rivals undiscriminated, one
conditional defect-fix/acceptance start. N=3 is
shortened from the workflow default min(6, 10-4)=6 for
that concrete three-leg shape (this rule already
resisted C619-C623; if r2 binds nothing, the cycle
closes PARTIAL at the r2 review and the gate is not
re-opened without a genuinely new static lead). No
formula fits against unrefuted rivals, no invented
records, no direct seeding as acceptance, no gate
widening, and the separate measured group-relocation
gate (`_group_gated_worn_mods`) is not conflated with
effect application.

- **Static appender bind (2874).** Two named candidates
  only, each checked against the C621 container as
  positive control: (a) FUN_140017e0, the generic
  container-helper candidate with three write-shaped
  `MOV [EDX+0x44],EAX` hits (C621) - its callers, whether
  it appends stride-0x14 records, increments +0x48, sets
  +0x4c bits, and where any requirement-word vs
  displayed-stat/level comparison occurs; (b)
  sheet-class-anchored writers of +0x44/+0x48 outside
  the manager (the generic 0x44 displacement has 371
  Server.dll references and is not by itself a census),
  following the load-time population path implied by
  the C623 writer-watch window negative; the BT_HERO
  loader path (FUN_1403210c / FUN_140588c8, C616) is
  followed only if a caller demonstrably feeds the
  sheet list. Module scope is the srv_p3 project as in
  2873; Client.dll only on a named xref from (a)/(b),
  reason recorded. Reuse the C621/C622 bindings - do
  not re-derive them. Record per candidate: appends or
  not, comparison operands and writers, level source.
  Exclusions claim only their decompiled/censused
  scope with the positive control named.
- **Native discriminant only if needed (2875,
  conditional).** If leg 2874 binds the rule, this
  start is surrendered to the fix leg - do not spend it
  inventing a session. If two named rivals survive
  undiscriminated (state them from the 2874 result),
  run ONE pre-registered discriminant point that
  separates them - a group-move at fixed level/clock
  (crafted saves share the 21:14 clock, 2871) or a
  level-fixed displayed-stat variation - under standing
  authorization derived afresh from AGENTS.md and the
  live STATE mode at `begin`, in
  `runtime/disposable/work` only, per-rival expected
  sheet values registered before the load, frame/save
  evidence retained, tree reset and baseline hashes
  verified after. If no feasible point separates the
  survivors, record the exact blocker and take the
  boundary branch - do not spend starts searching.
- **Defect fix / acceptance (2876, or 2875 if the
  discriminant is surrendered).** Only on a bound
  rule: if it shows the port mispredicting any retained
  (or newly measured) point over the same produced
  rows, fix the implicated site only - the sheet-effect
  gate in `hero_card.py` (`effect_source_mods` and,
  only if the bound rule implicates the worn path,
  `_gated_worn_mods`; `_group_gated_worn_mods`
  untouched unless the bound rule proves the checks
  identical) - pinned by a failing-then-passing
  consumer test asserting the native tuples at the L4
  exclusion point (8, 8, 20, 13, 9, 7, 11) and the L20
  inclusion control, base slot1 sheet unchanged, and
  the L19 point (8, 12, 20, 14, 9, 9, 11) where the
  bound rule speaks to it. Hand computation from the
  bound rule is the basis; port output is the
  cross-check. If the port already matches the bound
  rule everywhere, no product change lands and the
  acceptance pin is the result. If no rule is bound
  after 2874-2875, this start is not spent inventing
  one: request review on the boundary with the
  exclusion table.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh from
   AGENTS.md and the live STATE mode: the static leg
   (2874) runs offline; the conditional discriminant
   (2875) runs only in `runtime/disposable/work` under
   standing authorization if the static leg names
   undiscriminated rivals. No inherited launch cap or
   offline-only limit from any earlier cycle.
2. Static appender bind (2874); conditional native
   discriminant (2875); conditional defect fix with
   consumer acceptance in the same outcome (2876, or
   2875 if the discriminant is surrendered). If the
   static bind already exposes the divergence, do not
   spend a session the evidence does not need.
3. Early review on acceptance or boundary; in any case
   after the third start above 2873 (2876). At that
   review this cycle closes honestly in every outcome;
   unused starts surrendered, never transferred.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (the crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the leg evidence. Offline legs are deterministic
PORT_ONLY sharing the retained native sheet points; any
native discriminant leg claims only its named point.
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

Cycle baseline **2869** (RE-C633 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review
baseline **2873** (factual STATE high-water covered by
the C634 r1 review). N = **3**, shortened from the
workflow default min(6, 10-4)=6 for the concrete
three-leg shape above (one static appender-bind start,
one conditional native discriminant start, one
conditional fix/acceptance start). Starts 2870-2873
preserved verbatim from r1; counted cycle starts 4 of
the hard maximum 10. First possible start **2874**;
review due when the third start above 2873 is consumed
(2876) or earlier on acceptance/boundary.

## Close rule

At the r2 review this cycle closes honestly in every
outcome: COMPLETED only if the worn-row application
rule at the divergent low-level points is bound (static
appender bind or the one native discriminant) and the
port consumer reproduces the hand rule at named level
points (the L4 exclusion point and the L20 inclusion
control, base sheet unchanged), with a product fix at
the implicated site only if a shown divergence over
the same produced rows required it. PARTIAL if legs
2874-2875 bind no candidate (level dependence stays a
named boundary with both candidate exclusions and any
discriminant blocker recorded), if the only route to a
witness is direct seeding bypassing every producer, or
if a needed native discriminant is not feasible under
standing authorization and no static leg separates the
rivals. No further gate hunt beyond the two named
candidates and the one discriminant, no invented
records, no formula fits, capacity branch not mixed
in. A PARTIAL close here reopens this gate only on a
genuinely new static lead (a named function or writer),
never on another elimination round.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
