<!-- re-plan {"cycle_id":"RE-C647","revision":2,"status":"active","type":"product integration: verify one admitted spell entry's full cast-to-effect-to-pool-write chain end-to-end through its real consumer (combat_sim hero_spell and/or input_play demo-cast) - r2 corrects the r1 census enumeration (2958 omitted the retained live-formula70-73 native cast captures), selects dark_death_mirror on the attempt71 retained sample (EP debit + appended record, hover-verified), pre-registers the predicted chain from the port readers, joins it stage-by-stage against the retained captures through simulate_battle hero_spell by name, runs one contingency fresh native cast only if the AP stage cannot be bound from retained clean deltas, and lands only the implicated fenced fix or the named-stage consumer pin with acceptance in the same outcome - RE-C646 closed PARTIAL at revision 1 with one counted start (2957); RE-C647 r1 executed one counted start (2958, completed census leg within its enumerated families); the r1 review corrects the EMPTY conclusion and revises the approach in-cycle","global_milestone":"G4","baseline_iteration":2957,"review_baseline":2958,"N":6,"latest_review":"reviews/review-RE-C647-r1.md"} -->
# RE-C647/G4 r2 - One spell entry's cast-to-effect-to-pool-write chain, verified end-to-end through its real consumer (corrected census: dark_death_mirror)

[Review C647 r1](reviews/review-RE-C647-r1.md) · [Review C646 r1](reviews/review-RE-C646-r1.md) · [C647 r1 final plan](reviews/archive/RE-C647/task-plan-r1.md) · [C647 r1 reports](reviews/archive/RE-C647/iteration-reports-before-revision.md) · [2958 census (corrected)](evidence/rl5-c647-r1-cast-chain-census-empty-20261222.json) · [Cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json) · [Spell identity](evidence/cast-spell-identity-20261213.json) · [Magic entries](replay/magic_entries.py) · [Magic cost](replay/magic_cost.py) · [Combat sim](replay/combat_sim.py) · [Input play demo cast](replay/input_play.py)

**RE-C647 r1 executed one counted start (2958, completed census leg)
and the r1 review revises the approach in-cycle.** 2958 joined the
97-entry catalog (78 with school/base AP, all admitted), the
0x100 damage captures, the s55 AP-debit writer and the C630/C631
port simulations, and both consumers, and recorded an EMPTY census
under the kill criterion. The review's independent re-read found
the enumeration omission: the retained formula-100 cast captures
(`runs/formula-100/live-formula70..73/captureNN.json`, actor effect
arrays read directly) were never enumerated, and attempt71 carries
exactly what the criterion asked for - hero EP 50->45 (the priced
EP5 at scale 1.13), Zemfira effn 0->1 record [0,2,80,8,-1] on the
hover-verified target, spell identity bound to dark_death_mirror
by record+cost evidence. Attempt72's second cast gives the clean
AP delta (13->3, EP 45->40); attempt71's first-cast AP delta
(38->13) is driver-sequence contamination against the priced -10,
named as the AP-stage limit below. The entry is admitted
(school DARK, base_ap 10/k_ep 5, IDSPEC_POISON_DMG), the combat_sim
hero_spell consumer executes it by name without seeding (the
boiling_blood test precedent), and no consumer test pins it (the
resolver-level POISON pin selects natr_acid_cloud; the C631 tick
pins are controls only). 2958 is preserved verbatim; the cycle
stays open as r2. Carried parked boundaries unchanged: sheet-effect
mechanism gate parked per C646 (pair-specific boundary, A divergence
stands, no same-branch successor without a named native structure);
0x20 status-record branch PARKED per C630; Training cross-record
stage unobservable per C629 (consumer tick assertion landed in
C631); tick tail parked after C631; trigger_11 PARKED per C628;
capacity branch PARKED per C627, not mixed in; product-level
clock-gated template rows PARKED per C633. G3 remains PARTIAL; G4
remains PARTIAL (connected progression and ending open).

## Outcome

Verify dark_death_mirror's full cast-to-effect-to-pool-write chain
end-to-end through its real consumer: cast debit (EP/AP) -> effect
record append (effect, amount, flags, duration) -> pool write ->
active totals at the consumer, with the predicted chain
pre-registered and joined stage-by-stage against the retained
native captures. One coherent outcome; no prep-only starts (the
corrected census record is a bundled leg recorded inside the first
start, which also pre-registers, joins and lands the fix/pin); no
seeded records and no invented entries (the consumer executes the
catalog entry as admitted); no re-census of other entries (the
r1 review's corrected selection is the target; natr_acid_cloud's
resolver pin and the C631 tick points are non-change controls);
placement path, sheet-effect inclusion (`hero_card`) and the
capacity branch are untouched and never conflated with the cast
chain.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals `session_id` in
  `runs/opencode-control/owner.json`. On mismatch: do not `begin`,
  do not launch, consume no start; the ownership transfer is the one
  named external dependency (USER_ACTIONS) and work pauses at the
  pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. The r2
  offline legs need no game session; the gate binds every start of
  this cycle regardless. Runtime scope derives afresh from AGENTS.md
  and the live STATE mode at begin; no inherited launch cap or
  offline-only limit is carried as policy.
