<!-- re-plan {"cycle_id":"RE-C631","revision":1,"status":"active","type":"product integration: live whole-list tick witness on the reachable branch (a real 0x10 record expiring at a combat round-end whole-list tick in a simulate_battle fight through real hero_spell cast appends, the shifted record processed fully in the same tick under the documented native walk; expiry-reachability census plus pre-registered seed sweep first, no direct seeding as acceptance)","global_milestone":"G4","baseline_iteration":2860,"review_baseline":2860,"N":3,"latest_review":"reviews/review-RE-C630-r2.md","cycle_hard_max":10,"next_iteration":2861,"review_by_iteration":2864,"review_by_exclusive":true,"review_due_after_iteration":2863,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C631 r1/G4 - Live whole-list tick witness on the reachable branch: expiry-reachability census, then older-0x10-expires-with-shifted-record-fully-processed in a real fight

[Review C630 r2](reviews/review-RE-C630-r2.md) · [C630 closure](reviews/archive/RE-C630/closure.json) · [C630 r2 final plan](reviews/archive/RE-C630/task-plan-r2.md) · [C630 reports](reviews/archive/RE-C630/iteration-reports.md) · [Review C629](reviews/review-RE-C629.md) · [Effect rows](replay/effect_rows.py) · [Combat sim](replay/combat_sim.py) · [Magic entries](replay/magic_entries.py) · [Combat sim tests](tests/test_combat_sim.py)

**Predecessor RE-C630 closed PARTIAL at three starts
(2858-2859 partial in r1, 2860 completed in r2; cycle
baseline 2857, seven ceiling starts surrendered).** Fight
sampling over eight entries x two seeds produced only
0x10-bearing survivors (flags 0x450) and zero 0x20 records;
the r2 analytic census over ALL admitted entries then
proved rival (b) for the hero_spell producer set: zero
BUFF-arm specials carry the 0x20 flag (93 carry 0x10), and
only the IDSPEC_BUFF append arm can mint a 0x20 record
(record flags = first-ported-special flags | 0x400), so no
admitted entry can append a 0x20 record through this
consumer. The 0x20 re-apply branch of the native walk
therefore stays model-pinned and is PARKED at product
level (reopening only on a genuinely new producer with a
real consumer; the NPC side never casts in the port and
`effect_battery` has no product caller, so neither
outside-set route in 2860's scope limit qualifies today).
The pinned gods_ice_blood control's non-expiry is explained
by the r1 review's arithmetic (defeat at round 6 before the
tick-8 expiry); other sampled entries were not individually
computed. The trigger_11 pedestrian edge stays PARKED per
C628; the capacity branch stays PARKED per C627; the
level-4 worn-effect divergence stays the C619/C623
boundary. G2, G3 and G4 remain PARTIAL.

## Outcome

In the `simulate_battle` combat consumer, a fight driven
by real in-fight cast appends (the admitted `hero_spell`
route through `resolve_entry_cast`: main+side effect rows
appended to the target actor's record list) carries two
timed 0x10 records on one actor to a round-end whole-list
tick at which the older record expires and is removed
while the shifted record is then processed fully in that
same tick (the documented native walk for the removal+shift
branch: after a 0x10 removal the shifted-in record is
processed fully, including the index-0 wrap corner where
the port resumes at the shifted record), with the fight's
resulting record list equal to the hand-computed whole-list
walk over the same appended records; or the completed
expiry-reachability census shows no admitted entry/seed
reaches an expiry tick undecided with two live records
under the pinned parameters (named entry/arm/flag/duration/
fight-length boundary), and this cycle closes PARTIAL at
the r1 review with the whole tick tail parked at product
level. The tick model is already native-derived and pinned
(`tick_timed_durations` for FUN_1405719c, pinned at model
level in 2765 and pre-registered in 2855), and whole-list
ticking at round end is already the `combat_sim` wiring
with single-producer 0x450 records pinned by the
`gods_ice_blood` hero-spell tests - so this cycle adds no
model claim, only the product-level witness of the
removal+shift branch that admitted producers can reach.
This acceptance is genuinely different from C630's (which
required a 0x20-bearing newer record repacking): a
0x10+0x10 expiry does not meet C630's outcome, and the
0x20 re-apply branch is explicitly out of scope here.
Direct seeding of a records list is not consumer
acceptance. No retreat-search reruns beyond the
pre-registered seed-sweep criteria, no formula fits, no
widened gates, no invented spell entries, no pool inflation
or parameter changes to manufacture a fight length the
consumer's pinned parameters do not reach. N=3 is shortened
from the workflow default 6 for the concrete bounded
shape: one expiry-reachability census start, one acceptance
start only on a census candidate, one conditional
defect-fix/confirmation start; unused starts are surrendered
on early review.

- **Expiry-reachability census first (offline, one
  start, 2861).** Over ALL admitted entries
  (`load_magic_entries`), classify through the exact
  `step_attack` hero_spell inputs (spell_args intel 11,
  skill17 1, school_skill 1, target_energy 50,
  amount_draw 0; no factor/resist/draw/clock/side-row
  inputs; default hero_pools (50, 38), EP persistent, AP
  recomputed per turn): the resolver's first ported
  special and its arm in `resolve_cast`; the record flags
  that arm appends through the hero_spell route (BUFF
  append: special flags | 0x400; DMG ids 0/1: the
  0x50/0x41 constants; other arms: none); packed duration
  from base/k through the resolver's time path (nonzero
  only when flags & 0x38 and the packed total > 0); EP/AP
  cost per cast and affordable cast count before the older
  record's expiry round (first cast round + packed
  duration - 1, ticks at elapsed 1 per round while the
  fight is undecided at round end); and the fight's
  reachable undecided rounds under the pinned parameters,
  probed by a deterministic `simulate_battle` seed sweep
  whose qualifying instance is pre-registered by criteria
  (entry, seed, at least two live records on the target at
  tick-1, expiry tick reached undecided) before any
  acceptance assertion. Positive control pinned before
  trusting reachability: gods_ice_blood classified flags
  0x450, five affordable casts, final field3 0x300..0x700,
  defeat at round 6 before the tick-8 expiry (test_combat_sim
  plus the r1 review's arithmetic) - the known negative
  instance the census must reproduce. Refusals under these
  inputs (`missing-factor-pct`, `missing-resist-inputs`,
  targeting, unaffordable, no-cost-fields) are recorded per
  entry as the consumer-input boundary they are.
  Pre-register the rivals before classifying: (a) a
  qualifying entry/seed exists - two timed 0x10 records are
  live at tick-1 and the fight reaches the expiry tick
  undecided; (b) no admitted entry's records expire before
  the fight outcome ends every reachable fight under the
  pinned parameters; (c) records expire only singly (fewer
  than two live at any expiry tick). Record per entry:
  first ported special, arm, record flags, packed duration,
  affordable casts, expiry round vs fight-end round.
- **Consumer acceptance (2862, only on a census
  candidate).** Drive the qualifying entry/seed through
  `simulate_battle` itself (batch consumer, so no window
  sizes) and assert at the expiry-tick stage - observable
  by running the same fight truncated at `max_rounds` =
  tick-1 and at the tick, since the consumer returns final
  records - that the older record is present before the
  tick, removed at that round-end tick, the shifted record
  processed fully in the same tick (its field3 decremented
  by that tick, not deferred), and the post-tick record
  list equal to the hand-computed whole-list walk over the
  appended records. Hand computation is the basis; a direct
  `tick_timed_durations` call over the appended records is
  the cross-check, not the acceptance.
- **Defect fix only on shown divergence (2863,
  conditional).** If the fight result diverges from the
  hand walk over the same appended records, fix that
  implicated site (round-end tick wiring in `combat_sim`,
  or the append join in `magic_entries`), pinned by a
  failing-then-passing `test_combat_sim` test. No other site
  changes; no gate widening, no constant fits. If the
  consumer already matches the walk at acceptance, no
  product change lands, the acceptance is the pin, and
  2863 is surrendered unused via early review.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. This cycle is offline PORT_ONLY (no
   game session planned or allowed by this plan); if a
   native discriminant later becomes necessary, it needs a
   separately reviewed plan revision under standing
   authorization derived afresh from AGENTS.md and the
   live STATE mode - the zero counts here are this
   plan's scope, not a project limit.
2. Expiry-reachability census over all admitted entries
   plus the pre-registered seed sweep (2861); acceptance
   fight only on a census candidate (2862); conditional
   defect fix in the same outcome when a divergence shows
   (2863). If the census proves no candidate, do not spend
   the remaining starts inventing one - early review on
   the boundary.
3. Early review on acceptance or boundary; in any case
   after the third start above 2860 (2863). At that review
   this cycle closes honestly. Unused starts surrendered.

## Verification and limits

`python tests/test_combat_sim.py` (the hero-spell /
round-end tick consumer surface) and
`python tests/test_effect_rows.py` (the model walk
cross-check), plus `python tools/validate_evidence.py`
and workflow status for the census evidence.

All comparisons are deterministic offline PORT_ONLY
sharing the ported native-derived tick model; no native
draw, turn or frame is claimed, and no window sizes apply
to this batch consumer. Limits carried from C604-C630
stand: the port's combat round-end convention is elapsed
1 per round for the whole-list tick, one admitted save
fixture underlies the spell-entry data, and product-level
clock-gated rows stay a named limit unless a castable
entry in this route produces one (model-pinned in 2766) -
not creep for this cycle. If an expiry witness can enter
only by direct model seeding that bypasses every cast
producer, that is the boundary to name, not a fixture to
quietly substitute for consumer acceptance. G4 remains
PARTIAL after this cycle in every outcome (connected
progression and ending stay open, and the C607
Training-consumer stage stays unobservable per C629); G2
remains PARTIAL with the trigger_11 edge parked; G3
remains PARTIAL with the capacity branch parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates. No
authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2860** (RE-C630 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review
baseline **2860** (factual STATE high-water covered by
the C630 r2 review). N = **3**, shortened from the
workflow default 6 for the concrete shape above (one
census start, one conditional acceptance start, one
conditional defect-fix start). First possible start
**2861**; review due when the third start above 2860 is
consumed (2863) or earlier on acceptance/boundary.

## Close rule

At the r1 review this cycle closes honestly: COMPLETED
only if older-expires-with-shifted-record-fully-processed
is observed at a round-end tick in the fight consumer
(truncation stages tick-1/tick) with post-tick records
equal to the hand-computed walk (product change only if a
shown divergence required it). PARTIAL if the completed
census shows no admitted entry/seed reaches an expiry tick
undecided with two live records (named entry/duration/
fight-length boundary), if records expire only singly, or
if the only route to an expiry witness is direct seeding
bypassing every cast producer. No retreat-search reruns
beyond the pre-registered seed-sweep criteria, no native
session, no formula fits, no pool inflation, no parameter
changes.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
