<!-- re-plan {"cycle_id":"RE-C639","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence, downstream half - C638 bound the population appender FUN_14050dd0 (r2 review correction: stride-0x14 appends via param_1 = this+0x40 into owner +0x44/+0x48/+0x4c, contrary to the recorded 2904-2906 reads) and proved ref 76 populated-but-excluded at L4, so C639 re-verifies the appender in srv_p3, binds the downstream requirement/level comparison, and fixes the implicated consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2907,"review_baseline":2907,"N":6,"latest_review":"reviews/review-RE-C638-r2.md"} -->
# RE-C639 r1/G3 - The level-4 worn-effect divergence, downstream half: re-verify the bound appender, bind the consumer comparison, then the fix only on a bound rule

[Review C638 r2](reviews/review-RE-C638-r2.md) · [Review C638 r1](reviews/review-RE-C638-r1.md) · [C638 closure](reviews/archive/RE-C638/closure.json) · [C638 r2 final plan](reviews/archive/RE-C638/task-plan-r2.md) · [C638 reports](reviews/archive/RE-C638/iteration-reports.md) · [C637 closure](reviews/archive/RE-C637/closure.json) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C638 closed PARTIAL at ten counted starts (2897-2902 +
2904-2907, all partial; disclosed outside-ledger 2903 not
counted; hard maximum reached).** r1 proved the in-band
picker route (2897) and the disclosed capture bound the
live owner vtable 0x140928c0, slot 0x10 = FUN_14050dd0
(2903, container inline - 2880 corrected). r2 executed the
slot-0x10 decompile (2904), an owner-vtable census (2905)
and a boundary synthesis (2906) whose recorded conclusions
the r2 review CORRECTS after independently re-reading the
retained decompile (`runs/re-2904-ghidra.log`) and the 2880
dispatch form: FUN_14050dd0 appends stride-0x14 records
through its argument param_1 = this+0x40 (param_1+4/+8/+0xc
= owner +0x44/+0x48/+0x4c, grow via FUN_14058654, source
records from the DAT_14088dc4 tables indexed by this+0x14,
with a field+8 bit-0x20 / field+0xc-low16 skip branch), so
the appender is bound statically - pending this cycle's
first-leg re-verification - and the "not virtual /
load-time direct writer" inference and the writer-watch
reopen condition are superseded. 2907's discriminator
(reviewer-confirmed at hits.jsonl line 55, count 20, r14 =
15:50:68:0:-1) proves ref 76's row IS populated at L4 while
the native sheet excludes it: for 76 the exclusion is
downstream of population. The downstream requirement/
level comparison, the 30->20 composition change (297
absent at L19 per C622), and the appender's source-list
provenance remain unbound; no port change landed (C634 L4
divergence stands: base = native (8, 8, 20, 13, 9, 7, 11),
`effective_stats` applies worn rows (8, 10, 22, 14, 11, 9,
11)). The 0x20 status-record branch stays PARKED per C630
(the source-record 0x20 test inside FUN_14050dd0 is a
different site and does not reopen it); the Training
cross-record stage stays unobservable per C629; the tick
tail stays parked after C631; trigger_11 stays PARKED per
C628; the capacity branch stays PARKED per C627 and is not
mixed into this divergence; product-level clock-gated
template rows stay PARKED per C633. G3 and G4 remain
PARTIAL (G4 untouched by C637-C639: no calculator/combat
scope).

## Outcome

Bind the downstream comparison that excludes a populated
ref-76 row from the L4 native sheet, separate
population-excluded refs (297 at L19; the 30->20 composition
change) from downstream-excluded ones, then - only on a
bound rule - fix the implicated port consumer at the named
level points. Re-verify the review-corrected appender bind
first (the correction rests on retained logs, not a fresh
srv_p3 decompile). N=6 (workflow default min(6, 10-0)):
appender re-verification characterisation, downstream
predicate bind, one conditional native discriminator only
if a material rival remains, conditional fix/acceptance,
contingency. No preparation-only, scoping-only or
one-question-per-start diagnosis starts; harness and
delivery fixes live inside the start that uses them. No
further static setter-form census (the 2881-2882 scans and
the 2888 refutation stand for their executed scopes under
the retired sub-object premise and are not re-run), no
formula fits against unrefuted rivals, no invented
records, no direct seeding as acceptance, no gate
widening, and the separate measured group-relocation gate
(`_group_gated_worn_mods`) is not conflated with effect
application.

- **Appender re-verification (first start, 2908, static).**
  Re-decompile FUN_14050dd0 in srv_p3 (Client.dll only on a
  named xref from a named candidate, reason recorded) and
  confirm or correct the r2-review reading against named
  positive controls: the FUN_14007e20 dispatch argument
  form ((int)this + 0x40), the param_1-relative
  base/count/mask offsets (+4/+8/+0xc), the stride-0x14
  five-dword record writes, the FUN_14058654 grow call,
  and the mask-bit set. Characterize completely: source
  record provenance (the DAT_14088dc4+0x2564/+0x2568 tables
  and the this+0x14 index bit test; source array at
  record+0x110c, count at +0x14f4), the skip branch
  (source field+8 bit 0x20 set AND field+0xc low16 == 0 ->
  skip; else append), count/mask semantics (bit-count vs
  record count at owner +0x48), and which refs the
  membership/source side can exclude at population (the
  297-at-L19 / 30->20 question) insofar as the decompile
  shows it. Record per claim whether it confirms,
  corrects or leaves open the r2-review reading; exclusions
  claim only their decompiled scope with the positive
  control named. If this leg refutes the correction, the
  appender returns to unbound and the legs below re-plan
  around the refutation (early review if the route is
  materially invalidated).
- **Downstream predicate bind (second start, 2909, static).**
  Bind where a populated row is excluded from the sheet
  totals: decompile the consumer path the evidence names -
  the manager FUN_14007fb0 iteration over the container
  (+0x44/+0x48/+0x4c) and its FUN_1400dec0 gate per record,
  the C621 predicate operands (sheet +0x2c/+0x30/+0x3c,
  flag bits + packed nibble window) with their writers and
  the level/clock source, and any aggregation site the
  decompiles name instead - against the corrected
  controls. Hand-compute predictions at the retained
  points (L1, L4, L10, L15, L18, L19, L20 native sheets;
  worn 6 from [5,10], worn 76 from 19, backpack 297/381
  from 20 per C634 rejoin) BEFORE any fit: a bound rule
  must separate population-excluded rows (absent from the
  count-20 L19 list, e.g. 297) from downstream-excluded
  rows (present at L4, e.g. 76) and reproduce every
  retained point over the same produced rows. Record
  operands, writers, level source, and the exact site
  (port-implicated consumer) per candidate.
- **Conditional native discriminator (2910; only if static
  legs leave a material rival).** Exactly when the two
  static legs cannot separate a named rival (e.g. which
  operand the comparison reads at runtime, or population
  timing/composition at L20 vs L4), run ONE bounded native
  session through the proven recipe: pid from the process
  list (no readiness line), in-band picker click (175,230),
  SPACE,SPACE intro dismissal, I x4 with settle 15 s,
  sheet-open verified against a gameplay frame before
  relying on hits, same-hit container dump (count, array
  rows) and owner vtable RVA 0x140928c0 expected; if the
  rival is population timing, arm the writer-watch BEFORE
  a load (F9 reload with the sheet open and the watch
  armed, or pre-load attach) with a firing positive
  control (count change during population). Record raw
  fields and normalised RVAs, clean detach, close only
  owned processes (WM_CLOSE), verified reset. Runtime
  scope derives afresh from AGENTS.md and the live STATE
  mode at begin; no inherited launch cap or offline-only
  limit is carried as policy, and the session runs only
  if the static legs name the rival it discriminates. If
  no rival remains, this start is the fix leg and the
  legs below shift up.
- **Defect fix / acceptance (next start after the bind;
  conditional).** Only on a bound rule: hand-compute the
  rule's predictions at the retained points first. If it
  shows the port mispredicting any retained point over the
  same produced rows, fix the implicated site only - the
  sheet-effect gate in `hero_card.py` (`effect_source_mods`
  and, only if the bound rule implicates the worn path,
  `_gated_worn_mods`; `_group_gated_worn_mods` untouched
  unless the bound rule proves the checks identical) -
  pinned by a failing-then-passing consumer test asserting
  the native tuple at the L4 exclusion point
  (8, 8, 20, 13, 9, 7, 11), the L20 inclusion control, the
  base slot1 sheet unchanged, and the L19 point
  (8, 12, 20, 14, 9, 9, 11) where the bound rule speaks to
  it. Hand computation from the bound rule is the basis;
  port output is the cross-check. If the port already
  matches the bound rule everywhere, no product change
  lands and the acceptance pin is the result. A missing
  assertion, another window size or a quiet comparison is
  completed in this same acceptance pass, not deferred to
  a new start.
- **Contingency (remaining starts).** One material-change
  confirmation/retry only if needed (e.g. a changed-method
  retry of a recorded failed leg). If unused, the starts
  are surrendered and review is requested early on
  acceptance or on the proven boundary instead of inventing
  work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode: 2908-2909 are static; at most one
   bounded native discriminator session (2910, only on the
   condition above) is planned. No inherited launch cap or
   offline-only limit from any earlier cycle is carried as
   policy.
2. Appender re-verification (2908); downstream predicate
   bind (2909); conditional discriminator (2910);
   conditional fix/acceptance (next); the remaining starts
   are contingency only, surrendered if unused. No
   preparation-only or scoping-only starts: script, harness
   and in-session fixes live inside the start that uses
   them.
3. Early review on acceptance, on a refuted correction
   that materially invalidates the route, or on the proven
   boundary (predicate unbindable after the bounded legs);
   in any case after the sixth start above 2907 (2913).
   Unused starts surrendered. At the r1 review the
   strategist decides extend / revise / close under the
   workflow; this plan does not pre-register a close in
   every outcome.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py`
(the crafted-fixture sheet/gate pins),
`python tests/test_item_stats.py` (template rows and words),
plus `python tools/validate_evidence.py` and workflow status
for the leg evidence. Static decompiles claim only their
decompiled scope with the positive control named; the 2903/
2907 live reads are native observations of bounded scope
(one live instance each) and support no parity claim by
themselves. No native draw, turn or frame beyond the
retained sheet frames is claimed. Limits carried stand:
relocation trigger-time stays a named boundary (C617 stop
rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8
beyond 918 unmeasured); dexterity/attention failing records
remain sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level clock-gated
template rows stay PARKED per C633; the 0x20 status-record
branch stays PARKED per C630; the Training cross-record
stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628. G3
remains PARTIAL after this cycle in every outcome short of
a bound rule landed with consumer acceptance; G4 remains
PARTIAL untouched (connected progression and ending open;
this cycle does not touch calculator/combat scope); G2
remains PARTIAL with trigger_11 parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2907** (RE-C638 closed PARTIAL at the hard
maximum of ten counted starts: 2897-2902 + 2904-2907, all
partial, plus disclosed outside-ledger 2903). Review
baseline **2907** (factual STATE high-water covered by the
C638 r2 review). N = **6**, the workflow default
min(6, 10-0) for a fresh cycle. First possible start
**2908**; review due when the sixth start above 2907 is
consumed (2913) or earlier on acceptance/boundary. Cycle
hard maximum 10 unique starts.

## Close rule

At the C639 r1 review the strategist decides extend /
revise / close under the workflow. COMPLETED only if the
re-verified appender characterization and the bound
downstream comparison are established (operands, writers,
level source named) and the port consumer reproduces the
hand rule at the named level points (the L4 exclusion
point and the L20 inclusion control, base sheet unchanged,
L19 where the rule speaks), with a product fix at the
implicated site only if a shown divergence over the same
produced rows required it. PARTIAL if the correction is
refuted and no appender binds, if the comparison operands
stay unbound after the bounded legs, or if the only route
forward is runtime evidence beyond the planned conditional
discriminator - level dependence then stays a named
boundary with the exclusion table recorded, and the gate
parks (reopening only on a writer/predicate named by other
runtime evidence or a population writer-watch with firing
positive control during population). No further gate hunt
beyond the decompiles the evidence names (and the one
conditional discriminator), no invented records, no
formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