- **Corrected census record (first start, before any load).**
  Record the selection the r1 review bound: dark_death_mirror with
  its catalog fields (load_magic_entries: school DARK id5, base_ap
  10, k_ap 0, base_ep 0, k_ep 5, aimed_cast 1, special
  IDSPEC_POISON_DMG id0 base0/k10 flags 65), the retained sample
  pointers (runs/formula-100/live-formula71/capture71.json
  [hover-verified, EP 50->45, record [0,2,80,8,-1] on Zemfira],
  capture72.json [second cast EP/AP 45/13->40/3, record on Ilon],
  capture73.json [first-cast shape + clock trajectory],
  capture70.json [unverified-aim control: record on the hero]),
  the identity/cost evidence (cast-spell-identity-20261213,
  cast-cost-effective-inputs-20261213, magic-cast-endtoend-live-
  20261215), and the consumer path (combat_sim hero_spell via
  simulate_battle(hero_spell='dark_death_mirror'); input_play
  demo-cast only if a divergence indicts that site). Record the
  2958 enumeration omission explicitly: an empty reading over a
  subset of families is a property of the enumeration, and the
  corrected family list above is the census for r2.
- **Pre-registration (first start, before any load).** For
  dark_death_mirror, record the predicted chain computed by the
  port's own readers (`cast_costs`/`resolve_entry_cast` in
  magic_entries, `resolve_cast` in magic_cost) at the retained
  sample's inputs (intel 11, scale 1.13): EP cost 5, AP cost 10;
  pools from the attempt71 pre-state 50/38 -> 45/28; appended
  record [0, roll(1,11), 0x50, 8, -1] on the target (roll a range
  rival, not a point: native rolls 2/3/4/5 all lie in [1,11]);
  resulting consumer totals via simulate_battle. Rival readings
  named with their tuples: no-debit, debit-without-append,
  append-without-pool-write, and the AP-first-cast contamination
  tuple (native first-cast AP 38->13 vs priced 38->28; clean
  priced deltas bound by attempt72 second cast and s29/s52).
  Every predicted field recorded; the 2956 R3 tuple erratum must
  not recur.
- **Verification leg (first start, offline join).** Join the
  retained captures stage-by-stage against the pre-registered
  chain (cast debit -> effect append -> pool write -> consumer
  totals through simulate_battle hero_spell, staged with
  max_rounds truncation so each stage can fail independently).
  Run ONE contingency fresh native cast ONLY if the AP stage
  cannot be bound from the retained clean deltas: pre-registered
  before loading, hover-verified aim (attempt70 is the failure
  mode), adjacent pre/post pool+record reads with no navigation
  between them, sheet/pool gate confirmed on the frame, owner
  session only, WM_CLOSE, verified reset; two readouts of one cast
  are not two casts. A readout whose gate/aim mismatches intent is
  INVALID - recorded as a delivery failure, not evidence - and is
  repeated inside the same start only after a material method
  change; otherwise it defers to a contingency start. A deviant
  but valid stage is repeated as a fresh cast inside the same
  start before the analysis concludes.
- **Decision rule (fixed before loading).** The chain is VERIFIED
  if every stage the retained/native evidence carries matches the
  pre-registered prediction at the consumer (EP debit exact,
  append fields within the named roll range, pool write, totals),
  with the AP first-cast excess named as driver-sequence
  contamination only if the retained clean deltas (attempt72
  second cast, s29/s52) bind the priced AP cost - otherwise the
  contingency fresh cast decides. A stage divergence that the
  evidence binds to one site triggers the fenced fix below. If
  neither the retained join nor the one feasible fresh cast can
  observe/bound a decisive stage, the cycle closes PARTIAL at the
  r2 review with the join tables and the unobservable stage named,
  and no same-branch successor is scoped without a new retained
  native cast structure.
