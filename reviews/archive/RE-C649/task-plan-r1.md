<!-- re-plan {"cycle_id":"RE-C649","revision":1,"status":"active","type":"product integration: take the factor-free dark_boiling_blood cast (IDSPEC_HEALTH_CURRENT, no factor_pct input) through its real combat consumer - bind its EP/AP debit and target LIFE delta from a retained native cast or one pre-registered fresh native cast, then land staged simulate_battle(hero_spell='dark_boiling_blood') acceptance by max_rounds truncation, or prove the debit/delta pair not bindable and park with join tables","global_milestone":"G4","baseline_iteration":2960,"review_baseline":2960,"N":6,"latest_review":"reviews/review-RE-C648-r1.md"} -->
# RE-C649/G4 r1 - A factor-free cast completes through its real combat consumer: bind dark_boiling_blood's debit/delta pair natively, accept stage-by-stage through simulate_battle

[Review C648 r1](reviews/review-RE-C648-r1.md) · [C648 closure](reviews/archive/RE-C648/closure.json) · [C648 r1 final plan](reviews/archive/RE-C648/task-plan-r1.md) · [C648 reports](reviews/archive/RE-C648/iteration-reports.md) · [2960 producer join](evidence/rl5-c648-r1-factor-producer-join-20261222.json) · [Cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json) · [Spell identity](evidence/cast-spell-identity-20261213.json) · [Magic entries](replay/magic_entries.py) · [Magic cost](replay/magic_cost.py) · [Effect rows](replay/effect_rows.py) · [Combat sim](replay/combat_sim.py) · [Scenario demo](replay/scenario_demo.py)

