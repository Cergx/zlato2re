# Review RE-C647 r2 - start 2959 joined dark_death_mirror's chain stage-by-stage against the retained native captures (EP exact, AP priced bound by capture72's clean second cast, append shape exact, pool write, effect not damage) and landed the staged resolver pin, but the r2 plan's named consumer acceptance through simulate_battle was not achieved: combat_sim passes no factor/draw inputs, the resolver refuses with missing-factor-pct and the hero action falls through to melee, and the pin's factor_pct=100/draw_rng=0.5 are test fixtures no retained native evidence binds - so the honest close is PARTIAL at revision 2 (2958+2959 preserved, starts 2960-2964 surrendered), with successor RE-C648/G4 binding the POISON_DMG factor inputs from their native producer and wiring the combat consumer

**Verdict: ACCEPT 2959 as executed and recorded, with the material qualification
that its "chain VERIFIED" holds at the resolver, not at the r2 plan's named
simulate_battle consumer. Decide close_partial: RE-C647 closes PARTIAL at
revision 2 (two counted starts 2958+2959, both completed legs; r2 interval
starts 2960-2964 surrendered at this early boundary review). The COMPLETED
branch recommended by the primary is rejected on one conjunct of the r2
plan's own acceptance (lines 131-149, 117-130): the plan required the
named-stage pin through `simulate_battle(hero_spell='dark_death_mirror')`
staged so each stage could fail independently, and a PARTIAL close if a
decisive stage cannot be observed/bound on current evidence. Consumer totals
through simulate_battle cannot be observed today because the cast never
completes there (below). Continuing 2960-2964 under the unchanged r2 plan is
also rejected: no remaining start under that plan can supply the missing
factor without first binding its native producer, which is a reframed
outcome (consumer completion), not a continuation of the census/join leg.
An in-cycle r3 revision was rejected for the same reason - binding the
factor producer and wiring combat_sim is the successor's outcome, and
closing honestly with surrendered starts is cleaner than preserving this
cycle's accounting for a different question. No factor value was invented
into product code, correctly.

## What 2959 actually established

- Corrected census and pre-registration are sound: dark_death_mirror
  (DARK id5, base_ap 10/k_ap 0, base_ep 0/k_ep 5, aimed_cast 1,
  IDSPEC_POISON_DMG id0 base 0/k10 flags 65) with intel 11/skill17 1
  (scale 1.13) -> EP5/AP10, pools 50/38 -> 45/28, record
  [0, roll in [1,11], 0x50, 8, -1]; the 2958 enumeration omission is
  recorded explicitly.
- Stage join against the retained captures is exact where the retained
  evidence is clean: EP debit -5 in every cast (capture71 50->45,
  capture72 second cast 45->40, capture73 50->45); AP priced 10 bound by
  capture72's second cast (post 45/13 -> post_final 40/3), with the
  first-cast 38->13 (-25) named driver-sequence contamination (turn-start
  pre-read plus navigation between reads), corroborated by s29/s52;
  append shape exact - native [0,2,80,8,-1] (capture71 Zemfira),
  [0,4,80,8,-1] (capture72 Zemfira), [0,2,...] on Ilon (capture72
  post_final), [0,5,80,8,-1] (capture73), every roll in [1,11]; pool
  write at the resolver; target LIFE unchanged (Zemfira 44, Ilon 99) -
  an effect append, not damage.
- The staged pin landed at resolver level
  (`tests/test_magic_entries.py::test_resolve_entry_cast_dark_death_mirror_chain`):
  refusal without factor/draw inputs, priced cost (5,10), debit (45,28),
  append [0, roll in [1,11], 80, 8, -1], target LIFE unchanged, each
  asserted separately so one stage can fail alone. The pin also asserts
  the consumer gap itself (refusal `missing-factor-pct` without inputs),
  which is honest recorded behaviour, not consumer completion.

## The discriminating limit (why PARTIAL, not COMPLETED)

