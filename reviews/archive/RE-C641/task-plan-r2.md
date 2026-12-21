<!-- re-plan {"cycle_id":"RE-C641","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence, crafted-save computation half - C640 closed PARTIAL at ten counted starts (2918-2927, all partial; hard maximum reached) and RE-C641 r1 executed four counted starts (2928-2931, all partial, no port change): 2928 dumped the saved worn 0x14 rows of two L20 fixture saves (packed=0, no flag 0x08, row_applicable level-invariant) so the level-range gate never fires on those rows; 2929 showed the port-only con term 'word + level // 4' inert at L20 and directionally opposite at low levels; 2930 showed the group gate has no level term; 2931 showed load_item_stats(76) exposes no level bracket. The r1 review corrected the boundary claim: the planned hand-computation over the retained crafted level saves was substituted with L20 fixtures, so the pivot was evaluated at the wrong points, not exhausted","global_milestone":"G3","baseline_iteration":2927,"review_baseline":2931,"N":6,"latest_review":"reviews/review-RE-C641-r1.md"} -->
# RE-C641/G3 r2 - The level-4 worn-effect divergence, crafted-save computation half: hand-compute both gates over the produced rows of the retained crafted level saves at every retained point, then implement only the implicated site on a bound rule

[Review C641 r1](reviews/review-RE-C641-r1.md) · [Review C640 r2](reviews/review-RE-C640-r2.md) · [C640 closure](reviews/archive/RE-C640/closure.json) · [C641 r1 final plan](reviews/archive/RE-C641/task-plan-r1.md) · [C641 r1 preserved reports](reviews/archive/RE-C641/iteration-reports-before-revision.md) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py) · [Modifier eval](replay/modifier_eval.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C641 r1 executed four counted starts (2928-2931, all partial; no
port change).** 2928 dumped the full saved 0x14 worn rows of
`rl5-viewer-slot1.sav` and `ilon-turn-slot1.sav` (15 rows, refs 233, 6,
236, 76): packed = 0 and no flags bit 0x08 on every row, so
`row_applicable` is level-invariant there and the level-range gate
(FUN_1400dec0) never fires on worn rows; the only refusals are ref 76's
0x44 rows, refused at every level by the condition bit 0x04. 2929
showed the port-only con-gate term `word + level // 4` inert on those
L20 fixtures (refs 297/381 margins 8/7 vs maximum term 5) and raising
the requirement where it could matter - opposite to the L4 divergence;
the retained 2801 point (crafted L4 displayed con 10, 7+1 and 8+1 pass
yet both records natively excluded) refutes it as the explanation too.
2930 showed the group gate carries no level term (L20 margins 297 = 2,
381 = 3; level dependence could enter only via displayed stats).
2931 showed `load_item_stats(76)` exposes no level-bracket field. The
r1 review accepts these within scope but corrects the boundary claim:
the r1 plan's first leg named the retained crafted level saves
(`runs/re-2801-crafted-level4.sav`, `re-2802-crafted-L1.sav`,
`re-2804-crafted-L10.sav`, `re-2805-crafted-L15.sav`,
`re-2807-crafted-L18.sav`, `re-2808-crafted-L19.sav`, plus the L20
base), whose native sheets are retained evidence (2801: native L4
(8, 8, 20, 13, 9, 7, 11) = port base while `effective_stats` applies
worn rows (8, 10, 22, 14, 11, 9, 11); `hero_card.py` still carries
`word + level // 4` at lines 185/262) - that hand-computation was
substituted with L20 fixtures and a foreign-setup sweep, so the pivot
was evaluated at the wrong points, not exhausted. The 0x20
status-record branch stays PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after C631; trigger_11
PARKED per C628; capacity branch PARKED per C627, not mixed in;
product-level clock-gated template rows PARKED per C633. G3 and G4
remain PARTIAL (G4 untouched: no calculator/combat scope).

## Outcome

Hand-compute BOTH gates over the produced rows of the retained crafted
level saves at the retained points, bind or refute a rule against the
brackets BEFORE any implementation, then - only on a bound rule -
implement the implicated site with consumer acceptance in the same
outcome. N=6 (workflow default min(6, 10-4 counted starts) = the full
remaining ceiling; cycle baseline 2927 preserved, review baseline
2931). One coherent outcome; no preparation-only, scoping-only or
one-question-per-start starts; no re-tracing of the 2918-2931 resolver/
predicate/model chains (the named static arm runs only under leg 2(i));
no new rival families beyond the named legs; no formula fits; no
invented records; no use of the withdrawn 30->20 premise; the measured
relocation gate (`_group_gated_worn_mods`) is not conflated with effect
application - leg 1 must say for each gate which path (relocation vs
sheet-effect) its verdict would govern.

- **Crafted-save hand computation (first leg, offline).** For each
  retained crafted save (re-2801 L4, re-2802 L1, re-2804 L10,
  re-2805 L15, re-2807 L18, re-2808 L19) and the L20 base save, dump
  the produced worn/backpack rows for the refs the brackets speak to
  (worn 6, worn 76, backpack 297/381, and any other row contributing
  to a retained native tuple at that point), recording per row: full
  saved 0x14 fields where the row is a saved row, `_clothing_requirement`
  word, `_con_word`, `_group_requirement` (stat, need), and the exact
  `_displayed_con`/`_displayed_stat` with the candidate itself
  excluded. Evaluate, per row and point: gate C (sheet-effect con
  check `displayed_con >= word + level // 4`, as used in
  `effect_source_mods`/`_gated_worn_mods`) and gate G (group check
  `displayed_stat >= need`, as in `_group_requirement` consumers),
  separately for relocation and for sheet-effect application. Compare
  hand predictions against the retained native tuples/brackets (worn 6
  applies from [5,10], worn 76 from 19, backpack 297/381 from 20; L4
  native = base (8, 8, 20, 13, 9, 7, 11)) BEFORE any code change, with
  positive controls named (the known words/needs and the 2801 tuple).
  Separate present-but-excluded rows (76 at L4, proven present by 2907)
  from absent rows using retained rows with the population named,
  never the count-30 figure. This distinguishes "gate C, gate G, or a
  stated combination/path reading reproduces every bracket over the
  same produced rows" from "both gates refuted at the divergence
  points". Crafted saves are XP-edited fixtures: they prove gate
  arithmetic over their produced rows against their retained native
  sheets, not fresh-hero native parity - claims stay within that scope.
- **Exactly one discriminating leg (only if leg 1 leaves a named
  material rival).** Choose by the rival leg 1 names; only one runs:
  (i) static - read the one named sheet-summation arm the C639 chain
  isolated (FUN_140549a0's table-loop return into FUN_1404f980's
  IDSPEC arm), bounded to the comparison operands it makes for the
  effects/refs leg 1 leaves unexplained, hand-computed at the same
  retained points; no re-tracing of the 2918-2931 chains.
  (ii) native - ONE bounded session on the crafted L4 save through
  the proven recipe (pid from the process list, in-band picker click
  (175,230), SPACE,SPACE intro dismissal, I x4 with settle 15 s,
  sheet-open verified against a gameplay frame before relying on
  hits, clean detach, WM_CLOSE of owned processes only, verified
  reset), where leg 1 pre-registers the NEW observable the session
  must deliver (e.g. same-session native tuple plus manager-entry
  rows for worn 6: present-but-excluded vs absent, with displayed
  stats) - re-obtaining the retained 2801 sheet alone is not a
  discriminator. Runtime scope derives afresh from AGENTS.md and the
  live STATE mode at begin; no inherited launch cap or offline-only
  limit is carried as policy, and the session runs only to
  discriminate the rival named.
- **Conditional implementation (only on a bound rule).** If leg 1
  (or leg 2) binds a rule reproducing every retained bracket over the
  same produced rows: fix the implicated site only (the sheet-effect
  path in `effect_source_mods` and, only if the bound rule implicates
  the worn path, `_gated_worn_mods`/`effective_stats` worn-sum;
  `_group_gated_worn_mods` untouched unless the checks are proven
  identical; retain flags/packed in `_load_hero_group_mods` only if a
  bound consumer needs the fields, migrating every caller of any
  changed tuple shape in the same pass - no shim), pinned by a
  failing-then-passing consumer test asserting the native tuples at
  L4 (8, 8, 20, 13, 9, 7, 11), L19 (8, 12, 20, 14, 9, 9, 11) where the
  rule speaks, the L20 inclusion control, and base slot1 unchanged,
  plus a save-corpus case. Hand computation is the basis; port output
  is the cross-check. Missing assertions are completed in this same
  pass. If the port already matches the bound rule everywhere, no
  formula change lands and the acceptance pin is the result.
- **Contingency.** Material-change completion only (e.g. fix
  acceptance after a discriminator leg, or a changed-method retry of a
  recorded failed leg). If unused, starts are surrendered and review
  is requested early on acceptance or on the proven boundary instead
  of inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Runtime scope derives afresh from AGENTS.md and the live STATE
   mode: the first leg is offline; at most one bounded native
   discriminator (conditional leg 2(ii), only on the condition above)
   is planned. No inherited launch cap or offline-only limit from any
   earlier cycle is carried as policy.
2. Crafted-save hand computation; conditional discriminating leg;
   conditional implementation with consumer acceptance; contingency.
   Script, harness and in-session fixes live inside the start that
   uses them. Legs may span starts when the computation/implementation
   requires it; starts are not quotas per question.
3. Early review on acceptance, on a refuted crafted-save
   characterization that materially invalidates the route, or on the
   proven boundary (both gates and the one discriminating leg
   exhausted without a bind); in any case after the sixth start above
   2931 (2937), when the interval budget N=6 is spent and the cycle
   hard maximum of 10 counted starts is reached. The r2 review then
   closes the cycle in every outcome; no outcome extends RE-C641
   further.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the leg evidence. Crafted-save computations
claim only gate arithmetic over the produced rows of those retained
saves against their retained native sheets; the 2903/2907 live reads
are native observations of bounded scope and support no parity claim
by themselves. The withdrawn 30->20 composition premise supports
nothing. Limits carried stand: relocation trigger-time stays a named
boundary (C617 stop rule - effect application is not relocation
timing); exemplar-based class model (classes 9/15/17 and header 8
beyond 918 unmeasured); dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per C627 and is not
this divergence; product-level clock-gated template rows stay PARKED
per C633; the 0x20 status-record branch stays PARKED per C630; the
Training cross-record stage stays unobservable per C629; the tick tail
stays parked after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a bound rule landed
with consumer acceptance; G4 remains PARTIAL untouched (connected
progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2927** (RE-C640 closed PARTIAL at the hard maximum of
ten counted starts, 2918-2927; review baseline for r1 was 2927).
Revision 2 (r1 executed 2928-2931, all partial, preserved verbatim).
Review baseline **2931** (factual STATE high-water covered by the
C641 r1 review). N = **6**, the workflow default
min(6, 10-4 counted starts) - the full remaining ceiling. First
possible start **2932**; review due when the sixth start above 2931 is
consumed (2937) or earlier on acceptance/boundary. Cycle hard maximum
10 unique starts; the r2 review closes the cycle in every outcome.

## Close rule

COMPLETED only if a gate rule is bound over the same produced rows of
the retained crafted saves (gate C, gate G, a stated combination/path
reading, or the one discriminating leg's named operand) reproducing
every retained bracket (worn 6 from [5,10], worn 76 from 19, backpack
297/381 from 20), and the port consumer reproduces the hand rule at
the named level points (L4 exclusion, L19/L20 inclusion where the rule
speaks, base sheet unchanged), with the implicated-site fix landed if
a shown divergence over the same produced rows required it. PARTIAL
otherwise - both gates refuted at the divergence points and the one
discriminating leg exhausted without a bind, or the only route forward
is beyond it - level dependence then stays a named boundary with the
exclusion table and the computed margins recorded, and the gate parks
(reopening only on a level source named by other static/runtime
evidence). No rival families beyond the named legs, no invented
records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
