<!-- re-plan {"cycle_id":"RE-C644","revision":1,"status":"active","type":"product integration: bind the sheet-effect inclusion rule for records that do not stay worn (load-relocated class-15 records and failing backpack records) by auditing the retained 2797 probe and running single-factor fresh-load native discriminators against the 2953 E2 configuration through the proven route, then land only the fenced hero_card effect-path fix on an exact bind reproducing every retained point - RE-C643 closed COMPLETED at revision 2 with eight counted starts (2946-2951 r1 + 2952-2953 r2; two ceiling starts surrendered on acceptance): the 0x08 gate ported edge-correct and inert, the F5 oracle proven, the class-15 placement rule bound as minimum hero level = props[11] (76: 19, 6: 7; attention refuted) with the fenced relocation fix landed and consumer-accepted; the contingent effect leg recorded its boundary - no bagged/failing record contributed in any r2 cell, but the retained 2797 point (file-edit-bagged 297 contributes int+2 at displayed con 12) contradicts the worn-only rule and did not reproduce twice on the A-derived E2 base, so the effect path is unchanged and the A divergence stands (port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11))","global_milestone":"G3","baseline_iteration":2953,"review_baseline":2953,"N":6,"latest_review":"reviews/review-RE-C643-r2.md"} -->
# RE-C644/G3 r1 - The sheet-effect inclusion rule for bagged and failing records: audit the 2797 probe, discriminate single-factor against the 2953 E2 base, fix the effect path only on an exact bind

[Review C643 r2](reviews/review-RE-C643-r2.md) · [Review C643 r1](reviews/review-RE-C643-r1.md) · [C643 closure](reviews/archive/RE-C643/closure.json) · [C643 r2 final plan](reviews/archive/RE-C643/task-plan-r2.md) · [C643 reports](reviews/archive/RE-C643/iteration-reports.md) · [2952 placement bind](evidence/rl5-c643-r2-class15-placement-bind-20261221.json) · [2953 effect boundary](evidence/rl5-c643-r2-effect-leg-boundary-20261221.json) · [2797 probe](evidence/rl5-c618-effect-source-census-and-probe-20261221.json) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py)

**RE-C643 closed COMPLETED at revision 2 with eight counted starts
(2946-2951 r1 + 2952-2953 r2; two ceiling starts surrendered on
acceptance under the r2 close rule, whose COMPLETED branch is met
element by element).** r1 corrected ownership to the executing
session and the pre-registration (wisdom, model separation), ported
the 0x08 gate to its native packed level-range semantics, un-inverted
its edges and aligned every consumer (correct, inert on real data),
invalidated the 2946 resave sweep as byte-identical input copies,
recorded the failed vtable attempt (2948, research-only, late starts
in 2948/2950 disclosed), and proved the F5 oracle (quick-save writes
`game/Saves/slot0.sav` from the loaded in-memory hero; F5 swallowed
with the sheet open) while measuring item 76 relocated worn->bag at
L7. r2 ran V1-V7 through that oracle - fresh picker load per cell,
sheet level confirmed, slot0 checked against its state immediately
before each F5, provenance gate on every resave - and bound class-15
placement as MINIMUM HERO LEVEL = props[11]: 76 (word 19) relocated
at L18 and kept at L19, 6 (word 7) relocated at L6 and kept at L7,
attention 20 at L7 does not keep 76, alone/order/pair do not change
it. The fenced relocation fix landed in the same start
(`item_stats` exposes `min_level` for header 15, `hero_card`'s group
gate has the explicit class-15 branch, `save_reader` supplies
`xp_to_level(core['xp'])`), proven RED under a narrow reintroduction
and green after; `load_hero_inventory(A)` now worn [6] with 76
bagged, `hero_card(A)` unchanged, slot1 L20 keeps both. The
contingent effect leg (2953), pre-registered before loading, then
measured: bagged 76 gives no sheet effect even at L20; failing
backpack 297 gives no int+2 at displayed con 12, repeated as a fresh
load - the retained 2797 point did not reproduce; displayed con 3
gives nothing (the 2800 control). The simple rule "sheet effects
come only from records that remain worn after the placement gate"
fits every r2 cell but one retained point contradicts it, so it is
NOT exactly bound and the effect path is unchanged; the measured
product divergence on A stands (port (8,10,22,14,11,9,11) vs native
(8,10,20,14,9,7,11)). The 0x20 status-record branch stays PARKED per
C630; Training cross-record stage unobservable per C629; tick tail
parked after C631; trigger_11 PARKED per C628; capacity branch
PARKED per C627, not mixed in; product-level clock-gated template
rows PARKED per C633. G3 and G4 remain PARTIAL (G4 untouched: no
calculator/combat scope).

