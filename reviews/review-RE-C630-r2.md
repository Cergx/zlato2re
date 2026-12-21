# Review RE-C630 r2 - the analytic census over all admitted entries proves rival (b) for the hero_spell producer set: zero BUFF-arm specials carry 0x20 (93 carry 0x10) and only the BUFF arm can mint a 0x20 record, so the 0x10+0x20 acceptance pair cannot be built from admitted producers - close RE-C630 PARTIAL (3 of 10 cycle starts used, 7 surrendered), park the 0x20 re-apply branch at product level, and select RE-C631/G4 to witness the reachable branch instead: a real 0x10 record expiring at a combat round-end whole-list tick with the shifted record processed fully in the same tick

**Verdict: ACCEPT 2858-2860 as executed and recorded within
their stated scopes. Decide close_partial: RE-C630 closes
PARTIAL at revision 2 (3 unique starts: 2858-2859 partial in
r1, 2860 completed in r2; no failed, interrupted or unfinished
starts; the second r2 start and the rest of the ceiling -
seven starts in all - are surrendered with the cycle, not
transferred). The r2 plan's own close rule fires verbatim:
"PARTIAL if the completed census shows no qualifying
producer for this route (named entry/arm/flag/duration
boundary)". 2860 censused ALL admitted entries through the
exact hero_spell inputs: BUFF-arm specials carrying the
0x20 flag = 0, carrying 0x10 = 93, and only the BUFF append
arm can mint a 0x20 record (record flags = first-ported-
special flags | 0x400; the DMG ids 0/1 appends are the
constants 0x50/0x41). No admitted entry can therefore append
a 0x20 record through this consumer, the fight samples agree
(eight entries x two seeds, only 0x450 survivors), and rival
(b) - producers accumulate only non-qualifying records - is
proven for the admitted producer set, not merely sampled.
No port change landed and none is implicated: the tick
model is already native-derived and pinned, and the
round-end whole-list tick wiring is the existing combat_sim
path. Spending the surrendered second start inventing a
candidate (pool inflation, direct seeding, parameter
changes) was considered and rejected - each is named in the
plan as not acceptance. G4 stays PARTIAL. No user action
required.**

