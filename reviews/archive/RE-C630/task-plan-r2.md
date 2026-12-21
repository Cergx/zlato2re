<!-- re-plan {"cycle_id":"RE-C630","revision":2,"status":"active","type":"product integration: live status-record aging at combat round end (two timed records carried on one actor in a simulate_battle fight through real hero_spell cast appends; the older expires at a round-end whole-list tick while a 0x20-bearing newer repacks under the documented native walk; analytic producer census over all admitted entries first, no direct seeding as acceptance)","global_milestone":"G4","baseline_iteration":2857,"review_baseline":2859,"N":2,"latest_review":"reviews/review-RE-C630-r1.md","cycle_hard_max":10,"next_iteration":2860,"review_by_iteration":2862,"review_by_exclusive":true,"review_due_after_iteration":2861,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C630 r2/G4 - Live status-record aging at combat round end: analytic producer census, then the two-record fight acceptance only on a census candidate

[Review C630 r1](reviews/review-RE-C630-r1.md) · [C630 r1 disposition](reviews/archive/RE-C630/revision-r1-to-r2.json) · [C630 r1 final plan](reviews/archive/RE-C630/task-plan-r1.md) · [C630 r1 reports](reviews/archive/RE-C630/iteration-reports-before-revision.md) · [Review C629](reviews/review-RE-C629.md) · [Effect rows](replay/effect_rows.py) · [Combat sim](replay/combat_sim.py) · [Magic entries](replay/magic_entries.py) · [Combat sim tests](tests/test_combat_sim.py)

**Predecessor revision executed two starts (2858-2859,
both partial; cycle baseline 2857, review baseline now
2859, starts preserved).** The generic
`resolve_entry_cast` sweep with nominal inputs appended
0 status records (a scanner property, not a census -
2858 states the limit). Deterministic `simulate_battle`
sampling shows only 0x10-bearing survivors (flags
0x450) and ZERO 0x20 records: three entries x two seeds
in 2858, eight entries x two seeds in total in 2859
(gods_ice_blood, dark_boiling_blood, elem_brick_wall,
gods_deadlght, gods_tucha_moshki, lght_blindess,
gods_svarog_help, gods_pop_wind), while 98
duration-bearing specials exist across admitted entries
(predicate: base_duration or k_duration set, over all
specials - not first-ported, arm- or flag-filtered).
Rival (b) - producers accumulate only non-qualifying
records - is supported by that sample with the census
incomplete; (a) is unobserved; (c) is moot without a
0x20. No port change, no acceptance test. The r1 review
therefore revises the approach in-cycle instead of
closing on an unproven boundary: the code shows exactly
one append arm in the hero_spell consumer can mint a
0x20 record (the BUFF append, record flags =
first-ported-special flags | 0x400; the DMG ids 0/1
appends are the constants 0x50/0x41 and their entries
refuse `missing-factor-pct` under the consumer's fixed
inputs anyway), so the census is decidable analytically
over all admitted entries in one offline start. The
trigger_11 pedestrian edge stays PARKED per C628; the
capacity branch stays PARKED per C627; the level-4
worn-effect divergence stays the C619/C623 boundary.
G2, G3 and G4 remain PARTIAL.

## Outcome

Same outcome as r1, method revised. In the
`simulate_battle` combat consumer, a fight driven by
real in-fight cast appends (the admitted `hero_spell`
route through `resolve_entry_cast`: main+side effect
rows appended to the target actor's record list) carries
two timed records on one actor to a round-end
whole-list tick at which the older record expires and
is removed while a 0x20-bearing newer record repacks in
that same tick (the documented native walk, including
any 0x20 re-apply to the previous record after a 0x10
removal and the shifted record then processed fully),
with the fight's resulting record list equal to the
hand-computed whole-list walk over the same appended
records; or the completed analytic census shows no
admitted entry can carry a qualifying pair to an expiry
tick through this route (arm/flags, affordability, or
fight outcome ending the fight first), the boundary is
named with entry, arm, stage and reason, and this cycle
closes PARTIAL at the r2 review. The tick model is
already native-derived and pinned
(`tick_timed_durations` for FUN_1405719c, pinned at
model level in 2765 and pre-registered in 2855), and
whole-list ticking at round end is already the
`combat_sim` wiring with single-producer records pinned
by the `gods_ice_blood` / `dark_boiling_blood`
hero-spell tests - so this cycle adds no model claim,
only the two-record fight-level witness. Direct seeding
of a records list is not consumer acceptance. A pair
with no 0x20-bearing record in the removing tick does
not meet the outcome (the C629 mixed walk is the
target); it is recorded as the boundary. No
retreat-search reruns, no formula fits, no widened
gates, no invented spell entries, no pool inflation to
manufacture a fight length the consumer's pinned
parameters do not reach. N=2 is shortened from the
workflow default min(6, 10-2)=6 for the concrete
remaining shape: one analytic census start, plus one
acceptance start only if the census finds a candidate;
the second start is surrendered on a census-proven
boundary (early review), not spent inventing a
candidate.

- **Analytic producer census first (offline, one
  start, 2860).** Over ALL admitted entries
  (`load_magic_entries`), classify through the exact
  `step_attack` hero_spell inputs (spell_args intel 11,
  skill17 1, school_skill 1, target_energy 50,
  amount_draw 0; no factor/resist/draw/clock/side-row
  inputs; default hero_pools (50, 38), EP persistent,
  AP recomputed per turn): the resolver's first ported
  special and its arm in `resolve_cast`; the record
  flags that arm appends through the hero_spell route
  (BUFF/clock-gated append: special flags | 0x400;
  DMG ids 0/1: the 0x50/0x41 constants; other arms:
  none); flags & 0x10 / flags & 0x20; packed duration
  from base/k through the resolver's time path
  (nonzero only when flags & 0x38 and the packed total
  > 0); EP/AP cost per cast and affordable cast count;
  the older record's expiry round (first cast round +
  packed duration - 1, ticks at elapsed 1 per round
  while the fight is undecided at round end) against
  the fight's reachable undecided rounds under the
  pinned parameters. Positive control pinned before
  trusting any zero: gods_ice_blood classified flags
  0x450, five affordable casts, final field3
  0x300..0x700 (test_combat_sim). Refusals under these
  inputs (`missing-factor-pct`, `missing-resist-inputs`,
  targeting, unaffordable, no-cost-fields) are recorded
  per entry as the consumer-input boundary they are.
  Pre-register the rivals before classifying: (a) a
  qualifying entry exists - a 0x20-bearing record is
  appended, at least two casts land before the older
  expiry, and the fight reaches that tick undecided;
  (b) no admitted entry appends a qualifying record
  through this route; (c) qualifying records exist but
  every fight ends before the expiry tick. Record per
  entry: first ported special, arm, record flags,
  packed duration, affordable casts, expiry round vs
  fight-end round.
- **Consumer acceptance (2861, only on a census
  candidate).** Drive the qualifying entry/fight through
  `simulate_battle` itself (fixed seed; batch consumer,
  so no window sizes) and assert at the expiry-tick
  stage - observable by running the same fight truncated
  at `max_rounds` = tick-1 and at the tick, since the
  consumer returns final records - that the older record
  is present before the tick, removed at that round-end
  tick, and a 0x20-bearing newer record repacked in the
  same tick, with the post-tick record list equal to the
  hand-computed whole-list walk over the appended
  records (including any 0x20 re-apply and the shifted
  record's full processing). Hand computation is the
  basis; a direct `tick_timed_durations` call over the
  appended records is the cross-check, not the
  acceptance.
- **Defect fix only on shown divergence.** If the fight
  result diverges from the hand walk over the same
  appended records, fix that implicated site (round-end
  tick wiring in `combat_sim`, or the append join in
  `magic_entries`), pinned by a failing-then-passing
  `test_combat_sim` test. No other site changes; no gate
  widening, no constant fits. If the consumer already
  matches the walk, no product change lands and the
  acceptance is the pin.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. This cycle is offline PORT_ONLY (no
   game session planned or allowed by this plan); if a
   native discriminant later becomes necessary, it needs
   a separately reviewed plan revision under standing
   authorization derived afresh from AGENTS.md and the
   live STATE mode - the zero counts here are this
   plan's scope, not a project limit.
2. Analytic census over all admitted entries (2860);
   acceptance fight only on a census candidate (2861);
   conditional defect fix in the same outcome when a
   divergence shows. If the census proves no candidate,
   do not spend 2861 inventing one - early review on
   the boundary.
3. Early review on acceptance or boundary; in any case
   after the second start above 2859 (2861). At that
   review this cycle closes honestly. Unused starts
   surrendered.

## Verification and limits

`python tests/test_combat_sim.py` (the hero-spell /
round-end tick consumer surface) and
`python tests/test_effect_rows.py` (the model walk
cross-check), plus `python tools/validate_evidence.py`
and workflow status for the census evidence.

All comparisons are deterministic offline PORT_ONLY
sharing the ported native-derived tick model; no native
draw, turn or frame is claimed, and no window sizes
apply to this batch consumer. Limits carried from
C604-C629 stand: the port's combat round-end convention
is elapsed 1 per round for the whole-list tick, one
admitted save fixture underlies the spell-entry data,
and product-level clock-gated rows stay a named limit
unless a castable entry in this route produces one
(model-pinned in 2766) - not creep for this cycle. If a
qualifying pair can enter only by direct model seeding
that bypasses every cast producer, that is the boundary
to name, not a fixture to quietly substitute for
consumer acceptance. G4 remains PARTIAL after this
cycle in every outcome (connected progression and
ending stay open, and the C607 Training-consumer stage
stays unobservable per C629); G2 remains PARTIAL with
the trigger_11 edge parked; G3 remains PARTIAL with the
capacity branch parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and
children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2857** (RE-C629 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review
baseline **2859** (factual STATE high-water covered by
the C630 r1 review; starts 2858-2859 preserved). N =
**2**, shortened from the workflow default 6 for the
concrete shape above (one census start plus one
conditional acceptance start). First possible start
**2860**; review due when the second start above 2859
is consumed (2861) or earlier on acceptance/boundary.

## Close rule

At the r2 review this cycle closes honestly: COMPLETED
only if older-expires-while-a-0x20-bearing-newer-repacks
is observed at a round-end tick in the fight consumer
(truncation stages tick-1/tick) with post-tick records
equal to the hand-computed walk (product change only if
a shown divergence required it). PARTIAL if the
completed census shows no qualifying producer for this
route (named entry/arm/flag/duration boundary), if
qualifying records cannot reach an expiry tick before
the fight outcome ends it (named stage and reason), or
if the only route to a pair is direct seeding bypassing
every cast producer. No retreat-search reruns, no
native session, no formula fits, no pool inflation.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