## Outcome

Bind the sheet-effect inclusion rule for records that do not stay
worn after the (now closed) placement gate - load-relocated class-15
records and failing backpack records generally - by auditing the
retained 2797 probe offline and running single-factor native
discriminators against the 2953 E2 configuration, then, only on an
exact bind reproducing every retained point the rule speaks to,
land the fenced `hero_card` effect-path fix with consumer acceptance
in the same outcome. N=6 (workflow default min(6, 10) for a fresh
cycle); cycle baseline 2953 preserved, review baseline 2953. One
coherent outcome; no prep-only starts (the 2797 audit and variant
crafting are legs of the first start, which also loads); no
placement-path changes (placement is closed in C643); no new rival
families beyond the named single factors; no formula fits; no
invented records; placement (groups) and sheet-effects are never
conflated - a bagged record's absence from the sheet is effect
evidence only, never placement evidence.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals `session_id` in
  `runs/opencode-control/owner.json`. On mismatch: do not `begin`,
  do not launch, consume no start; the ownership transfer is the one
  named external dependency (USER_ACTIONS) and work pauses at the
  pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. Runtime
  scope derives afresh from AGENTS.md and the live STATE mode at
  begin; no inherited launch cap or offline-only limit is carried
  as policy.
- **First start (bundled audit + discriminator + conditional fix).**
  (a) Audit the retained 2797 probe offline from its artifacts
  (`runs/re-2797/preregistration.json`, census script, probe resave
  7ba8ce24…, probe frame): base save identity, how 297 was moved
  worn->backpack by file edit (never worn in that file), the carried
  worn set and level, the displayed-con point and the full native
  tuple, and how the 2953 E2 variant differs factor by factor.
  (b) From that audit, craft the minimal single-factor variants
  against the E2 configuration - differing in exactly one named
  factor each (candidate factors, fixed by the audit before
  crafting: base save / carried worn set, file-bagged vs
  load-relocated origin of 297, displayed-con point) - and re-read
  each crafted file before loading. (c) Pre-register the decision
  table BEFORE any load: for each variant, the native tuple each
  rival predicts (worn-only-after-placement; the 2797 rule as
  audited, stated exactly as the audited configuration implies it;
  any third rule the audited factors jointly name). (d) Run each
  variant as a FRESH load through the proven route (stage slot,
  picker load, sheet level/con confirmed on the frame before
  relying on the readout, full seven-stat tuple sampled, WM_CLOSE,
  verified reset); two readouts of one load are not two loads. A
  cell whose sheet level/con mismatches intent is INVALID -
  recorded as a delivery failure, not evidence - and is repeated
  inside the same start only after a material method change;
  otherwise it defers to a contingency start. A deviant but valid
  cell is repeated as a fresh load inside the same start before
  the analysis concludes.
- **Decision rule (fixed before loading).** A rule binds only if it
  reproduces every retained point it speaks to over the same
  produced rows: 2797 (as reproduced by its single-factor replica,
  or explained-refuted by the factor that changes it), 2800
  (multi-fail at con 3: worn-only values), 2801 (L4 crafted save:
  native = base, zero worn rows applied), 2952 V-cells (bagged
  class-15 rows absent; V2 worn 76 wisdom 9 at L19), 2953 E1-E3
  (bagged 76 nothing at L20; failing 297 nothing at con 12 on the
  E2 base; nothing at con 3), slot1 L20 (both accessories worn and
  applied). If the single-factor cells bind such a rule, land the
  fix; if they show the 2797 configuration cannot be reproduced by
  any audited factor, the rule binds only with 2797 explicitly
  withdrawn as a stated-shape point (recorded as such, never
  silently dropped) - and only then.
