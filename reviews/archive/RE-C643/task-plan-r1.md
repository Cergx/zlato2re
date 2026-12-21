<!-- re-plan {"cycle_id":"RE-C643","revision":1,"status":"active","type":"product integration: execute the four pre-registered native L15/L6 worn-exclusion loads (v7 control + v6 H_a/H_b discriminator first, then v8/v10 threshold pins) in the owner session, bind per-item vs container-level exclusion or record the proven boundary, then implement only the implicated site on a bound rule - RE-C642 closed PARTIAL at nine counted starts (2937-2942 r1 + 2943-2945 r2, all partial, one ceiling start surrendered under its r2 close rule): variants hash-verified, native leg refused by the owner-session gate before any readout, observable L4 refs narrowed to 6/76, props[11] refutation withdrawn (H_a viable), census found exactly one eligible-alone candidate (207) but worn in no save and unplaceable by the supported route, and four L15/L6 discriminator variants were crafted, hash-verified and pre-registered (runs/re-2944/) but never loaded. No port change.","global_milestone":"G3","baseline_iteration":2945,"review_baseline":2945,"N":6,"latest_review":"reviews/review-RE-C642-r2.md"} -->
# RE-C643/G3 r1 - The level-4 worn-effect divergence, native half in the owner session: execute the four pre-registered L15/L6 loads under their fixed tables, then fix only the implicated site on a bound rule

[Review C642 r2](reviews/review-RE-C642-r2.md) · [Review C642 r1](reviews/review-RE-C642-r1.md) · [C642 closure](reviews/archive/RE-C642/closure.json) · [C642 r2 final plan](reviews/archive/RE-C642/task-plan-r2.md) · [C642 reports](reviews/archive/RE-C642/iteration-reports.md) · [2944 L15 variants](evidence/rl5-c642-l15-discriminator-variants-20261221.json) · [2945 boundary variants](evidence/rl5-c642-boundary-variants-20261221.json) · [2942 rival table](evidence/rl5-c642-rival-table-20261221.json) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py)

**RE-C642 closed PARTIAL at revision 2 with nine counted starts
(2937-2942 r1 + 2943-2945 r2, all partial; one ceiling start
surrendered under the r2 close rule, which pre-registered the r2
review as the close in every outcome).** r1 verified the 2936
variants, documented the native driver interface, launched the
native leg once but `game_window` refused all input - owner session
`01a28f84-…` in `runs/opencode-control/owner.json` vs executing
session `01a29631-…` (start recorded late, disclosed, counted; gate
never bypassed), narrowed the observable L4 refs to 6 and 76,
WITHDREW the 2933 props[11] refutation (props[11] as minimum hero
level VIABLE for 6: 7 and 76: 19, not proven), and showed H_a
(per-item minimum level = props[11]) and H_b (container-level
refusal) both fit every retained point. r2 censused all 1199 item
templates: exactly one accessory has props[11] <= 4 AND an
observable row (207, props[11] = 1, luck +1) - but 207 is worn in
none of 1993 scanned saves and cannot be placed by the supported
`move_item` route, so the 207 branch is closed as unbuildable without
invented records and was substituted with four crafted L15/L6
variants (`runs/re-2944/`): v6-6-76-L15 (d7e84792…, worn [6, 76]),
v7-6-L15 (c62d988b…, worn [6]), v8-76-L15 (1741f599…, worn [76]),
v10-6-L6 (55bb5e37…, worn [6]), all hash-verified with readouts
pre-registered in 2944/2945. No native load has ever run; no port
change landed (`hero_card.py` `word + level // 4` unchanged at both
sites). The 0x20 status-record branch stays PARKED per C630;
Training cross-record stage unobservable per C629; tick tail parked
after C631; trigger_11 PARKED per C628; capacity branch PARKED per
C627, not mixed in; product-level clock-gated template rows PARKED
per C633. G3 and G4 remain PARTIAL (G4 untouched: no
calculator/combat scope).

## Outcome

Execute the four pre-registered native loads in the owner session
under their fixed 2944/2945 tables, bind per-item vs container-level
exclusion (or the pre-registered third rule, or record the proven
boundary), then - only on a bound rule reproducing every retained
point it speaks to - implement the implicated site with consumer
acceptance in the same outcome. N=6 (workflow default min(6, 10) for
a fresh cycle); cycle baseline 2945 preserved, review baseline
2945. One coherent outcome; no prep-only starts (variant hashes
re-verified inside the first load's start against
`runs/re-2944/variants-readback.json` and
`runs/re-2945-readback.json`); no re-tracing of the 2918-2945 static
chains; no new rival families beyond H_a/H_b and the pre-registered
third rule; no formula fits; no invented records (no 207-crafting);
no use of the withdrawn 30->20 premise; the relocation gate
(`_group_gated_worn_mods`) is not conflated with sheet-effect
application - the verdict must say which path (relocation vs
sheet-effect) the bound rule governs.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals `session_id` in
  `runs/opencode-control/owner.json`. On mismatch: do not `begin`, do
  not launch, consume no start; the ownership transfer is the one
  named external dependency (USER_ACTIONS) and work pauses at the
  pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. Runtime
  scope derives afresh from AGENTS.md and the live STATE mode at
  begin; no inherited launch cap or offline-only limit is carried as
  policy.
