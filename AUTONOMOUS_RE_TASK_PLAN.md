<!-- re-plan {"cycle_id":"RE-C642","revision":1,"status":"active","type":"product integration: run the pre-registered L4 worn-exclusion discriminator, then implement only the implicated site on a bound rule - RE-C641 closed PARTIAL at nine counted starts (2928-2931 r1 + 2932-2936 r2, all partial, one ceiling start surrendered): both ported gates refuted at L4, native applies zero worn rows at L4 while the port adds con+2/int+1/luck+2, props[11] level word refuted universally, header route contaminated; a 3-variant discriminator was crafted, verified and pre-registered (runs/re-2936/) but NOT run. This cycle runs it under its fixed decision table and fixes only on a bound rule.","global_milestone":"G3","baseline_iteration":2936,"review_baseline":2936,"N":6,"latest_review":"reviews/review-RE-C641-r2.md"} -->
# RE-C642/G3 - The level-4 worn-effect divergence, native discriminator half: run the pre-registered 3-variant probe, decide per-item vs container refusal by the fixed table, then implement only the implicated site on a bound rule

[Review C641 r2](reviews/review-RE-C641-r2.md) · [Review C641 r1](reviews/review-RE-C641-r1.md) · [C641 closure](reviews/archive/RE-C641/closure.json) · [C641 r2 final plan](reviews/archive/RE-C641/task-plan-r2.md) · [C641 reports](reviews/archive/RE-C641/iteration-reports.md) · [Discriminator prep](evidence/rl5-c641-preregistered-l4-discriminator-20261221.json) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py) · [Modifier eval](replay/modifier_eval.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C641 closed PARTIAL at revision 2 with nine counted starts
(2928-2931 r1 + 2932-2936 r2, all partial; one ceiling start
surrendered under the r2 close rule).** r1: the dumped L20 worn rows
carry packed = 0 / no 0x08 (the level-range gate never fires there),
the con term `word + level // 4` is inert at L20 and opposite at low
levels, the group gate has no level term, and templates expose no
bracket. r2 executed the crafted-save computation r1 had substituted:
MEASURED on `runs/re-2801-crafted-level4.sav`, the native L4 sheet
(8, 8, 20, 13, 9, 7, 11) equals the raw base stats - zero worn rows
applied - while the port adds con+2/int+1/luck+2 and all three ported
gates pass, so the exclusion is outside every gate the port models.
props[10] = con word and props[14] = group con need over 10
templates; "props[11] = required level" is refuted as a universal
word (702: props[11] = 1 yet absent at L4; 297 = 10 and 381 = 1
contradict their backpack brackets from 20), though it coincides for
76 (=19) and 6 (=7) - a coincidence to be separated by observation,
not by further word-fitting. The owner-header route closed as
contaminated (2934/2935). 2936 crafted, verified by re-read and
pre-registered the discriminator this cycle runs: v1-only-702 (port
= base), v2-only-76 (port = luck 9), v3-702-76 (port = v2), in
`runs/re-2936/` with sha256 ed1c61f5… / 036f3b25… / c6007dc7…
(`runs/re-2936/variants-readback.json`). No port change landed
(`hero_card.py` `word + level // 4` unchanged at lines 185/262). The
0x20 status-record branch stays PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after C631; trigger_11
PARKED per C628; capacity branch PARKED per C627, not mixed in;
product-level clock-gated template rows PARKED per C633. G3 and G4
remain PARTIAL (G4 untouched: no calculator/combat scope).

## Outcome

Run the pre-registered 3-variant native discriminator under its fixed
decision table, bind per-item vs container-level exclusion (or refute
both on the readouts), then - only on a bound rule - implement the
implicated site with consumer acceptance in the same outcome. N=6
(workflow default); cycle baseline 2936, review baseline 2936. One
coherent outcome; no re-preparation of the 2936 variants (re-derive
only if a hash check fails, from the same recipe, and record it); no
re-tracing of the 2918-2936 static chains; no new rival families
beyond the named branches; no formula fits; no invented records; no
use of the withdrawn 30->20 premise; the relocation gate
(`_group_gated_worn_mods`) is not conflated with sheet-effect
application - the verdict must say which path (relocation vs
sheet-effect) the bound rule governs.

- **Pre-registered probe (first leg, native).** Verify the three
  variant hashes against `runs/re-2936/variants-readback.json` before
  any launch. Run ONE native load per variant through the proven
  recipe (pid from the process list, in-band picker click (175,230),
  SPACE,SPACE intro dismissal, I x4 with settle 15 s, sheet-open
  verified against a gameplay frame before relying on hits, sheet
  readout captured per variant, clean detach, WM_CLOSE of owned
  processes only, verified reset to baseline). Decide ONLY by the
  table fixed in 2936, never by eyeballing: native v2 luck 9 + v3
  luck 7 (base) -> H2 container poisoning (one ineligible record
  drops the whole worn set); v3 luck 9 -> H1 per-item exclusion;
  v2 base (luck 7) -> 76 alone is ineligible at L4 and the
  container question needs the named branch below. Full sheet tuples
  per variant are recorded, not only luck. Runtime scope derives
  afresh from AGENTS.md and the live STATE mode at begin; no inherited
  launch cap or offline-only limit is carried as policy. The session
  runs only to discriminate the named rival; a delivery failure is
  recorded as such and retried only after a material method change
  inside the same outcome.
- **Named branch (only if v2 reads base).** Craft exactly one
  additional variant carrying an item eligible alone at L4 alongside
  the ineligible 76 (the table's named next step), verify by re-read,
  predict with `effective_stats` before the load, and run the same
  one-load native readout. This separates "76 drops alone" from "76
  poisons the container" when 76 alone shows nothing. No other new
  variants.
- **Conditional implementation (only on a bound rule).** If the probe
  (or its named branch) binds a rule reproducing the retained
  brackets over the same produced rows: fix the implicated site only
  (per-item: the sheet-effect gate in `effect_source_mods`, and the
  worn path in `_gated_worn_mods`/`effective_stats` only if the bound
  rule implicates it; container: the worn-set application point the
  readout implicates; `_group_gated_worn_mods` untouched unless the
  checks are proven identical; retain flags/packed in
  `_load_hero_group_mods` only if a bound consumer needs the fields,
  migrating every caller of any changed tuple shape in the same pass
  - no shim), pinned by a failing-then-passing consumer test asserting
  the native tuples at L4 (8, 8, 20, 13, 9, 7, 11), L19 (8, 12, 20, 14,
  9, 9, 11) where the rule speaks, the L20 inclusion control, and base
  slot1 unchanged, plus a save-corpus case. Hand computation over the
  produced rows is the basis; port output is the cross-check. Missing
  assertions are completed in this same pass. If the port already
  matches the bound rule everywhere, no formula change lands and the
  acceptance pin is the result.
- **Contingency.** Material-change completion only (e.g. fix
  acceptance after the probe, or a changed-method retry of a recorded
  failed delivery). If unused, starts are surrendered and review is
  requested early on acceptance or on the proven boundary instead of
  inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Runtime scope derives afresh from AGENTS.md and the live STATE
   mode: the probe is at most three native loads (plus the one named
   branch load only on the v2-base outcome). No inherited launch cap
   or offline-only limit from any earlier cycle is carried as policy.
2. Probe execution; named branch only on its condition; conditional
   implementation with consumer acceptance; contingency. Script,
   harness and in-session fixes live inside the start that uses them.
   Legs may span starts when the probe/implementation requires it;
   starts are not quotas per question, and the three variant loads are
   one leg of one outcome, not three objectives.
3. Early review on acceptance, on a delivery failure that materially
   invalidates the route, or on the proven boundary (probe and its
   named branch exhausted without a bind); in any case after the
   sixth start above 2936 (2942), when the interval budget N=6 is
   spent. Unused starts are surrendered at acceptance/boundary.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the probe evidence. Crafted-variant readouts
claim only the native sheet behaviour of those retained saves at L4;
they do not by themselves prove fresh-hero parity, and no parity
claim is made for levels the probe does not read. The withdrawn
30->20 composition premise supports nothing. Limits carried stand:
relocation trigger-time stays a named boundary (C617 stop rule -
effect application is not relocation timing); exemplar-based class
model (classes 9/15/17 and header 8 beyond 918 unmeasured);
dexterity/attention failing records remain sheet-vacuous; the
capacity branch stays PARKED per C627 and is not this divergence;
product-level clock-gated template rows stay PARKED per C633; the
0x20 status-record branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a bound rule landed
with consumer acceptance; G4 remains PARTIAL untouched (connected
progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2936** (RE-C641 closed PARTIAL at nine counted
starts, 2928-2936, all partial; one ceiling start surrendered).
Review baseline **2936** (factual STATE high-water covered by the
C641 r2 review). N = **6**, the workflow default. First possible
start **2937**; review due when the sixth start above 2936 is
consumed (2942) or earlier on acceptance/boundary. Cycle hard maximum
10 unique starts.

## Close rule

COMPLETED only if the probe (or its named branch) binds a rule -
per-item exclusion, container-level refusal, or a stated owner
property the readouts name - reproducing every retained bracket the
rule speaks to over the same produced rows (worn 6 from [5,10], worn
76 from 19, backpack 297/381 from 20), and the port consumer
reproduces the hand rule at the named level points (L4 exclusion,
L19/L20 inclusion where the rule speaks, base sheet unchanged), with
the implicated-site fix landed if a shown divergence over the same
produced rows required it. PARTIAL otherwise - the probe and its
named branch exhausted without a bind, or the only route forward is
beyond them - level dependence then stays a named boundary with the
variant readouts and the computed margins recorded, and the gate
parks (reopening only on a level source named by other
static/runtime evidence). No rival families beyond the named legs,
no invented records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
