<!-- re-plan {"cycle_id":"RE-C647","revision":1,"status":"active","type":"product integration: verify one admitted spell entry's full cast-to-effect-to-pool-write chain end-to-end through its real consumer (combat_sim hero_spell and/or input_play demo-cast) - bundled census joining the magic catalog with retained native cast samples to select exactly one not-yet-chain-pinned entry, pre-registered predicted chain, stage-by-stage join against the retained native sample plus one fresh native cast only if an observable stage is missing, and only the implicated fenced fix or the named-stage consumer pin with acceptance in the same outcome - RE-C646 closed PARTIAL at revision 1 with one counted start (2957; interval starts 2958-2960 surrendered at the early boundary review): census named the sole second pair 380/330, pre-registered S1/S2 refuted the generic-kind reading, no fix, mechanism gate parked, no same-branch successor - successor RE-C647/G4 is a genuinely different direction","global_milestone":"G4","baseline_iteration":2957,"review_baseline":2957,"N":4,"latest_review":"reviews/review-RE-C646-r1.md"} -->
# RE-C647/G4 r1 - One spell entry's cast-to-effect-to-pool-write chain, verified end-to-end through its real consumer

[Review C646 r1](reviews/review-RE-C646-r1.md) · [Review C645 r1](reviews/review-RE-C645-r1.md) · [C646 closure](reviews/archive/RE-C646/closure.json) · [C646 final plan](reviews/archive/RE-C646/task-plan-r1.md) · [C646 reports](reviews/archive/RE-C646/iteration-reports.md) · [2957 pair-specific boundary](evidence/rl5-c646-r1-second-pair-pair-specific-20261222.json) · [Magic entries](replay/magic_entries.py) · [Magic cost](replay/magic_cost.py) · [Combat sim](replay/combat_sim.py) · [Input play demo cast](replay/input_play.py)

**RE-C646 closed PARTIAL at revision 1 with one counted start
(2957, completed leg; interval starts 2958-2960 surrendered at the
early r1 boundary review the plan pre-registered on
acceptance/boundary).** The bundled census over the paired family
(kinds 11/12/13/14, base slots 0-9) named exactly one second pair:
enabler 380 (kind 14, no sheet rows, need con 11) + partner 330
(kind 13, wisdom +2, need con 9), both in slot2 (level 14, displayed
con 12; the pair is absent from the E2 base, so cells were crafted
from slot2.sav - recorded deviation, no records invented). The
pre-registered S1 (380 worn, 330 bagged) / S2 (both bagged) fresh
loads, sheet gate verified and F5 placement verified, showed no
generalization: S1 native equals S2 and the base unchanged in
sheet-draw order (wisdom stays 7 with the enabler worn), refuting
the generic-kind prediction (wisdom 9), while the current port
already predicts both cells. The cell-swap leg was not run and parks
with the mechanism gate: its bind path required the six-cell scan's
data flow statically named, which the C645 static leg did not
produce. No fix landed (correctly - a kind-based fix would falsify
the demonstrated pair-specific behaviour); the record-specific
297/381 rule stands (297's row enters iff 381 is worn; 381's own
rows never), the A divergence stands, and per the r1 close rule no
further same-branch successor is scoped. The sheet-effect mechanism
gate parks until a named native structure (the modifier-list
builder's selection inputs, or a candidate scan's data flow into the
Server summation) is identified by other evidence. Parked neighbours
unchanged: 0x20 status-record branch PARKED per C630; Training
cross-record stage unobservable per C629 (consumer tick assertion
landed in C631); tick tail parked after C631; trigger_11 PARKED per
C628; capacity branch PARKED per C627, not mixed in; product-level
clock-gated template rows PARKED per C633. G3 remains PARTIAL; G4
remains PARTIAL (connected progression and ending open).

## Outcome

