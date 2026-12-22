<!-- re-plan {"cycle_id":"RE-C648","revision":1,"status":"active","type":"product integration: bind the POISON_DMG factor/draw inputs from their native producer chain (FUN_1400a2b8-family getter over the explicit FUN_14007fb0 result and target skills, port reader effect_rows.physical_resist_pct) and wire them at the implicated combat consumer site so simulate_battle(hero_spell='dark_death_mirror') completes the cast stage-by-stage (the C647 resolver chain re-accepted through the combat consumer), or prove the producer input is not derivable from port-held state and park the factor branch with producer join tables","global_milestone":"G4","baseline_iteration":2959,"review_baseline":2959,"N":6,"latest_review":"reviews/review-RE-C647-r2.md"} -->
# RE-C648/G4 r1 - A POISON_DMG cast completes through its real combat consumer: bind the factor/draw inputs from the native producer, wire only the implicated site, accept through simulate_battle

[Review C647 r2](reviews/review-RE-C647-r2.md) · [Review C647 r1](reviews/review-RE-C647-r1.md) · [C647 closure](reviews/archive/RE-C647/closure.json) · [C647 r2 final plan](reviews/archive/RE-C647/task-plan-r2.md) · [C647 reports](reviews/archive/RE-C647/iteration-reports.md) · [2959 chain joined](evidence/rl5-c647-r2-dark-death-mirror-chain-joined-20261222.json) · [Cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json) · [Spell identity](evidence/cast-spell-identity-20261213.json) · [Magic entries](replay/magic_entries.py) · [Magic cost](replay/magic_cost.py) · [Effect rows](replay/effect_rows.py) · [Combat sim](replay/combat_sim.py) · [Scenario demo](replay/scenario_demo.py)

**RE-C647 closed PARTIAL at revision 2 with two counted starts
(2958+2959, both completed legs; r2 interval starts 2960-2964
surrendered) and this successor opens.** 2958 recorded an EMPTY census
over its enumerated families; the r1 review corrected it (the census
omitted runs/formula-100/live-formula70-73, whose attempt71 carries EP
debit + appended record for dark_death_mirror) and revised in-cycle.
2959 pre-registered the chain (intel 11/skill17 1 scale 1.13: EP5/AP10,
pools 50/38 -> 45/28, record [0, roll(1,11), 0x50, 8, -1]) and joined it
stage-by-stage against capture70-73: EP debit exact, AP priced 10 bound
by capture72's clean second cast (first-cast -25 named driver-sequence
contamination), append shape exact (native rolls 2/3/4/5 in [1,11], flags
0x50, duration 8, permanent), pool write at the resolver, target LIFE
unchanged; the staged resolver pin
test_resolve_entry_cast_dark_death_mirror_chain landed. The r2 review
closes PARTIAL, not COMPLETED, because the plan's named simulate_battle
acceptance was not landed: combat_sim's spell_args carry no factor/draw
inputs, scenario_demo.spell_cast_projection likewise, so
dark_death_mirror (IDSPEC_POISON_DMG id0, IDSPEC_DMG_DRAW) is refused
missing-factor-pct - in combat_sim the hero action falls through to
melee, in the demo cast it refuses verbatim - and the pin's
factor_pct=100/draw_rng=0.5 are test fixtures no retained native
evidence binds (native amounts 2/3/4/5 do not discriminate factor 100
from the native getter percent). No factor was invented into product
code, correctly. Carried parked boundaries unchanged: sheet-effect
mechanism gate parked per C646; 0x20 status-record branch PARKED per
C630; Training cross-record stage unobservable per C629 (consumer tick
assertion landed in C631); tick tail parked after C631; trigger_11
PARKED per C628; capacity branch PARKED per C627, not mixed in;
product-level clock-gated template rows PARKED per C633. G3 remains
PARTIAL; G4 remains PARTIAL (connected progression and ending open).

## Outcome

Make a POISON_DMG hero_spell cast complete through its real combat
consumer: bind factor_pct (and its draw) from the native producer chain
that `magic_entries.resolve_entry_cast` already decodes for ids 0/1/2
(`elem_factor_mod_result` + `target_skills` ->
`effect_rows.physical_resist_pct`, the FUN_1400a2b8-family getter over the
explicit FUN_14007fb0 result), wire the derived inputs at exactly one
implicated consumer site, and accept the full dark_death_mirror chain
through `simulate_battle(hero_spell='dark_death_mirror')` staged so each
stage (refusal-before, priced cost, debit, append, pool write, totals)
can fail independently. One coherent outcome; no prep-only starts (the
producer bind, pre-registration, wiring and consumer acceptance are one
bundled first start); no invented factor constants and no per-spell
special case (the wired value must be the bound getter percent computed
from port-held inputs, or no wiring lands); no re-census of other
entries (dark_death_mirror is the target; natr_acid_cloud's resolver pin
and the C631 tick points are non-change controls); placement path,
sheet-effect inclusion (`hero_card`) and the capacity branch are
untouched and never conflated with the cast chain.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE
  mode, STOP, owner and workflow status, and confirm the executing
  session id equals `session_id` in `runs/opencode-control/owner.json`.
  On mismatch: do not `begin`, do not launch, consume no start; the
  ownership transfer is the one named external dependency (USER_ACTIONS)
  and work pauses at the pending gate - never bypass the gate and never
  substitute launcher-direct steps for the owner-gated input route. The
  producer-bind and wiring legs are offline and need no game session;
  the gate binds every start of this cycle regardless. Runtime scope
  derives afresh from AGENTS.md and the live STATE mode at begin; no
  inherited launch cap or offline-only limit is carried as policy.
