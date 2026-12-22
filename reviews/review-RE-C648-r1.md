# Review RE-C648 r1 - start 2960 statically bound the poison factor producer (FUN_1400a2b8 = FUN_14007fb0(base = target skill 20, id 3) + skill bonuses, clamp [0, 90]) but proved a required producer input - the target actor's effect-3 modifier records - is not modeled in the port's battle state (target skills are template-readable but never passed in; worn rows for Zemfira/Ilon do not exist in the battle), so per the r1 decision rule the wiring leg stopped with no fix and no invented factor - honest close PARTIAL at revision 1 (one counted start 2960, completed; interval starts 2961-2965 surrendered), factor branch PARKED, successor RE-C649/G4 takes a factor-free spell arm through its real combat consumer

**Verdict: ACCEPT 2960 as executed and recorded, with one mechanism
qualification below. Decide close_partial: RE-C648 closes PARTIAL at
revision 1 (one counted start 2960, completed; interval starts
2961-2965 surrendered at this early boundary review). The COMPLETED
branch is rejected on the r1 plan's own decision rule: the plan
required the producer bind to succeed from port-held inputs and the
staged simulate_battle acceptance to pass RED-then-GREEN; 2960 proved
a required input (the target's effect-3 modifier records behind
FUN_14007fb0's result) is not derivable from port-held battle state
and no retained/native observation binds it, so the wiring leg
correctly stopped and the consumer acceptance cannot be claimed.
Continuing 2961-2965 under the unchanged r1 plan is rejected: no
remaining start under that plan can supply the missing records - the
battle state has no NPC worn-row producer at all (below), and a fresh
cast cannot bind the factor either (below). An in-cycle r2 revision
is rejected for the same reason the plan itself fixed: "no
same-branch successor without a new bound producer input" - modelling
NPC modifier records into the battle would be that same branch, and
2960 found no port-held source for those records to model from. No
factor constant was substituted, no per-entry table added, no product
code changed, correctly.

## What 2960 actually established

- The native producer is statically bound from the decompiled
  FUN_1400a2b8 (Server.dll, `runs/re-2960/q-1400a2b8-console.log`,
  reviewer re-read the full decompile): modifier aggregate
  FUN_14007fb0 runs with base = FUN_1400cb64(target, 0x14) = the
  target's skill 20 and modifier id 3; the result is rounded, +10 for
  each of target skills 17/1/20 above 4, +30 when the addon setting
  (DAT_1407fc64+0x8c) is on and skill 1 above 14, clamped to [0, 90].
  The port's `effect_rows.physical_resist_pct` matches this shape
  (round(mod_result) + the same skill bonuses + clamp), with the
  caller-side obligation that mod_result be FUN_14007fb0 over the
  skill-20 base and the target's effect-3 rows - which is exactly the
  input the battle does not hold.
- The producer join table is exact about what the port holds today:
  target skills 20/17/1 are readable from `replay/persons_template.py`
  skill pairs but are not passed into `simulate_battle` (its
  spell_args carry only intel/skill17/school_skill/target_energy);
  the addon setting is port-held and passed explicitly; the target's
  effect-3 modifier records are MISSING - `new_battle_state` models
  only status records per actor (empty on Zemfira before the cast in
  capture71) and no worn-item rows for Zemfira/Ilon exist anywhere in
  the battle (reviewer verified: worn handling in combat_sim is
  hero ammo stacks only, `worn_first_ammo`/`demo_hero_ammo`).
  `modifier_value` (FUN_14007fb0) itself is ported, so the gap is the
  input rows, not the aggregation.
- 2960 recorded the missing input and stopped the wiring leg per the
  decision rule: no product code, no tests, no invented constants.
  The 2959 resolver pin's factor_pct=100 remains an unbound test
  fixture on the record.

## Qualification on the discrimination note (reviewer correction)

2960's evidence note says the appended amount roll is "independent
of the factor". The conclusion (retained rolls cannot bind the
factor) stands, but the mechanism is not independence: reviewer
re-read `effect_rows.row_damage` - for this entry's flags (0x41,
bits 0x40) damage = round((factor_pct * RD_C_FACTOR + RD_C_BASE) *
amount) with RD_C_FACTOR = -0.01f (bytes 0a d7 23 bc) and
RD_C_BASE = 1.0f, i.e. damage = round((1 - factor_pct/100) * 11) at
the retained amount. So the retained rolls 2/3/4/5 do exclude high
factors (a roll of 5 requires damage >= 5, roughly factor <= 59),
but they do not pinpoint any factor value, and the 2959 fixture
factor_pct=100 predicts damage clamped to 1 - a value the pin's
[1, 11] range assertion passes vacuously. A fresh cast at this
amount likewise cannot bind the factor for wiring purposes: rolls
are draws bounded by damage, so even repeated casts would at best
statistically bound Zemfira's percent - a per-target constant, not
the bound producer computation the plan required, and circular
without the missing records to predict from. This strengthens, not
weakens, the park.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through its
sole NEXT (Iteration: 2960, 2960 done line), LOOP, the RE-C648 r1
TASK_PLAN (outcome, decision rule, bundled first start), REPORTS
2960 (archived verbatim to `reviews/archive/RE-C648/iteration-reports.md`;
r1 plan archived to `reviews/archive/RE-C648/task-plan-r1.md`, sha256
4158c62a..., matching the RE-C647-to-RE-C648 receipt's next-plan hash),
GLOBAL_PLAN incl. Current strategy and the G4 ledger row, USER_ACTIONS,
`reviews/workflow-status.json` and `re_workflow.py status` (RE-C648 r1,
N=6, counted [2960], review pending on the early boundary), the C647 r2
review and RE-C647-to-RE-C648 receipt as close precedent, the 2960
evidence file, the raw FUN_1400a2b8 decompile log (every constant above
re-read by the reviewer), and the actual consumer chain:
`effect_rows.physical_resist_pct` + `modifier_value`,
`magic_entries.resolve_entry_cast` (missing-factor-pct gate for ids
0/1/2 via elem_factor_mod_result + target_skills), `combat_sim`
new_battle_state/spell_args/step_attack (no target skills, no
elem_factor_mod_result, no worn rows; refusal falls through to the
melee path), `scenario_demo.spell_cast_projection` (likewise no factor
inputs), `persons_template` skills parsing (template-side source, not
battle-held), and `row_damage` in effect_rows (the qualification
above). Owner gate: `runs/opencode-control/owner.json` names session
01a29631-a674-713f-b973-51fb33ade9af; STOP absent (both verified).
Limits: the reviewer did not re-run the Ghidra decompile, tests, game
or builds (2960 changed no code or tests; the parent runs checks after
the owners finish), and did not search for NPC worn-row sources beyond
the battle-state join 2960 recorded - the successor direction below
deliberately does not depend on one.

## Labels

- PROVEN_STATIC (recorded scope): the FUN_1400a2b8 getter semantics
  and their match to `physical_resist_pct`'s shape, from the retained
  decompile; the battle state's lack of any NPC modifier-row producer,
  from the consumer code itself.
- Calculated/port: nothing new executes - simulate_battle and the
  demo-cast projection still refuse dark_death_mirror with
  missing-factor-pct (melee fallthrough in combat, verbatim refusal in
  the demo cast), unchanged by 2960.
- UNKNOWN (parked): the target effect-3 modifier records for
  Zemfira/Ilon and hence the native factor percent for this entry;
  reopening needs a new bound producer input - a port-held source of
  NPC worn/modifier rows proven against native - not another cast at
  this amount.

## G4 and the RE-C649 successor direction

G4 remains PARTIAL. RE-C648 closes PARTIAL (prepared in this dispatch;
archive and closure in `reviews/archive/RE-C648/`). The factor branch
parks per the r1 decision rule - no same-branch successor. Successor
**RE-C649/G4** (baseline/review baseline 2960, **N=6**, first start
2961) takes a factor-free spell arm through its real combat consumer:
dark_boiling_blood (IDSPEC_HEALTH_CURRENT) is the named target - its
arm needs no factor_pct, its resolver end-to-end values (EP13/AP20,
delta 20 at LIFE 80) are pinned in tests from earlier live work, and
simulate_battle already runs it at fight level, but no staged
per-cast native join through the combat consumer exists. (0) Pre-begin
owner gate as inherited cycles. (1) First start bundled: census the
retained families explicitly (live-formula70-73, s29/s52, s54/s55
cast captures and the ap-writers session55 record) for a retained
dark_boiling_blood cast carrying EP/AP debit + LIFE delta; if none,
run exactly one pre-registered fresh native cast on the proven
capture71 route (book -> dark tab -> correct slot, hover-verified aim
at Ilon, adjacent pre/post pool+LIFE reads with no navigation between
them, owner session only, WM_CLOSE, verified reset) - predicted
EP13/AP20 debit and delta = 25% of the target's current LIFE recorded
before loading, with the amount/LIFE rival readings named. (2) Join
stage-by-stage and land the staged acceptance through
`simulate_battle(hero_spell='dark_boiling_blood')` by max_rounds
truncation (refusal-before when EP < 13 falls back, per-cast debit to
pools, LIFE write), each stage failing independently, with
test_magic_entries/test_magic_cost/test_combat_sim green and the
dark_death_mirror resolver pin + natr_acid_cloud + C631 tick points
unchanged as non-change controls; fix only the implicated site on a
bound divergence. (3) If the retained census and the one fresh cast
cannot bind the debit/delta pair (delivery failure with no material
method change left, or a refuted prediction), close PARTIAL at the
review with the join table recorded. N=6 is the workflow default;
unused starts surrender on acceptance/boundary. No seeded records, no
invented entries, no 0x20 re-apply (C630 parked), no clock-gated
template rows (C633 parked), capacity branch and sheet-effect
mechanism gate not mixed in (C627/C646 parked), and no return to the
POISON_DMG factor without a new bound producer input. Runtime scope
derives afresh from AGENTS.md and the live STATE mode at begin; no
inherited launch cap.

## User assistance

The owner record names session 01a29631... and STOP is absent, so
under standing authorization no operator action is required; the
successor's census leg is offline and its one contingency cast runs
only in the owner session under the pre-begin gate (mismatch consumes
no start). Optional user actions do not block the successor, and
UA-C023-ATTACH remains deferred and optional.