**RE-C648 closed PARTIAL at revision 1 with one counted start
(2960, completed producer-bind leg; interval starts 2961-2965
surrendered): 2960 statically bound the POISON_DMG factor getter
FUN_1400a2b8 (FUN_14007fb0 with base = target skill 20, modifier
id 3, rounded, +10 per target skills 17/1/20 above 4, addon +30,
clamp [0, 90]), matching `effect_rows.physical_resist_pct`'s shape,
but the producer join table proved a required input is not
derivable from port-held battle state - the target actor's
effect-3 modifier records are not modeled in `simulate_battle` at
all (status records only, empty on Zemfira before the capture71
cast; combat_sim's worn handling is hero ammo stacks only) and
target skills are never passed in. Per the r1 decision rule the
wiring leg stopped with no invented factor and no product change.
The r1 review qualifies 2960's discrimination note: `row_damage`
scales by (1 - factor_pct/100), so the retained rolls 2/3/4/5
exclude only high factors (roughly >59 at amount 11) and no
retained or fresh cast at this amount binds the percent; the
2959 pin's factor_pct=100 fixture remains unbound. The factor
branch is PARKED: no same-branch successor without a new bound
producer input (a port-held NPC modifier-row source proven
against native). This successor therefore takes the arm that
needs no factor at all. Carried parked boundaries unchanged:
sheet-effect mechanism gate parked per C646; 0x20 status-record
branch PARKED per C630; Training cross-record stage unobservable
per C629 (consumer tick assertion landed in C631); tick tail
parked after C631; trigger_11 PARKED per C628; capacity branch
PARKED per C627, not mixed in; product-level clock-gated template
rows PARKED per C633. G3 remains PARTIAL; G4 remains PARTIAL
(connected progression and ending open).

## Outcome

Make the dark_boiling_blood cast complete through its real combat
consumer with a natively bound debit/delta pair: bind the entry's
EP/AP debit and target LIFE delta from native evidence (a retained
cast carrying both observables, or one pre-registered fresh native
cast on the proven capture71 route), then accept the chain through
`simulate_battle(hero_spell='dark_boiling_blood')` staged by
max_rounds truncation so each stage (refusal-before, priced cost,
debit, LIFE write, pools) can fail independently. One coherent
outcome; no prep-only starts (census, pre-registration, cast if
needed, join and consumer acceptance are one bundled first start);
no invented values (the staged pin's expected EP/AP/delta must be
the bound native pair, not the existing test-fixture values
carried forward unexamined); no other entry is in scope
(dark_death_mirror stays parked per C648; natr_acid_cloud's
resolver pin and the C631 tick points are non-change controls);
placement path, sheet-effect inclusion (`hero_card`) and the
capacity branch are untouched and never conflated with the cast
chain.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals `session_id` in
  `runs/opencode-control/owner.json`. On mismatch: do not `begin`,
  do not launch, consume no start; the ownership transfer is the
  one named external dependency (USER_ACTIONS) and work pauses at
  the pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. The
  census and acceptance legs are offline and need no game session;
  the gate binds every start of this cycle regardless, and the
  contingency cast runs only in the owner session. Runtime scope
  derives afresh from AGENTS.md and the live STATE mode at begin;
  no inherited launch cap or offline-only limit is carried as
  policy.
- **Census leg (first start, before any cast).** Enumerate the
  retained cast families EXPLICITLY, by name, and record for each
  whether it carries an EP/AP debit and a target LIFE delta for
  dark_boiling_blood: runs/formula-100/live-formula70-73
  (capture70-73), the s29/s52 clean priced-delta captures, the
  s54/s55 session casts and evidence/ap-writers-session55-20261213.json
  (FUN_140265b4 AP-debit writer), evidence/magic-cast-endtoend-live-20261215.json
  and evidence/cast-cost-effective-inputs-20261213.json. Positive
  control (the C647 r1 omission guard): the same census must
  re-find dark_death_mirror's capture71 debit+record pair; a census
  that cannot see capture71 proves nothing. Also record from
  `load_magic_entries` the entry's catalog fields (school,
  base_ep/k_ep, base_ap/k_ap, aimed_cast, first special
  IDSPEC_HEALTH_CURRENT base/k/flags) and its Cergx slot1 spellbook
  slot (`replay/spellbook.py` bits), so the cast leg's UI slot is
  verified before loading, never guessed from a snapshot
  (capture70's unverified aim is the failure mode).
- **Pre-registration (first start, before any cast or pin).**
  Record the predicted pair at the combat consumer's bound inputs
  (intel 11, skill17 1, school_skill 1, hero pools 50/38, scale
  1.13): priced EP13/AP20; delta = 25% of the target's current LIFE
  (pool-write RELATIVE arm) - delta 20 at LIFE 80, delta 25 at
  LIFE 99 (Ilon) - and the staged simulate_battle prediction
  (casts in rounds 1-3 debiting EP 50->37->24->11 with per-turn AP
  recompute; round 4 EP 11 < 13 refuses and falls back to arrows).
  Rivals named with tuples: priced-arm reading (the prediction
  above, bound by the retained/fresh native pair); fixture-wrong
  reading (the resolver pin's EP13/AP20/delta-20 values are carried
  fixtures whose live provenance is the Dec-13 cost work - if the
  bound native pair differs, the pin is corrected to the bound
  values only, never to a fit); refusal-is-correct (already
  falsified at fight level by test_hero_spell_boiling_blood, kept
  as the refusal-before control).
- **Native cast leg (same first start, only if the census finds
  no retained dark_boiling_blood cast carrying both observables).**
  Exactly one fresh cast on the proven capture71 route: book ->
  dark tab -> the census-verified boiling-blood slot -> CAST ->
  hover-verified click on Ilon (hit pointer equal to Ilon's
  placement pointer, the capture71 gate), with adjacent pre/post
  reads of hero EP/AP and Ilon LIFE (server-row memread, the
  capture71 drivers) and NO navigation between the reads - the
  capture71/72 first-cast AP excess in C647 is the contamination
  failure mode this leg exists to avoid. Owner session only per
  the pre-begin gate; WM_CLOSE; verified reset with baseline
  hashes matching. Two reads of one cast are not two casts; a
  delivery failure (unverified aim, missing adjacent pair) is
  recorded as such and restarted only on a materially changed
  method recorded before the next start.
- **Consumer acceptance leg (same bundled first start).** Join
  the bound pair stage-by-stage against the retained/fresh native
  observables, then land the staged pin through
  `simulate_battle(hero_spell='dark_boiling_blood')` by
  max_rounds truncation: refusal-before (hero EP < 13 falls back
  to arrows), priced cost (13, 20), per-cast debit with AP turn
  recompute, target LIFE write at 25% of current LIFE (first cast
  99->74), pools in the result, and no appended effect record (the
  HEALTH_CURRENT arm is a pool write, not a record append) - each
  stage asserted separately so one can fail alone. RED before any
  consumer fix is recorded through the intended consumer whenever
  a fix is implicated; GREEN after, with test_magic_entries,
  test_magic_cost and test_combat_sim green and the
  dark_death_mirror chain pin, natr_acid_cloud pin and C631 tick
  points unchanged as non-change controls. Fix only the implicated
  site on a bound divergence between the native pair and the
  consumer's stages; if the consumer already reproduces the bound
  pair, the staged pin itself is the acceptance (the C631 shape)
  and no product code changes.
- **Decision rule (fixed before the cast).** The cycle is
  COMPLETED if the debit/delta pair is bound by a retained or
  fresh native cast AND the staged simulate_battle acceptance
  passes against the bound values with non-change controls intact
  (a refuted pre-registered prediction corrected to the bound pair
  still completes if the staged acceptance then passes; silently
  re-pinning fixture values does not). If the census and the one
  authorized cast cannot bind the pair - no both-observable
  retained cast and a delivery failure with no material method
  change left, or an ambiguous single readout that no recorded
  rival reading survives - the cycle closes PARTIAL at the review
  with the census/join tables and the exact missing observable
  named, and the entry parks. No second fresh cast without a
  recorded material method change; no same-branch return to the
  POISON_DMG factor in this cycle in any outcome.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start
   and launches nothing.
2. First start (bundled): explicit-family census with the
   capture71 positive control, pre-registered predicted pair with
   rivals, the one contingency fresh cast only if no retained
   both-observable cast exists, stage-by-stage native join, and
   staged simulate_battle acceptance with non-change controls.
   Contingency starts: material-change completion only (a deferred
   delivery-failure retry on a recorded method change, a
   consumer-fix completion, a rival-reading pivot recorded before
   the start). Script, harness and in-session fixes live inside
   the start that uses them. Legs may span starts when they
   materially cannot finish together; starts are not quotas per
   question, and the confirmatory cast is one leg of one outcome,
   not a separate objective. No prep-only starts and no
   offline-substitute starts while a verification leg is pending.
3. Early review on acceptance (bound pair with staged consumer
   acceptance, or the not-bindable boundary proven with census
   tables recorded), on a delivery failure with no material method
   change left; in any case after the sixth start of this
   interval (2966). Unused starts are surrendered at
   acceptance/boundary.