Verify ONE admitted spell entry's full cast-to-effect-to-pool-write
chain end-to-end through its real consumer: cast debit (EP/AP) ->
effect record append (effect, amount, flags, duration) -> pool write
-> active totals at the consumer, with the predicted chain
pre-registered and joined stage-by-stage against native evidence.
The entry is census-selected inside the first start (below), never
pre-chosen by the planner. One coherent outcome; no prep-only starts
(the census is a bundled leg of the first start, which also verifies
or lands); no seeded records and no invented entries (the consumer
must execute the catalog entry as admitted); no repeat of the
C629-C631 tick cells without a changed factor (the selected entry
and the pool-write stage are the changed factors; the C631
tick-pinned dark_imbecility/gods_ice_blood points are excluded as
the objective and may serve only as non-change controls); placement
path, sheet-effect inclusion (`hero_card`) and the capacity branch
are untouched and never conflated with the cast chain.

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
- **Census/selection leg (first start, before any native load).**
  Join (a) the `load_magic_entries` catalog
  (`replay/magic_entries.py`), (b) the retained native fight/cast
  samples (the formula-100 live captures and the C631 tick-observer
  records under `runs/`), and (c) the two real consumers:
  `replay/combat_sim.py`'s hero_spell path (`load_magic_entries`,
  `resolve_entry_cast`/`resolve_cast` debit-append) and
  `replay/input_play.py`'s demo-cast path (`run_demo_cast`:
  EP/AP debit, `demo_cast_effects` append, `active_totals`). Select
  exactly ONE spell entry meeting every criterion: admitted and
  parses from the catalog; a retained native cast sample exists
  with observable EP/AP debit AND observable appended effect record
  (effect id, amount, flags, duration or the stages the sample
  actually carries, named); a consumer path executes that entry
  without seeding or hand-built records; and the entry's full chain
  (debit + append + pool write) is not already pinned end-to-end
  (the C631 tick-pinned points for dark_imbecility/gods_ice_blood
  are controls only, never the objective). Record before loading:
  the selected entry with its catalog fields, the sample pointers,
  the consumer path, or an empty census. An empty census is the kill
  criterion: it is recorded with the join tables, the cycle closes
  PARTIAL at review, and no same-branch successor follows without a
  new retained native cast structure.
- **Pre-registration (first start, before any load).** For the
  selected entry, record the predicted chain computed by the port's
  own readers (`cast_costs`/`resolve_entry_cast` in magic_entries,
  `resolve_cast` in magic_cost): pools before/after (EP/AP), the
  appended record's fields, and the resulting active totals at the
  consumer - every predicted field recorded, rival readings
  (no-debit, debit-without-append, append-without-pool-write) named
  with their tuples. The 2956 R3 tuple erratum must not recur: a
  recorded tuple includes every stage its reading predicts.
- **Verification leg (first start).** Join the retained native
  sample stage-by-stage against the pre-registered chain (cast
  debit -> effect append -> pool write -> consumer totals). Run one
  fresh native cast through the proven owner-session route ONLY if
  a needed observable stage is missing from retained samples:
  pre-registered before loading, sheet/pool gate confirmed on the
  frame before relying on any readout, full readout sampled, F5/
  placement checked where the reading depends on it, WM_CLOSE,
  verified reset; two readouts of one cast are not two casts. A
  readout whose gate/placement mismatches intent is INVALID -
  recorded as a delivery failure, not evidence - and is repeated
  inside the same start only after a material method change;
  otherwise it defers to a contingency start. A deviant but valid
  stage is repeated as a fresh cast inside the same start before
  the analysis concludes.
- **Decision rule (fixed before loading).** The chain is VERIFIED if
  every stage the retained/native evidence carries matches the
  pre-registered prediction at the consumer (debit, append fields,
  pool write, totals), with any missing stage named as a limit, not
  filled by assumption. A stage divergence that the evidence binds
  to one site triggers the fenced fix below. An empty census, or a
  chain whose decisive stage no retained sample and no feasible
  fresh cast can observe, closes PARTIAL: the census/join tables and
  the unobservable stage are recorded as the boundary, and no
  same-branch successor is scoped without a new retained native
  cast structure.