- **Native leg (owner session only, fixed tables).** Re-verify the
  four variant hashes inside the first load's start. Run the prepared
  loads through the proven recipe (pid from the process list, in-band
  picker click (175,230), SPACE,SPACE intro dismissal, I x4 with
  settle 15 s, sheet-open verified against a gameplay frame before
  relying on hits, full seven-stat tuple recorded per variant, clean
  detach, WM_CLOSE of owned processes only, verified reset to
  baseline), in this order: v7-6-L15 (control) and v6-6-76-L15
  (discriminator) first, then v8-76-L15 and v10-6-L6 (threshold
  pins). Decide ONLY by the pre-registered tables, on tuple values
  (base (8, 8, 20, 13, 9, 7, 11)): v6 = (8,10,20,14,9,7,11) -> H_a
  (6 applied at 15, 76 excluded at 15); v6 = base with v7 applied ->
  H_b (76 poisons the set); v6 base with v7 also base -> third rule
  (6 itself excluded at L15); v8 luck 9 -> H_a refuted for 76 at L15;
  v10 applied -> props[11] threshold refuted for 6 (v7/v10 pin level
  7 only under the H_a readouts). The 2936 L4 loads (v3-702-76, then
  v2-only-76 iff v3 base) run only if the L15 set binds nothing the
  fix needs. A delivery failure is recorded as such and retried only
  after a material method change inside the same outcome.
- **Conditional implementation (only on a bound rule).** A rule binds
  only if it reproduces every retained point it speaks to over the
  same produced rows: full L4 set = base, the four variant tuples as
  read, worn 76 from 19, worn 6 threshold as pinned by v7/v10,
  backpack 297/381 from 20 on their own path, L20 all applied. Then
  fix the implicated site only (per-item: the sheet-effect gate in
  `effect_source_mods`, and the worn path in
  `_gated_worn_mods`/`effective_stats` only if the bound rule
  implicates it; container: the worn-set application point the
  readout implicates; `_group_gated_worn_mods` untouched unless the
  checks are proven identical; retain flags/packed in
  `_load_hero_group_mods` only if a bound consumer needs the fields,
  migrating every caller of any changed tuple shape in the same pass
  - no shim), pinned by a failing-then-passing consumer test
  asserting the native tuples at L4 (8, 8, 20, 13, 9, 7, 11), L19
  (8, 12, 20, 14, 9, 9, 11) where the rule speaks, the L20 inclusion
  control, and base slot1 unchanged, plus a save-corpus case. Hand
  computation over the produced rows is the basis; port output is the
  cross-check. Missing assertions are completed in this same pass.
  If the readouts bind no rule reproducing all retained points, no
  formula change lands.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. Native leg (four loads above; 2936 L4 loads only on their named
   condition); conditional implementation with consumer acceptance;
   contingency (material-change completion only, e.g. a
   changed-method retry of a recorded failed delivery). Script,
   harness and in-session fixes live inside the start that uses them.
   Legs may span starts when the probe/implementation requires it;
   starts are not quotas per question, and the variant loads are one
   leg of one outcome, not separate objectives. No prep-only starts
   and no offline-substitute starts while the owner-session leg is
   pending.
3. Early review on acceptance, on the proven boundary (the four
   loads exhausted without a bind), or on an owner-session delivery
   failure with no material method change left; in any case after
   the sixth start above 2945 (2951). Unused starts are surrendered
   at acceptance/boundary.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the probe evidence. Crafted-variant readouts
claim only the native sheet behaviour of those retained saves at
their levels; they do not by themselves prove fresh-hero parity, and
no parity claim is made for levels the probe does not read. The
withdrawn 30->20 composition premise supports nothing. Limits
carried stand: relocation trigger-time stays a named boundary (C617
stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per C627 and is not
this divergence; product-level clock-gated template rows stay PARKED
per C633; the 0x20 status-record branch stays PARKED per C630; the
Training cross-record stage stays unobservable per C629; the tick
tail stays parked after C631; trigger_11 stays PARKED per C628. G3
remains PARTIAL after this cycle in every outcome short of a bound
rule landed with consumer acceptance; G4 remains PARTIAL untouched
(connected progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2945** (RE-C642 closed PARTIAL at nine counted
starts, 2937-2945, all partial; one ceiling start surrendered).
Review baseline **2945** (factual STATE high-water covered by the
C642 r2 review). N = **6** (workflow default for a fresh cycle).
First possible start **2946**; review due when the sixth start above
2945 is consumed (2951) or earlier on acceptance/boundary. Cycle
hard maximum 10 unique starts.

## Close rule

COMPLETED only if the four loads (or their named condition) bind a
rule - per-item exclusion, container-level refusal, or the
pre-registered third rule as read - reproducing every retained
bracket the rule speaks to over the same produced rows (worn 6
threshold as pinned, worn 76 from 19, backpack 297/381 from 20), and
the port consumer reproduces the hand rule at the named level points
(L4 exclusion, L19/L20 inclusion where the rule speaks, base sheet
unchanged), with the implicated-site fix landed if a shown
divergence over the same produced rows required it. PARTIAL
otherwise - the four loads exhausted without a bind, or the only
route forward is beyond them - level dependence then stays a named
boundary with the variant readouts and the computed margins recorded,
and the gate parks (reopening only on a level source named by other
static/runtime evidence). No rival families beyond the named legs,
no invented records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