- **Producer bind leg (first start, before any wiring).** Identify the
  native producer for id0's factor percent: the FUN_1400a2b8 getter's
  FUN_14007fb0 argument (modifier id) and the object fields it reads,
  mapped onto state the port already holds for a combat target (target
  skills, worn/status modifier records behind the modifier-manager
  result), using the already-decoded port readers
  (`physical_resist_pct` docstring/code and its callers in
  `magic_entries`) as the map to verify, not as assumed truth. Record,
  for the retained training targets (Zemfira/Ilon in capture70-73 and
  their port-side save/fixture counterparts), every producer input the
  getter needs and whether the port derives it today; a missing input is
  named with its exact native source. If any required input is not
  derivable from port-held state, record the producer join table and
  stop the wiring leg at the decision rule below - do not substitute a
  constant, a fixture value copied from the 2959 test, or a per-entry
  table.
- **Pre-registration (first start, before wiring).** Record the predicted
  factor_pct and resulting amount range for dark_death_mirror at the
  retained sample inputs (intel 11, skill17 1, scale 1.13; targets as in
  capture71/72), computed by the port's own readers from the bound
  producer inputs, with rival readings named with tuples: bound-derivation
  (factor = physical_resist_pct(target_skills, 0, elem_factor_mod_result)
  with the bound inputs), neutral-factor rival (factor fixed at a round
  percent such as 100 - the 2959 test fixture, named as a rival to be
  refuted or bound, never assumed), and refusal-is-correct (no port-held
  input can produce the percent, consumer keeps refusing). Every
  predicted field recorded (factor, damage, amount range, appended
  record shape, pools 50/38 -> 45/28 at the consumer); the retained
  native rolls (2,3,4,5) must lie in the predicted range under the bound
  reading, and the reading must be the one the producer join supports -
  range membership alone does not bind the factor.
- **Wiring leg (same first start, only on a bound producer).** Wire the
  derived inputs at exactly one implicated site: the combat_sim cast
  site (spell_args producer inputs in `step_attack`/state construction)
  or `scenario_demo.spell_cast_projection` (demo-cast) - the site the
  producer bind indicts. The wired percent must be computed from the
  bound producer inputs at call time, never a literal. Acceptance in the
  same pass: RED before the wiring through the intended consumer
  (simulate_battle hero_spell shows missing-factor-pct fallthrough to
  melee, recorded), GREEN after (staged pin through simulate_battle:
  priced cost (5,10), debit to (45,28) from the attempt71 pre-state,
  appended record [0, roll in the bound range, 0x50, 8, -1], target LIFE
  unchanged, totals via the consumer's records/pools), with
  test_magic_entries, test_magic_cost and test_combat_sim green and the
  natr_acid_cloud pin + C631 tick points unchanged as non-change
  controls. If the demo-cast site is the implicated one instead, the
  same staged acceptance runs through spell_cast_projection/run_demo_cast
  state and test_skirmish_ui joins the green set. One contingency fresh
  native cast is authorized ONLY if the bound amount range cannot be
  discriminated from retained rolls: pre-registered before loading,
  hover-verified aim (capture70 is the failure mode), adjacent pre/post
  pool+record reads with no navigation between them, owner session only,
  WM_CLOSE, verified reset; two readouts of one cast are not two casts.
- **Decision rule (fixed before wiring).** The cycle is COMPLETED if the
  producer bind succeeds from port-held inputs and the staged
  simulate_battle (or demo-cast, if that site is implicated) acceptance
  passes RED-then-GREEN with non-change controls intact. If the producer
  join proves a required input is not derivable from port-held state and
  no retained/native observation binds it, the cycle closes PARTIAL at
  the review with the producer join tables and the missing input named,
  and the factor branch parks - no same-branch successor without a new
  bound producer input. If the bound derivation predicts an amount range
  that excludes any retained native roll (2/3/4/5), the derivation is
  refuted: record the refutation, do not wire, and park or pivot inside
  the plan only on a materially different producer reading recorded
  before any further start.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner session
   confirmed before `begin`; mismatch consumes no start and launches
   nothing.
2. First start (bundled): producer bind leg, pre-registered predicted
   factor/amount range with rivals, wiring at the one implicated site
   (only on a bound producer), and staged consumer acceptance with
   non-change controls. Contingency starts: material-change completion
   only (a deferred invalid cast, a wiring/acceptance completion, a
   producer pivot on a recorded refutation). Script, harness and
   in-session fixes live inside the start that uses them. Legs may span
   starts when they materially cannot finish together; starts are not
   quotas per question, and confirmatory casts are one leg of one
   outcome, not separate objectives. No prep-only starts and no
   offline-substitute starts while a verification leg is pending.
3. Early review on acceptance (bound producer wired with consumer
   acceptance, or the not-derivable boundary proven with join tables
   recorded), on a delivery failure with no material method change left;
   in any case after the sixth start of this interval (2965). Unused
   starts are surrendered at acceptance/boundary.