This is the early review the r2 plan pre-registers ("early
review on acceptance or on a census-proven boundary; second
start surrendered if no candidate"), taken after one r2
start because the census result is decisive and no planned
work remains that could change the verdict.

## What is actually achieved (2858-2860, across both revisions)

- Iteration 2858 (partial, r1): the generic
  `resolve_entry_cast` sweep with nominal inputs appended 0
  status records (a scanner property, correctly stated as
  not a census); deterministic `simulate_battle` for
  gods_ice_blood, dark_boiling_blood, elem_brick_wall
  (two seeds each) showed only 0x10-bearing survivors
  (flags 0x450), zero 0x20 records.
- Iteration 2859 (partial, r1): five more entries x two
  seeds (gods_deadlght, gods_tucha_moshki, lght_blindess,
  gods_svarog_help, gods_pop_wind) also produced zero 0x20
  records - eight entries x two seeds in total - while 98
  duration-bearing specials exist across admitted entries
  (predicate over all specials, not first-ported/arm/flag
  filtered). Rival (b) supported by sample, census
  incomplete; no port change, no acceptance test.
- Iteration 2860 (completed, r2): the analytic census over
  ALL admitted entries (`evidence/rl5-c630-buff-census-zero-0x20-20261221.json`):
  BUFF-arm specials with flag 0x20 = 0, with flag 0x10 = 93.
  Since the BUFF arm's record flags are the special's flags
  OR 0x400, and that arm is the only one that can mint a
  0x20 record in this consumer, no admitted entry can append
  a 0x20 record: the 0x10+0x20 pair the r1/r2 outcome
  required cannot be built from admitted producers. The 93
  0x10 rows are the positive control that the arm is
  populated and the zero is specific to 0x20; the fight
  samples independently agree. No port change, no acceptance
  test.

## Independent check performed

Workflow status (RE-C630 r2, review pending early on the
census-proven boundary after one start, counted starts
2858-2860), REPORTS 2858-2860, the r2 plan, the r1 review
and revision disposition, STATE through Iteration 2860,
GLOBAL_PLAN, USER_ACTIONS and the census evidence record;
`python tools/re_workflow.py status` run by the reviewer.
Statically re-read the decisive paths: `magic_cost.py`
(`_append_row`: BUFF/resolver append is
`(idspec, amount, flags | 0x400, packed_time)` with packed
time only when flags & 0x38; ids with an f980 case do not
append through this arm), `effect_rows.py`
(`tick_timed_durations`: the 0x10 branch decrements/repacks
or removes; after a 0x10 removal the 0x20 branch re-applies
to the previous record and the shifted record is then
processed fully; removal at index 0 resumes at the shifted
record), and `combat_sim.py` (`step_attack` hero_spell
branch is the only spell-cast append in the fight consumer;
the NPC side never casts - it arms/shoots). One correction
to the assignment's framing: the 0x450 non-expiry in the
sampled fights is not wholly unexplained - the r1 review's
static arithmetic explains the pinned control
(gods_ice_blood: packed minutes decrement 0x100 per round,
fight ends in defeat at round 6, before the oldest record's
tick-8 expiry). What remains unrecorded is expiry arithmetic
per sampled entry, which the successor's first start
computes entry by entry. No tests, game or builds run by
the reviewer.

## Corrections and fragmentation assessment

- No executed claim is corrected. 2860 supersedes the r1
  sampling posture ("supported by sample, census
  incomplete") with a proven negative over the full admitted
  set, through the arm restriction the r1 review bound
  statically. The r1 review's expiry arithmetic for the
  pinned control is carried as the explanation for that
  fight; the other sampled entries' non-expiry was never
  individually computed and is not claimed either way.
- Fragmentation: C629 (Training consumer per-record tick),
  C630 r1 (fight sampling), C630 r2 (analytic census) moved
  stage by stage to a proven boundary; that chain now stops.
  The 0x20 re-apply branch of the native walk stays
  model-pinned but product-unwitnessed, and it is PARKED at
  product level: reopening requires a producer outside the
  admitted hero_spell set with a real product consumer.
  The two outside-set routes named in 2860's limits do not
  currently qualify: NPC casts do not exist in the fight
  consumer (the NPC side arms and shoots only), and the
  item/weapon effect battery (`effect_rows.effect_battery`,
  whose appends could in principle carry row-flag 0x20) has
  no product caller - wiring it would invent consumer
  semantics without a bound producer, so it is not chased.
  The successor instead takes the one walk branch admitted
  producers can reach - 0x10 expiry removal with the shifted
  record processed fully - which is a different acceptance,
  not a rename: C630's outcome required a 0x20-bearing
  newer record repacking, and a 0x10+0x10 expiry does not
  meet it. After RE-C631 the tick tail parks in every
  outcome.

## What is NOT established (labels)

- Proven for the admitted hero_spell producer set ( analytic
  census, 2860, with fight-sample agreement): no entry
  appends a 0x20 record through this consumer; the
  0x10+0x20 acceptance pair cannot be built from admitted
  producers. Scope is exactly that producer set - NPC-cast
  or item-effect producers outside it are not excluded as
  native possibilities, only as port consumers (neither
  exists in the port today).
- Model level (native-derived, pinned in 2765/2855): the
  full two-record walk including the 0x20 re-apply after a
  0x10 removal. Unchanged by this cycle.
- Product level: whole-list ticking at combat round end
  exists (`combat_sim` records[name] tick) and single-producer
  0x450 records are pinned by the hero-spell tests, but no
  product test witnesses a record expiring at a round-end
  tick with a second live record shifted and processed in
  the same tick. That is the successor's outcome.
- PORT_ONLY: every comparison is offline PORT_ONLY over the
  ported native-derived tick model; no native draw, turn or
  frame is claimed.

## Boundary and reopening condition

The C630 boundary is named per the r2 close rule: entry
set = all admitted entries (`load_magic_entries`), arm =
IDSPEC_BUFF append (the only arm that can mint 0x20),
reason = zero BUFF-arm specials carry flag 0x20 (93 carry
0x10), so no 0x20 record and no qualifying pair can form
through the hero_spell consumer. The 0x20 re-apply branch
reopens at product level only if a genuinely new producer
with a real consumer appears (e.g. a wired weapon-effect
battery whose rows carry 0x20, bound to native evidence) -
not by direct seeding, pool inflation or parameter changes.
The trigger_11 pedestrian edge stays PARKED per C628; the
capacity branch stays PARKED per C627; the level-4
worn-effect divergence stays the C619/C623 boundary;
product-level clock-gated rows stay model-only (2766).

## Successor RE-C631/G4 (baseline/review baseline 2860, N=3)

Live whole-list tick witness on the reachable branch:
whether a real `simulate_battle` fight (hero cast appends
via the admitted `hero_spell` route) can carry two timed
0x10 records on one actor to a round-end whole-list tick at
which the older record expires and is removed while the
shifted record is then processed fully in that same tick
(the documented native walk for the removal+shift branch),
with the fight's resulting record list equal to the
hand-computed whole-list walk over the appended records.
N=3 is shortened from the workflow default 6 for the
concrete bounded shape: one analytic expiry-reachability
census, one acceptance drive, one conditional
defect-fix/confirmation start. Producers for this branch
are proven to exist (93 BUFF-arm specials carry 0x10; the
pinned gods_ice_blood fight shows five live 0x450 records
accumulating on the target) - the open leg is only whether
a fight under the pinned parameters reaches an expiry tick
undecided with at least two records live. The 0x20
re-apply branch is explicitly out of scope (parked above);
a pair with no expiry tick does not meet the outcome.
Direct seeding is not consumer acceptance; no pool
inflation, no parameter changes, no invented spell entries.

1. **Expiry-reachability census first (offline, one
   start, 2861).** Over ALL admitted entries, through the
   exact `step_attack` hero_spell inputs (spell_args intel
   11, skill17 1, school_skill 1, target_energy 50,
   amount_draw 0; default hero_pools (50, 38)): first ported
   special and arm, appended record flags (BUFF append:
   special flags | 0x400), packed duration (minutes via the
   resolver time path; nonzero only when flags & 0x38 and
   the packed total > 0), EP/AP cost and affordable casts
   before the older record's expiry round (first cast round
   + packed duration - 1, ticks at elapsed 1 per round while
   the fight is undecided at round end), and the fight's
   reachable undecided rounds under the pinned parameters
   (deterministic `simulate_battle` seed sweep is the
   reachability probe: a qualifying instance is pre-registered
   by criteria - entry, seed, at least two live records on
   the target at tick-1, expiry tick reached undecided -
   before any acceptance assertion). Positive control
   pinned before trusting any reachability claim:
   gods_ice_blood classified flags 0x450, five affordable
   casts, final field3 0x300..0x700, defeat at round 6
   before the tick-8 expiry (the known negative instance).
   Pre-register the rivals before classifying: (a) a
   qualifying entry/seed exists - two timed 0x10 records are
   live at tick-1 and the fight reaches the expiry tick
   undecided; (b) no admitted entry's records expire before
   the fight outcome ends every reachable fight (named
   entry/duration/fight-length boundary); (c) records expire
   only singly (fewer than two live at the tick). Record per
   entry: arm, record flags, packed duration, affordable
   casts, expiry round vs fight-end round.
2. **Consumer acceptance (2862, only on a census
   candidate).** Drive the qualifying entry/seed through
   `simulate_battle` itself (batch consumer, no window
   sizes) and assert at the expiry-tick stage - observable
   by running the same fight truncated at `max_rounds` =
   tick-1 and at the tick, since the consumer returns final
   records - that the older record is present before the
   tick, removed at that round-end tick, the shifted record
   is processed fully in the same tick (its field3 decremented
   by that tick, not deferred), and the post-tick record
   list equals the hand-computed whole-list walk over the
   appended records. Hand computation is the basis; a direct
   `tick_timed_durations` call over the appended records is
   the cross-check, not the acceptance.
3. **Defect fix only on shown divergence (2863, conditional).**
   If the fight result diverges from the hand walk over the
   same appended records, fix that implicated site (round-end
   tick wiring in `combat_sim`, or the append join in
   `magic_entries`), pinned by a failing-then-passing
   `test_combat_sim` test. No other site changes; no gate
   widening, no constant fits. If the consumer already
   matches the walk, no product change lands and the
   acceptance is the pin; 2863 is then surrendered unused
   via early review.

If the census proves no candidate, the remaining starts are
not spent inventing one: request early review on the
boundary with the census table (entry/arm/flags/duration/
fight-length leg named per entry), and RE-C631 closes
PARTIAL with the whole tick tail parked at product level.

## Close rule

COMPLETED only if older-expires-with-shifted-record-fully-
processed is observed at a round-end tick in the fight
consumer (truncation stages tick-1/tick) with post-tick
records equal to the hand-computed walk (product change
only if a shown divergence required it). PARTIAL if the
completed census shows no admitted entry/seed reaches an
expiry tick undecided with two live records (named
entry/duration/fight-length boundary), or if the only route
to an expiry witness is direct seeding bypassing every cast
producer. No retreat-search reruns beyond the pre-registered
seed sweep criteria, no native session, no formula fits, no
pool inflation, no parameter changes to manufacture a fight
length the consumer's pinned parameters do not reach.

## Verification and limits

`python tests/test_combat_sim.py` (the hero-spell /
round-end tick consumer surface) and
`python tests/test_effect_rows.py` (the model walk
cross-check), plus `python tools/validate_evidence.py`
and workflow status for the census evidence. All
comparisons are deterministic offline PORT_ONLY sharing the
ported native-derived tick model; no native draw, turn or
frame is claimed, and no window sizes apply to this batch
consumer. Limits carried from C604-C630 stand: the port's
combat round-end convention is elapsed 1 per round for the
whole-list tick, one admitted save fixture underlies the
spell-entry data, and product-level clock-gated rows stay a
named limit (model-pinned in 2766) - not creep for this
cycle. G4 remains PARTIAL after this cycle in every outcome
(connected progression and ending stay open, and the C607
Training-consumer stage stays unobservable per C629); G2
remains PARTIAL with the trigger_11 edge parked; G3 remains
PARTIAL with the capacity branch parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