- **Conditional effect-path fix (same outcome, only on an exact
  bind).** Fenced to `hero_card`'s sheet-effect inclusion
  (`effect_source_mods` and, only if the bound rule implicates it,
  the worn path in `_gated_worn_mods`/`effective_stats`);
  `_group_gated_worn_mods` and the class-15 placement branch are
  untouched. Acceptance in the same pass: a discriminating control
  RED today (the A tuple: port (8,10,22,14,11,9,11) must become the
  native (8,10,20,14,9,7,11) through the intended consumer, with
  slot1 L20 and V2's worn-76 wisdom 9 unchanged as non-change
  pins); `test_hero_card`, `test_save_corpus`, `test_item_stats`
  green. If no rule binds, no effect-path change lands and the
  boundary is recorded with the discriminating cells joined.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. First start (bundled): 2797 audit, single-factor variant
   crafting + re-read, pre-registered decision table, fresh-load
   native cells, analysis, and - only on an exact bind - the fenced
   effect-path fix with acceptance. Contingency starts:
   material-change completion only (a deferred invalid cell, a
   deviant-cell repeat that could not finish in the first start, a
   fix completion). Script, harness and in-session fixes live
   inside the start that uses them. Legs may span starts when the
   probe/implementation requires it; starts are not quotas per
   question, and the variant loads are one leg of one outcome, not
   separate objectives. No prep-only starts and no
   offline-substitute starts while the native leg is pending.
3. Early review on acceptance (effect rule bound + fix landed, or
   the boundary proven with the discriminating cells joined), on a
   delivery failure with no material method change left; in any
   case after the sixth start above 2953 (2959). Unused starts are
   surrendered at acceptance/boundary.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the probe evidence. Crafted-variant readouts
claim only the native sheet behaviour of those retained saves at
their levels/con points; they do not by themselves prove fresh-hero
parity, and no parity claim is made for levels, classes or headers
the probe does not read (header 17 accessories share the placement
parser branch but are unmeasured natively). The withdrawn 30->20
composition premise and the 2946 resaves support nothing. Limits
carried stand: relocation trigger-time stays a named boundary (C617
stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous on the effect layer unless the probe reads them; the
capacity branch stays PARKED per C627 and is not this question;
product-level clock-gated template rows stay PARKED per C633; the
0x20 status-record branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a bound effect
rule landed with consumer acceptance; G4 remains PARTIAL untouched
(connected progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2953** (RE-C643 closed COMPLETED at eight counted
starts, 2946-2953; two ceiling starts surrendered on acceptance).
Review baseline **2953** (factual STATE high-water covered by the
C643 r2 review). N = **6** (workflow default for a fresh cycle).
First possible start **2954**; review due when the sixth start
above 2953 is consumed (2959) or earlier on acceptance/boundary.
Cycle hard maximum 10 unique starts.

## Close rule

COMPLETED only if the single-factor cells (or their fresh-load
repeats) bind a stated sheet-effect inclusion rule reproducing
every retained point it speaks to (2797 as reproduced or
explicitly withdrawn with the separating factor named, 2800, 2801,
2952 V-cells, 2953 E1-E3, slot1 L20), the fenced effect-path fix
lands with consumer acceptance at the named points (A tuple becomes
native (8,10,20,14,9,7,11); slot1 L20 and V2 worn-76 unchanged), and
no placement-path change is made. PARTIAL otherwise - the
discriminating cells exhausted without a bind, or the only route
forward is beyond them - the effect rule then stays a named
boundary with the variant readouts recorded, and the gate parks
(reopening only on a native structure named by other static/runtime
evidence). No rival families beyond the audited single factors, no
invented records, no formula fits, capacity branch not mixed in,
no repeat of the 2797 probe without a changed factor.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
