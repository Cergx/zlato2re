<!-- re-plan {"cycle_id":"RE-C641","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence, worn-model fix half - C640 closed PARTIAL at ten counted starts (2918-2923 r1 + 2924-2927 r2, all partial; hard maximum reached): r2 corrected 2922 (FUN_1400dec0 is the level-range gate already decoded in the port as row_applicable), refuted template flags as its source (9 gated templates, zero level nibbles), and showed _load_hero_group_mods drops flags/packed so the gate is unrepresentable on worn records; the sheet stat summation and per-record required-level source stayed unbound and no port change landed","global_milestone":"G3","baseline_iteration":2927,"review_baseline":2927,"N":6,"latest_review":"reviews/review-RE-C640-r2.md"} -->
# RE-C641/G3 r1 - The level-4 worn-effect divergence, worn-model fix half: dump the saved flags/packed fields and hand-compute row_applicable at the retained points, then implement only the implicated site with consumer acceptance

[Review C640 r2](reviews/review-RE-C640-r2.md) · [Review C640 r1](reviews/review-RE-C640-r1.md) · [C640 closure](reviews/archive/RE-C640/closure.json) · [C640 r2 final plan](reviews/archive/RE-C640/task-plan-r2.md) · [C640 reports](reviews/archive/RE-C640/iteration-reports.md) · [Modifier eval](replay/modifier_eval.py) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C640 executed ten counted starts (2918-2927, all partial; no port
change) and closed PARTIAL at the hard maximum.** r1 read
FUN_1404f980's arms with no hero-level comparison found in the regions
read and censused 85 triple-field functions without discriminating the
sheet stat summation. r2 lost the planned summation filter (2924: the
retained 0x48 census log has 128 references and 0 store markers), then
corrected 2922 (2925: FUN_1400dec0 is the LEVEL-RANGE gate - flags 0x08,
packed min/max level+sublevel nibbles - already decoded in the port as
`replay/modifier_eval.py row_applicable` and
`replay/hero_effective.py`; the time-window reading is superseded),
refuted the template-level-range source (2926: all 9 gated accessory
templates 5,16,35,76,89,213,216,225,239 carry flags
0x41/0x42/0x44/0x81/0x84 with zero level nibbles and no 0x08 bit), and
consolidated the structural port defect (2927:
`save_reader._load_hero_group_mods` reads only `'<Ii'` - (effect,
amount) - from each 0x14-byte saved record, discarding flags/packed at
+8/+12; template rows assert the fourth word 0 in
`item_stats._accessory_template_mods`). So the level-range gate is
structurally unrepresentable on worn records in the port. The L4 port
divergence stands shown and unbound (C634: base = native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11); `hero_card.py` still carries
`word + level // 4` at lines 185/262). The 0x20 status-record branch
stays PARKED per C630; Training cross-record stage unobservable per
C629; tick tail parked after C631; trigger_11 PARKED per C628; capacity
branch PARKED per C627, not mixed in; product-level clock-gated
template rows PARKED per C633. G3 and G4 remain PARTIAL (G4 untouched:
no calculator/combat scope).

## Outcome

Dump the full saved 0x14 record fields (effect, amount, flags, packed,
fifth word) for the worn/backpack rows that matter, hand-compute
`row_applicable` at the retained points BEFORE any implementation, then
- only on a bound rule - implement the implicated site (retain
flags/packed, split template vs saved rows, route saved worn records
through the gate) with consumer acceptance in the same outcome. N=6
(workflow default for a new ordinary interval); cycle baseline 2927,
review baseline 2927. One coherent outcome; no preparation-only,
scoping-only or one-question-per-start starts; no re-tracing of the
2918-2927 resolver/predicate/model chains (FUN_1404f980 reads only if
the dump names them again); no new rival families beyond the named
in-plan pivot; no formula fits; no invented records; no use of the
withdrawn 30->20 premise; the measured relocation gate
(`_group_gated_worn_mods`) is not conflated with effect application.

- **Saved-field dump and hand computation (first leg, offline).**
  Read the full 0x14 records behind `load_hero_worn_mods` /
  `_load_hero_group_mods(world, 1)` (backpack) for refs 6, 76, 297, 381
  from the retained level saves (the crafted L1/L4/L10/L15/L18/L19/L20
  saves behind the C619/C634 brackets), and record (effect, amount,
  flags, packed, fifth word) per row. Hand-compute `row_applicable`
  (with the hero level/sublevel source named) at every retained point
  BEFORE any code change, using the exact `_displayed_con` (candidate
  excluded) - this closes the recomputation owed since 2909. The
  encoding tension is the discriminator: the packed level nibbles are
  4-bit (max 15), while the brackets are worn 6 from [5,10], worn 76
  from 19, backpack 297/381 from 20 - so the dump must show how (or
  whether) the saved fields encode those thresholds (0x08 bit set?
  packed values? sublevel carrying high bits? a different operand?).
  Separate present-but-excluded rows (76 at L4, proven present by
  2907) from absent rows (e.g. 297 at L19) using retained rows with
  the population named, never the count-30 figure.