- **Conditional fix or pin (same outcome).** On a bound divergence,
  land only the implicated fenced site - exactly one of
  `magic_cost.resolve_cast`, `magic_entries.resolve_entry_cast`,
  the combat_sim cast debit/append site, or the input_play
  demo-cast site - expressing the native stage behaviour, never a
  per-spell special case unless the bound reading is itself
  per-entry in the catalog data. Acceptance in the same pass:
  discriminating control RED before the fix through the intended
  consumer and GREEN after (selected entry's debit + appended record
  + totals match native; already-pinned entries' consumer outputs
  unchanged as non-change pins, C631 tick points included);
  `test_magic_cost`, `test_magic_entries`, `test_combat_sim` green
  (plus `test_skirmish_ui` if the demo-cast site is implicated). If
  the chain verifies as-is, land instead the named-stage consumer
  pin in the same pass: a product test asserting debit + append +
  totals for the selected entry at the implicated consumer, staged
  so each stage could fail independently (max-rounds/pool truncation
  pattern of C631), never a whole-suite rerun ritual.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. First start (bundled): census/selection leg, variant/sample
   preparation + re-read, pre-registered predicted chain, native
   sample join (and the one fresh cast only if a needed stage is
   missing), analysis, and - on a bound divergence or a verified
   chain - the fenced fix with acceptance or the named-stage pin.
   Contingency starts (3 remain after the first): material-change
   completion only (a deferred invalid cast, a deviant-stage repeat
   that could not finish, a fix/pin completion). Script, harness and
   in-session fixes live inside the start that uses them. Legs may
   span starts when they materially cannot finish together; starts
   are not quotas per question, and confirmatory casts are one leg
   of one outcome, not separate objectives. No prep-only starts and
   no offline-substitute starts while a verification leg is pending;
   the census is offline by design and bundled, never a standalone
   start.
3. Early review on acceptance (chain verified and pinned, or a bound
   divergence fixed with consumer acceptance, or the boundary proven
   with the census/join tables recorded), on a delivery failure with
   no material method change left; in any case after the fourth
   start above 2957 (2961). Unused starts are surrendered at
   acceptance/boundary.

## Verification and limits

`python tests/test_magic_cost.py` (cost/debit arithmetic),
`python tests/test_magic_entries.py` (catalog parse, resolve_entry_cast,
effect records), `python tests/test_combat_sim.py` (hero_spell
consumer, tick pins unchanged), `python tests/test_skirmish_ui.py`
only if the demo-cast site is implicated, plus
`python tools/validate_evidence.py` and workflow status for the probe
evidence. Claims cover only the selected entry's chain stages actually
observed (retained sample and/or the one fresh cast) at their recorded
pools/levels; they do not prove other spell entries, other schools,
NPC casts or fresh-hero parity, and no parity claim is made for
entries the census did not select or stages the evidence does not
carry. Limits carried stand: the 0x20 re-apply branch stays PARKED
per C630 (no admitted hero_spell producer can mint 0x20 - a selected
entry whose appended record carries 0x20 would be a new producer
structure, recorded as such, never seeded); product-level
clock-gated template rows stay PARKED per C633; the Training
cross-record stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628; the capacity
branch stays PARKED per C627 and is not this question; the
sheet-effect mechanism gate stays parked per C646 (reopening only
on a named native structure). G4 remains PARTIAL after this cycle in
every outcome short of the selected chain verified/pinned or fixed
with consumer acceptance, and even then connected progression and
the ending remain open; G3 remains PARTIAL with its parked sheet-
effect boundary; G2 remains PARTIAL with trigger_11 parked. RL_24/
P55/Diary (C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy writes, no
push, no game data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2957** (RE-C646 closed PARTIAL at one counted start
2957; interval starts 2958-2960 surrendered at the boundary review).
Review baseline **2957** (factual STATE high-water covered by the
C646 r1 review). N = **4** (shortened from the default min(6, 10) for
the concrete census-kill risk stated in Outcome). First possible
start **2958**; review due when the fourth start above 2957 is
consumed (2961) or earlier on acceptance/boundary. Cycle hard maximum
10 unique starts.

## Close rule

COMPLETED only if the selected entry's chain is verified stage-by-stage
against native evidence (debit, append fields, pool write, consumer
totals) and the outcome lands in the same pass: either the implicated
fenced fix with red-then-green consumer acceptance (already-pinned
entries unchanged), or - where the chain already verifies - the
named-stage consumer pin asserting debit + append + totals for the
selected entry. PARTIAL otherwise - census empty under its kill
criterion, a decisive stage unobservable in retained samples and by
the one feasible fresh cast, or a delivery failure with no material
method change left - the boundary then recorded with the census/join
tables and the unobservable stage named, and no further same-branch
successor scoped without a new retained native cast structure. No
rival families beyond the catalogued admitted entries and their
retained rivals, no seeded records, no invented entries, no formula
fits, capacity branch not mixed in, no repeat of the C629-C631 tick
cells without a changed factor.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