- **Conditional fix or pin (same outcome).** On a bound divergence,
  land only the implicated fenced site - exactly one of
  `magic_cost.resolve_cast`, `magic_entries.resolve_entry_cast`,
  the combat_sim cast debit/append site, or the input_play
  demo-cast site - expressing the native stage behaviour, never a
  per-spell special case unless the bound reading is itself
  per-entry in the catalog data. Acceptance in the same pass:
  discriminating control RED before the fix through the intended
  consumer and GREEN after (dark_death_mirror's debit + appended
  record + totals match native; already-pinned entries' consumer
  outputs unchanged as non-change pins, C631 tick points and the
  natr_acid_cloud resolver pin included); `test_magic_cost`,
  `test_magic_entries`, `test_combat_sim` green (plus
  `test_skirmish_ui` if the demo-cast site is implicated). If the
  chain verifies as-is, land instead the named-stage consumer pin
  in the same pass: a product test asserting debit + append +
  totals for dark_death_mirror through simulate_battle hero_spell,
  staged so each stage could fail independently (max-rounds/pool
  truncation pattern of C631), never a whole-suite rerun ritual.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. First start (bundled): corrected census record, pre-registered
   predicted chain, offline stage join against capture70-73 (and
   the one contingency fresh cast only if the AP stage is not
   bound by the retained clean deltas), analysis, and - on a bound
   divergence or a verified chain - the fenced fix with acceptance
   or the named-stage pin. Contingency starts: material-change
   completion only (a deferred invalid cast, a deviant-stage
   repeat that could not finish, a fix/pin completion). Script,
   harness and in-session fixes live inside the start that uses
   them. Legs may span starts when they materially cannot finish
   together; starts are not quotas per question, and confirmatory
   casts are one leg of one outcome, not separate objectives. No
   prep-only starts and no offline-substitute starts while a
   verification leg is pending.
3. Early review on acceptance (chain verified and pinned, or a
   bound divergence fixed with consumer acceptance, or the
   boundary proven with the join tables recorded), on a delivery
   failure with no material method change left; in any case after
   the sixth start of this interval (2964). Unused starts are
   surrendered at acceptance/boundary.

## Verification and limits

`python tests/test_magic_cost.py` (cost/debit arithmetic),
`python tests/test_magic_entries.py` (catalog parse,
resolve_entry_cast, effect records; natr_acid_cloud POISON pin
unchanged), `python tests/test_combat_sim.py` (hero_spell consumer
for dark_death_mirror; boiling_blood/gods_ice_blood/dark_imbecility
pins unchanged), `python tests/test_skirmish_ui.py` only if the
demo-cast site is implicated, plus `python tools/validate_evidence.py`
and workflow status for the probe evidence. Claims cover only
dark_death_mirror's chain stages actually observed (retained
captures and/or the one contingency fresh cast) at their recorded
pools/levels; they do not prove other spell entries, other schools,
NPC casts or fresh-hero parity. The attempt71 first-cast AP excess
(-25 observed vs -10 priced) is a named limit until bound by the
retained clean deltas or the contingency cast; spellbook grid
geometry for the entry stays open (identity is bound by
record+cost, not cell geometry). Limits carried stand: the 0x20
re-apply branch stays PARKED per C630; product-level clock-gated
template rows stay PARKED per C633; the Training cross-record stage
stays unobservable per C629; the tick tail stays parked after C631
(attempt73's decay trajectory is a control, not a new tick claim);
trigger_11 stays PARKED per C628; the capacity branch stays PARKED
per C627; the sheet-effect mechanism gate stays parked per C646.
G4 remains PARTIAL after this cycle in every outcome short of the
chain verified/pinned or fixed with consumer acceptance, and even
then connected progression and the ending remain open; G3 remains
PARTIAL with its parked sheet-effect boundary; G2 remains PARTIAL
with trigger_11 parked. RL_24/P55/Diary (C8) and the retaliation
route stay parked. Withdraw root and children before updates. No
authoritative or legacy writes, no push, no game data/PNGs/saves in
commits. Protect unrelated changes.

## Accounting

Cycle baseline **2957** (RE-C646 closed PARTIAL at one counted start
2957; interval starts 2958-2960 surrendered at the boundary review).
Review baseline **2958** (factual STATE high-water; r1 start 2958
preserved verbatim under this revision). N = **6** (workflow default
min(6, 10-1 counted starts); unused starts surrender on
acceptance/boundary). First possible start **2959**; review due when
the sixth start above 2958 is consumed (2964) or earlier on
acceptance/boundary. Cycle hard maximum 10 unique starts (1 counted).

## Close rule

COMPLETED only if dark_death_mirror's chain is verified stage-by-stage
against native evidence (debit, append fields, pool write, consumer
totals) and the outcome lands in the same pass: either the implicated
fenced fix with red-then-green consumer acceptance (already-pinned
entries unchanged), or - where the chain already verifies - the
named-stage consumer pin asserting debit + append + totals for
dark_death_mirror through simulate_battle hero_spell. PARTIAL
otherwise - a decisive stage unobservable in retained captures and
by the one feasible contingency fresh cast, or a delivery failure
with no material method change left - the boundary then recorded
with the join tables and the unobservable stage named, and no
further same-branch successor scoped without a new retained native
cast structure. No rival families beyond the selected entry and its
retained rivals, no seeded records, no invented entries, no formula
fits, capacity branch not mixed in, no repeat of the C629-C631 tick
cells without a changed factor (attempt73's trajectory is a control).

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