- **Conditional implementation (exactly one branch, decided by the
  dump).**
  (i) If the saved fields bind a rule that reproduces every retained
  bracket over the same produced rows: retain flags/packed in
  `_load_hero_group_mods` (full 0x14 rows), split template vs saved
  rows (template rows keep the subtype-1 filter with packed 0 - 2926
  refuted them as gate carriers), route saved worn records through
  `row_applicable` in the implicated hero_card consumers
  (`effective_stats`/`effect_totals` worn-sum path and, only if the
  bound rule implicates it, `_gated_worn_mods`; `effect_source_mods`
  backpack leg only for the refs/rows the rule actually speaks to;
  `_group_gated_worn_mods` untouched unless the checks are proven
  identical), updating EVERY caller of the changed tuple shape
  (save_reader consumers, hero_card, input_play saved view) in the
  same pass. Pin with a failing-then-passing consumer test asserting
  the native tuples at L4 (8, 8, 20, 13, 9, 7, 11), L19
  (8, 12, 20, 14, 9, 9, 11) where the rule speaks, the L20 inclusion
  control, and base slot1 unchanged, plus a save-corpus case.
  Hand computation is the basis; port output is the cross-check.
  Missing assertions are completed in this same pass. If the port
  already matches the bound rule everywhere once the fields are
  retained, no formula change lands and the acceptance pin is the
  result.
  (ii) If the dump REFUTES the level-range-on-saved-rows reading for
  these refs (0x08 absent on the relevant rows, or the nibble encoding
  cannot express 19/20 under any named operand reading): the in-plan
  pivot is the requirement words props[11..17] of the worn items
  (named in 2926's next step) - bind or refute a requirement-word
  source against the same brackets over the same produced rows, with
  the positive control (the known word values) named. Retaining
  flags/packed in the reader is still landed only if a bound consumer
  needs the fields; otherwise the model drop stays a recorded defect
  with no speculative routing.
  (iii) Only if the offline legs leave a named material rival they
  cannot separate (e.g. packed values transformed at runtime between
  save and sheet): ONE bounded native discriminator through the proven
  recipe (pid from the process list, in-band picker click (175,230),
  SPACE,SPACE intro dismissal, I x4 with settle 15 s, sheet-open
  verified against a gameplay frame before relying on hits, same-hit
  container/ctx dump, firing positive control, clean detach, WM_CLOSE
  of owned processes only, verified reset). Runtime scope derives
  afresh from AGENTS.md and the live STATE mode at begin; no inherited
  launch cap or offline-only limit is carried as policy, and the
  session runs only to discriminate the rival named.
- **Contingency.** Material-change completion only (e.g. fix
  acceptance after a discriminator leg, or a changed-method retry of a
  recorded failed leg). If unused, starts are surrendered and review
  is requested early on acceptance or on the proven boundary instead
  of inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Runtime scope derives afresh from AGENTS.md and the live STATE
   mode: the first legs are offline; at most one bounded native
   discriminator (conditional leg iii, only on the condition above)
   is planned. No inherited launch cap or offline-only limit from any
   earlier cycle is carried as policy.
2. Saved-field dump + hand computation; conditional implementation
   branch (i)/(ii) with consumer acceptance, or conditional
   discriminator; contingency. Script, harness and in-session fixes
   live inside the start that uses them. Legs may span starts when the
   dump/implementation requires it; starts are not quotas per
   question. The tuple-shape change, if landed, migrates every caller
   in the same pass - no shim keeping the old (effect, amount) shape
   for worn rows.
3. Early review on acceptance, on a refuted dump characterization that
   materially invalidates the route, or on the proven boundary
   (saved fields and requirement words both unbindable after the
   bounded legs); in any case after the sixth start above 2927
   (2933), when the interval budget N=6 is spent.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the leg evidence. Offline dumps claim only
the retained saves read; the 2903/2907 live reads are native
observations of bounded scope and support no parity claim by
themselves. The withdrawn 30->20 composition premise supports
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
ten counted starts, 2918-2927; review baseline 2927). Revision 1.
N = **6**, the workflow default for a new ordinary interval. First
possible start **2928**; review due when the sixth start above 2927 is
consumed (2933) or earlier on acceptance/boundary. Cycle hard maximum
10 unique starts.

## Close rule

COMPLETED only if a level/requirement rule is bound over the same
produced rows (saved flags/packed via row_applicable, or the pivot
requirement-word source) reproducing every retained bracket (worn 6
from [5,10], worn 76 from 19, backpack 297/381 from 20), and the port
consumer reproduces the hand rule at the named level points (L4
exclusion, L19/L20 inclusion where the rule speaks, base sheet
unchanged), with the implicated-site fix landed if a shown divergence
over the same produced rows required it. PARTIAL otherwise - the dump
refutes both named sources after the bounded legs, or the only route
forward is beyond the one conditional discriminator - level dependence
then stays a named boundary with the exclusion table and the dumped
fields recorded, and the gate parks (reopening only on a level source
named by other static/runtime evidence). No rival families beyond the
dump, the named pivot and the one conditional discriminator, no
invented records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