The r2 plan's consumer is simulate_battle hero_spell (combat_sim
`step_attack`, lines ~338-365) and/or the demo-cast projection
(`scenario_demo.spell_cast_projection` -> `input_play.run_demo_cast`).
Reviewer re-read both call sites: combat_sim passes spell_args
{intel, skill17, school_skill, target_energy} and `amount_draw=0` only;
on refusal the hero action falls through to the melee/range path.
`spell_cast_projection` likewise passes no factor/draw inputs (its
fail-closed refusals pass through verbatim, and its pinned entry is
dark_boiling_blood, a HEALTH_CURRENT arm needing no factor). For
IDSPEC_POISON_DMG (id0, in IDSPEC_DMG_DRAW) `resolve_entry_cast` requires
an explicit `factor_pct`: either supplied directly, or derived from
`elem_factor_mod_result` + `target_skills` via
`effect_rows.physical_resist_pct` (the FUN_1400a2b8-family getter percent
over the explicit FUN_14007fb0 result). Neither consumer supplies either.
The landed pin therefore supplies `factor_pct=100, draw_rng=0.5` as test
fixtures. Discriminating-power note: stale output or an unchanged input
would NOT explain the native join (records appear on hover-verified
targets with caster debits in the same captures, rolls vary 2-5), but the
pin's amount-range assertion [1,11] does NOT discriminate factor 100 from
the native getter percent - any factor yielding damage >= 5 passes the
same stages. The factor value that produced native rolls 2/3/4/5 is
unbound, so a product-code constant would be invented; 2959 correctly
refused to land one, and correspondingly cannot claim the simulate_battle
stage.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through its sole
NEXT (Iteration: 2959, 2959 done line), LOOP, the RE-C647 r2 TASK_PLAN
(outcome, decision rule, conditional fix/pin), REPORTS 2958+2959
(archived verbatim to `reviews/archive/RE-C647/iteration-reports.md`;
final r2 plan archived to `reviews/archive/RE-C647/task-plan-r2.md`,
sha256 e7c372f9..., matching the r1-to-r2 receipt's next-plan hash),
GLOBAL_PLAN, USER_ACTIONS, `reviews/workflow-status.json` and
`re_workflow.py status` (RE-C647 r2, N=6, counted 2958+2959, review
pending on acceptance), the C647 r1 review and r1-to-r2 receipt, the
C646 closure/receipt as close precedent, the 2959 evidence file, the raw
capture70-73 JSONs (pre/post/post_final pools and records re-read by the
reviewer, values above), the resolver pin in test_magic_entries, the
combat_sim spell site and spell_args, scenario_demo/input_play demo-cast
sites, and the magic_entries/magic_cost/effect_rows factor paths
(missing-factor-pct gate, IDSPEC_DMG_DRAW arm, physical_resist_pct
getter). Owner gate: `runs/opencode-control/owner.json` names session
01a29631...; STOP absent (both verified). Limits: the reviewer did not
re-run native casts, tests, game or builds (the 2959 report records
test_magic_entries 27 OK, test_magic_cost OK, test_combat_sim OK; the
parent runs checks after the owners finish), and did not bind the native
factor value - that bind is the successor's first leg.

## Labels

- Native/captured (proven, recorded scopes): capture71 EP-5 debit +
  hover-verified append on Zemfira; capture72 second-cast clean
  EP-5/AP-10 + appends on Zemfira and Ilon; capture73 first-cast shape;
  capture70 unverified-aim control (record on the hero himself); s29/s52
  clean priced deltas.
- Calculated/port: resolver chain for dark_death_mirror verified stage
  by stage with explicit test factor/draw fixtures; priced costs and
  append shape are port-computed from catalog readers and match native.
  UNKNOWN: the native factor_pct (and draw) for this entry/targets, hence
  any simulate_battle/demo-cast completion for POISON_DMG entries;
  spellbook grid geometry (open minor since 2026-12-13); chain behaviour
  for other entries/schools.
- PORT_ONLY throughout for port pool/record values; no parity claim for
  the combat consumer, which today refuses this cast.

## G4 and the RE-C648 successor direction

G4 (travel, combat, quests, ending) remains PARTIAL. RE-C647 closes
PARTIAL (prepared in this dispatch; archive and closure in
`reviews/archive/RE-C647/`). Successor **RE-C648/G4** (baseline/review
baseline 2959, **N=6**, first start 2960): make a POISON_DMG hero_spell
cast complete through its real combat consumer by binding its inputs
from the native producer - no invented constants, no per-spell special
case. (0) Pre-begin owner-session gate as inherited cycles (mismatch
consumes no start). (1) First start bundled: identify the producer
chain statically - the FUN_1400a2b8 getter's FUN_14007fb0 argument and
inputs for id0, mapped onto port-held state (target skills and the
modifier-manager result the port already computes, or a documented
proof that some input is not port-derivable) - and pre-register the
predicted factor/draw and resulting amount range against the retained
native rolls (2/3/4/5 in capture70-73) BEFORE any wiring; rivals named
(neutral/derived factor, refusal-is-correct for this consumer). (2) Wire
only the implicated site - exactly one of the combat_sim cast site
(spell_args producer inputs) or scenario_demo.spell_cast_projection -
expressing the bound getter percent, with red-then-green consumer
acceptance in the same pass: before the fix
`simulate_battle(hero_spell='dark_death_mirror')` shows the
missing-factor-pct fallthrough; after, the staged pin asserts debit +
append + pool write through simulate_battle (max_rounds truncation so
each stage fails independently), with test_magic_entries/test_magic_cost/
test_combat_sim green and natr_acid_cloud + C631 pins unchanged as
non-change controls. (3) If the producer input proves not derivable
from port-held state and no retained/native observation binds it, close
PARTIAL at the review with the producer join tables and park the factor
branch - no same-branch successor without a new bound input. N=6 is the
workflow default for a fresh cycle; unused starts surrender on
acceptance/boundary. No seeded records, no invented entries, no 0x20
re-apply (C630 parked), no clock-gated template rows (C633 parked),
capacity branch and sheet-effect mechanism gate not mixed in (C627/C646
parked). Runtime scope derives afresh from AGENTS.md and the live STATE
mode at begin; no inherited launch cap; a contingency fresh native cast
to bind the factor is authorized only if the static/retained legs leave
the amount range undecided, hover-verified with adjacent reads.

## User assistance

The owner record names session 01a29631... and STOP is absent, so under
standing authorization no operator action is required; the successor's
first legs are static/offline and need no session unless the contingency
cast fires, which the pre-begin owner gate covers (mismatch consumes no
start). Optional user actions do not block the successor, and
UA-C023-ATTACH remains deferred and optional.
