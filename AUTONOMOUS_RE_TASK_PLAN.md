<!-- re-plan {"cycle_id":"RE-C639","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence, downstream half - r1 (2908-2913, all partial) re-verified the FUN_14050dd0 appender bind via param_1, refuted the level-independent group requirement for ref 76 and the whole word + level // k family, showed the 15:50 row level-invariant in captured first records, and withdrew the C622 30-at-L20 premise (no retained log shows count 30); r2 executes the decompile legs r1 never ran and binds the per-record level source statically, then fixes the implicated consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2907,"review_baseline":2913,"N":4,"latest_review":"reviews/review-RE-C639-r1.md"} -->
# RE-C639 r2/G3 - The level-4 worn-effect divergence, downstream half: complete the appender/downstream decompiles r1 never ran, bind the per-record required-level source, then the fix only on a bound rule

[Review C639 r1](reviews/review-RE-C639-r1.md) · [Review C638 r2](reviews/review-RE-C638-r2.md) · [C638 closure](reviews/archive/RE-C638/closure.json) · [C639 r1 final plan](reviews/archive/RE-C639/task-plan-r1.md) · [C639 r1 preserved reports](reviews/archive/RE-C639/iteration-reports-before-revision.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C639 r1 executed six counted starts (2908-2913, all
partial; no port change).** 2908 re-verified FUN_14050dd0 as the
population appender through its argument param_1 (= owner
this+0x40; retained-log lines 95/101/120/122/124) and withdrew
2904 - but only by re-reading the retained log and recording
the append lines; the r1 review's independent re-read shows
the same body also carries uncharacterized provenance
(`this+0x14` index, `DAT_14088dc4+0x2564/+0x2568/+0x256c`,
source `+0x14 & 2` gate, source array `+0x110c` / count
`+0x14f4`, the 0x20 skip branch). 2909 refuted the
level-independent group requirement for ref 76 (displayed con
constant across L10-L19 while the native flips at 19; exact
`_displayed_con` recomputation still owed - the evidence
approximated by effective index 1). 2910 refuted the entire
`word + level // k` family (k>=2: flip at prime 19 needs k=19,
flip at 20 needs k in {2,4,5,10,20} - empty intersection), so
the surviving shape is a direct per-record level threshold.
2911 showed the 15:50 row identical in the first PUMP record
of every retained capture - the threshold source is external
to the record's saved fields. 2912-2913 corrected the count
control and audited every retained hit log: 205109 PUMP
records, count ALWAYS 20; the C622 "30 at L20" premise is
WITHDRAWN as unverified and is not used in r2. What r1 never
ran: the leg-2 decompiles (FUN_14007fb0/FUN_1400dec0 operands
and writers, FUN_14050a38 if named), the per-record level
source bind, the conditional discriminator and the fix. The
L4 port divergence stands shown and unbound (C634: base =
native (8, 8, 20, 13, 9, 7, 11), `effective_stats` applies
worn rows (8, 10, 22, 14, 11, 9, 11); `hero_card.py` still
carries `word + level // 4` at lines 185/262). The 0x20
status-record branch stays PARKED per C630 (the source-record
0x20 skip inside FUN_14050dd0 is a different site); Training
cross-record stage unobservable per C629; tick tail parked
after C631; trigger_11 PARKED per C628; capacity branch
PARKED per C627, not mixed in; product-level clock-gated
template rows PARKED per C633. G3 and G4 remain PARTIAL (G4
untouched by C639: no calculator/combat scope).

## Outcome

Complete the static characterization, bind the downstream
comparison and the per-record required-level source, then -
only on a bound rule - fix the implicated port consumer at
the named level points. N=4 (workflow default min(6, 10-6):
the full remaining ceiling; starts 2908-2913 preserved, all
partial). No preparation-only, scoping-only or
one-question-per-start starts; no new offline rival families
(the group-requirement and `level // k` refutations stand for
their scopes); no formula fits against unrefuted rivals; no
invented records; no use of the withdrawn 30->20 premise; no
further static setter-form census; the measured relocation
gate (`_group_gated_worn_mods`) is not conflated with effect
application.

- **Static bind pass (first start, 2914).** One coherent
  decompile leg, fresh in srv_p3 (Client.dll only on a named
  xref from a named candidate, reason recorded):
  (a) complete FUN_14050dd0 characterization against named
  positive controls - the FUN_14007e20 dispatch argument form
  (`(int)this + 0x40`), the DAT_14088dc4+0x2564 pointer table
  and +0x2568 bitmap bit test indexed by `this+0x14` (bound
  +0x256c), the source-record `+0x14 & 2` early-return gate,
  source array at +0x110c with count at +0x14f4, the skip
  branch polarity (append unless source field+8 bit 0x20 set
  AND field+0xc low16 != 0), count/mask semantics at
  param_1+8/+0xc (first-free-bit slot selection vs record
  count), and the FUN_14058654 grow call; record per claim
  confirm/correct/open against the C638 r2 + r1 readings.
  (b) the downstream sites the evidence names - FUN_14007fb0
  iteration over the container and its FUN_1400dec0 gate per
  record, the C621 predicate operands (sheet +0x2c/+0x30/+0x3c)
  with their writers and any level/clock source, and
  FUN_14050a38 only if the decompiles name it as the worn-row
  path into the same container. Hand-compute predictions at
  the retained points (L1, L4, L10, L15, L18, L19, L20 native
  sheets; worn 6 from [5,10], worn 76 from 19, backpack
  297/381 from 20 per C634 rejoin) BEFORE any fit, using the
  exact `_displayed_con` (candidate excluded) - this closes
  2909's approximation. Separate present-but-excluded rows
  (76 at L4) from absent rows (e.g. 297 at L19) using retained
  rows with the population named, never the count-30 figure.
  Record operands, writers, level source and the exact site
  (port-implicated consumer) per candidate; exclusions claim
  only their decompiled scope with the positive control named.
- **Per-record level source bind (second start, 2915,
  static).** Bind where the required level lives, against
  named positive controls: candidate sources are a template
  field for refs 6/76/297/381 (via the `load_item_stats` /
  .itm fields), a DAT_14088dc4 id-table entry (effect/record
  id side of leg (a)), or a source-record field in the
  FUN_14050dd0 source list (the +0x110c array dwords). A source
  binds only if it reads 19 for ref 76, 20 for 297/381 and
  <=5 for worn 6 (or the exact bracket the retained points
  prove) AND, with the hero level compared directly,
  reproduces every retained native point over the same
  produced rows. No fit against a source that fails any
  control; a negative binds only its searched scope with its
  positive control (the known field values) named.
- **Conditional leg (third start, 2916; exactly one of).**
  (i) If the rule is bound in 2914-2915: hand-compute its
  predictions first; if it shows the port mispredicting any
  retained point over the same produced rows, fix the
  implicated site only - the sheet-effect gate in
  `hero_card.py` (`effect_source_mods` and, only if the bound
  rule implicates the worn path, `_gated_worn_mods`;
  `_group_gated_worn_mods` untouched unless the bound rule
  proves the checks identical) - pinned by a
  failing-then-passing consumer test asserting the native
  tuples at L4 (8, 8, 20, 13, 9, 7, 11), L19
  (8, 12, 20, 14, 9, 9, 11) where the rule speaks, the L20
  inclusion control, and base slot1 unchanged. Hand
  computation is the basis; port output is the cross-check.
  Missing assertions are completed in this same pass. If the
  port already matches the bound rule everywhere, no product
  change lands and the acceptance pin is the result.
  (ii) Only if 2914-2915 leave a named material rival static
  cannot separate (e.g. which operand the comparison reads
  at runtime, or the level-source field's runtime value):
  ONE bounded native discriminator through the proven recipe
  (pid from the process list, in-band picker click (175,230),
  SPACE,SPACE intro dismissal, I x4 with settle 15 s,
  sheet-open verified against a gameplay frame before relying
  on hits, same-hit container/ctx dump, firing positive
  control, clean detach, WM_CLOSE of owned processes only,
  verified reset). Runtime scope derives afresh from
  AGENTS.md and the live STATE mode at begin; no inherited
  launch cap or offline-only limit is carried as policy, and
  the session runs only to discriminate the rival named.
- **Contingency (2917).** One material-change
  confirmation/completion only (e.g. fix acceptance after a
  discriminator leg, or a changed-method retry of a recorded
  failed leg). If unused, the start is surrendered and review
  is requested early on acceptance or on the proven boundary
  instead of inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode: 2914-2915 are static; at most one
   bounded native discriminator (2916 branch ii, only on the
   condition above) is planned. No inherited launch cap or
   offline-only limit from any earlier cycle is carried as
   policy.
2. Static bind pass (2914); per-record level source bind
   (2915); conditional fix/acceptance or conditional
   discriminator (2916); contingency (2917). Script, harness
   and in-session fixes live inside the start that uses them.
3. Early review on acceptance, on a refuted characterization
   that materially invalidates the route, or on the proven
   boundary (source unbindable after the bounded legs); in
   any case after the fourth start above 2913 (2917), when
   the cycle hard maximum is reached. At the r2 review the
   cycle closes in every outcome; this plan pre-registers no
   extension.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py`
(the crafted-fixture sheet/gate pins),
`python tests/test_item_stats.py` (template rows and words),
plus `python tools/validate_evidence.py` and workflow status
for the leg evidence. Static decompiles claim only their
decompiled scope with the positive control named; the 2903/
2907 live reads are native observations of bounded scope and
support no parity claim by themselves. The withdrawn
30->20 composition premise supports nothing. Limits carried
stand: relocation trigger-time stays a named boundary (C617
stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8
beyond 918 unmeasured); dexterity/attention failing records
remain sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level clock-gated
template rows stay PARKED per C633; the 0x20 status-record
branch stays PARKED per C630; the Training cross-record stage
stays unobservable per C629; the tick tail stays parked
after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a bound
rule landed with consumer acceptance; G4 remains PARTIAL
untouched (connected progression and ending open; this cycle
does not touch calculator/combat scope); G2 remains PARTIAL
with trigger_11 parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and children
before updates. No authoritative or legacy writes, no push,
no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2907** (RE-C638 closed PARTIAL at the hard
maximum of ten counted starts). Review baseline **2913**
(factual STATE high-water covered by the C639 r1 review;
r1 starts 2908-2913 preserved verbatim, all partial).
Revision 2 by `revise_approach`: same outcome, revised
target (complete the unexecuted decompile legs and bind the
per-record level source; drop the withdrawn 30->20 premise).
N = **4**, the workflow default min(6, 10-6) - the full
remaining ceiling. First possible start **2914**; review due
when the fourth start above 2913 is consumed (2917) or
earlier on acceptance/boundary. Cycle hard maximum 10 unique
starts; reached at 2917 if all four are used.

## Close rule

At the C639 r2 review the cycle closes in every outcome.
COMPLETED only if the appender characterization is completed
and the downstream comparison with its per-record level
source is bound (operands, writers, source named) reproducing
every retained point over the same produced rows, and the
port consumer reproduces the hand rule at the named level
points (L4 exclusion, L20 inclusion control, base sheet
unchanged, L19 where the rule speaks), with a product fix at
the implicated site only if a shown divergence over the same
produced rows required it. PARTIAL otherwise - the
characterization refuted with no appender bound, the level
source unbound after the bounded legs, or the only route
forward beyond the one conditional discriminator - level
dependence then stays a named boundary with the exclusion
table recorded, and the gate parks (reopening only on a
level source named by other static/runtime evidence). No
rival families beyond the decompiles and sources named here
(and the one conditional discriminator), no invented records,
no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
