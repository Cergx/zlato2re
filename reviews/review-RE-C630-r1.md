# Review RE-C630 r1 - two starts executed (2858-2859); fight sampling found only 0x450 survivors and no 0x20 record in eight entries, but the producer census is incomplete and the generic sweep appended nothing, so the boundary is not yet proven - revise_approach to RE-C630 r2 in-cycle (2 of 10 cycle starts consumed, starts preserved)

**Verdict: ACCEPT 2858-2859 as executed and recorded within
their stated scopes; the r1 outcome is NOT met (no
qualifying pair was built and no acceptance test exists),
and RE-C630 does not close. Decide revise_approach:
RE-C630 stays open as r2 with N=2 (shortened from the
workflow default min(6, 10-2)=6 for the now-named concrete
risk: the remaining work is one analytic census plus, only
if it finds a candidate, one acceptance drive), review
baseline 2859 (the factual STATE high-water), cycle
baseline 2857 preserved, starts 2858-2859 preserved
verbatim, no reporter and no cycle close. Early review
on acceptance (2861) or on a census-proven boundary
(after 2860); unused starts surrendered. G4 stays
PARTIAL in every outcome. No user action required.**

## What is actually achieved (r1 interval, two starts)

- Iteration 2858 (partial): producer enumeration by two
  routes (`evidence/rl5-c630-producer-enumeration-20261221.json`).
  The generic `resolve_entry_cast` sweep over all admitted
  entries with nominal inputs appended 0 status records -
  the record's own limit, correctly stated: that sweep is
  not a producer census. Deterministic `simulate_battle`
  runs for gods_ice_blood, dark_boiling_blood and
  elem_brick_wall (seeds 1-2) show only 0x10-bearing
  survivors (flags 0x450); no 0x20 record on any actor.
  The gods_ice_blood rows reproduce the pinned test
  values (test_combat_sim: five 0x450 rows, field3
  0x300..0x700), so the fight path exercised is the known
  one. Rival (b) supported in that sample; (a)/(c)
  unobserved; why the 0x450 records never expired is
  unrecorded there.
- Iteration 2859 (partial): the sample extended
  (`evidence/rl5-c630-producer-sample-extended-20261221.json`):
  98 specials carry a duration (predicate: base_duration
  or k_duration set, counted over all specials of all
  admitted entries - not first-ported, not arm- or
  flag-filtered), but five more entries x two seeds
  (gods_deadlght, gods_tucha_moshki, lght_blindess,
  gods_svarog_help, gods_pop_wind) also produce ZERO
  0x20 records in `simulate_battle` - eight entries x two
  seeds in total, only 0x450 survivors. Rival (b) stays
  supported by sample with the census incomplete; rival
  (a) unobserved; rival (c) moot without a 0x20. No port
  change, no acceptance test.

## Independent check performed

Workflow status (RE-C630 r1, review pending on the
2858-2859 boundary, counted starts 2858-2859), REPORTS
2858-2859, the r1 plan, both evidence records, STATE
through Iteration 2859, and static reads of the exact
consumer and append paths: `replay/combat_sim.py`
(`step_attack` hero_spell branch and the round-end tick
in `simulate_battle`), `replay/magic_entries.py`
(`resolve_entry_cast`: first ported special, factor/
resist refusals, effect_row+side_row append join),
`replay/magic_cost.py` (`resolve_cast` arms and
`_append_row`), `replay/effect_rows.py`
(`status_append`, `dmg_record_appends`,
`tick_timed_durations`), and the pinned hero-spell tests
in `tests/test_combat_sim.py`. No tests, game or builds
run by the reviewer.

Static findings that shape r2:

- **Only one append arm in this consumer can mint a
  0x20 record, and it is enumerable without fights.**
  In `step_attack`, `resolve_entry_cast` is called with
  the fixed `spell_args` (intel 11, skill17 1,
  school_skill 1, target_energy 50, amount_draw 0) and
  no factor/resist/draw inputs, no clock_phase and no
  side_row_key. Under those inputs: the IDSPEC_BUFF arm
  appends `(idspec, amount, special.flags | 0x400,
  packed_time)` - a 0x20 record exists iff the entry's
  first ported special carries flags & 0x20 (packed_time
  nonzero iff flags & 0x38 and the packed total > 0);
  the DMG ids 0/1 appends are the constants 0x50/0x41
  (never 0x20) and their entries refuse earlier with
  `missing-factor-pct` in this consumer anyway; the
  TRANSFER/HEALTH_CURRENT/ENERGY_CURRENT/DMG-passthrough/
  DISPELL/MAP_WALKER/SUMMON arms append no effect_row.
  So the census question "does any admitted entry append
  a 0x20-bearing record through the hero_spell route?"
  is decidable entry-by-entry from entry data through
  these arms - 2859 counted the 98 duration-bearing
  specials but did not apply the first-ported/arm/flag
  predicate, and fight sampling eight entries cannot
  prove the negative for the rest.
- **The zero from the generic sweep is a scanner
  property, not a census.** With nominal inputs the
  resolver's append arms did not fire at all (2858 states
  this). A boundary close on "no qualifying producer"
  would overclaim: the proven statement today is only
  "eight sampled entries x two seeds produced no 0x20
  record", with the gods_ice_blood positive control
  pinning the fight path.
- **Expiry is also unbuilt in the sample, for a named
  arithmetic reason the census must compute per
  candidate.** gods_ice_blood's pinned final field3
  values 0x300..0x700 are the packed low durations after
  the round-end decrements (base duration 8 per 2859's
  census line, special flags 0x50); the fight ends in
  defeat at round 6, before the oldest record's tick-8
  expiry. The round-end tick runs only while the fight
  is undecided at round end, at elapsed 1 per round.
  A candidate therefore needs: flags & 0x20 on the record
  that repacks, at least two affordable casts on the
  target before the older record's expiry tick, packed
  duration reaching expiry no later than the fight's
  last undecided round - all computable from entry data
  and the pinned fight parameters before any acceptance
  drive, and each failing leg is a named rival ((b) no
  qualifying producer, (c) outcome before the tick),
  not a reason to seed records or inflate pools.

## Cycle disposition

RE-C630 does not close at this review. The r1 plan
revision and the pre-revision reports (2858-2859) are
archived verbatim under `reviews/archive/RE-C630/` before
any live-file edit, with a revision record declaring
`cycle_closed:false`; REPORTS is not reset - only its
header metadata advances to revision 2 (review baseline
2859, N=2), preserving every start and report. Default
applies this with `revise`, never `activate`; no reporter
runs for a superseded revision.

## Next coherent outcome (RE-C630 r2/G4, N=2, baseline 2857 preserved, review baseline 2859)

Complete the producer census analytically in one start;
drive the acceptance fight only if the census finds a
candidate. Early review on acceptance or on the
census-proven boundary; at the r2 review RE-C630 closes
honestly in every outcome.

1. **Analytic producer census (first start, 2860).**
   Over ALL admitted entries (`load_magic_entries`),
   classify through the exact `step_attack` inputs: the
   resolver's first ported special, its arm, the record
   flags that arm would append (`flags | 0x400` for the
   BUFF/clock-gated append; the 0x50 constants for DMG
   ids 0/1; none for the other arms), flags & 0x10 /
   flags & 0x20, packed duration from base/k through the
   resolver's time path, EP/AP cost per cast under
   spell_args (intel 11, skill17 1, school_skill 1;
   pools hero_pools default (50, 38), EP persistent, AP
   recomputed per turn), affordable cast count, and the
   older record's expiry round (cast round + packed
   duration - 1) against the fight's reachable undecided
   rounds. Positive control pinned: gods_ice_blood
   classified flags 0x450, five affordable casts, final
   field3 0x300..0x700. Refusals under these inputs
   (`missing-factor-pct`, `missing-resist-inputs`,
   targeting, affordability) are recorded per entry as
   the consumer-input boundary they are - not as global
   producer absence. Pre-registered rivals as in r1:
   (a) a qualifying entry exists; (b) no admitted entry
   appends a qualifying record through this route;
   (c) qualifying records exist but no fight reaches
   their expiry tick undecided.
2. **Consumer acceptance (second start, 2861, only if
   the census finds a candidate).** Drive the qualifying
   entry through `simulate_battle` itself (fixed seed;
   batch consumer, no window sizes) and assert at the
   expiry-tick stage - observable by truncating at
   max_rounds = tick-1 and at the tick - that the older
   record is present before, removed at that round-end
   tick, and a 0x20-bearing newer record repacks in the
   same tick, with the post-tick list equal to the
   hand-computed whole-list walk over the appended
   records (including any 0x20 re-apply after a 0x10
   removal and the shifted record's full processing).
   A pair with no 0x20-bearing record in the removing
   tick does not meet the outcome (that is the C629
   mixed walk this cycle exists to witness at product
   level) - it is recorded as the boundary it is.
   Hand computation is the basis; a direct
   `tick_timed_durations` call is the cross-check only.
3. **Defect fix only on shown divergence.** If the
   fight result diverges from the hand walk over the
   same appended records, fix the implicated site
   (round-end tick wiring in `combat_sim`, or the append
   join in `magic_entries`), pinned by a failing-then-
   passing `test_combat_sim` test. No other site
   changes, no gate widening, no constant fits. If the
   consumer already matches, no product change lands
   and the acceptance is the pin.

If no candidate exists, 2861 is not spent inventing one:
request early review on the boundary with the census
table (entry/arm/flags/duration/host leg named per
entry), and the cycle closes PARTIAL at that review.

## Close rule

COMPLETED only if older-expires-while-a-0x20-bearing-
newer-repacks is observed at a round-end tick in the
fight consumer (truncation stages tick-1/tick) with
post-tick records equal to the hand-computed walk
(product change only if a shown divergence required
it). PARTIAL if the completed census shows no
qualifying producer for this route, if qualifying
records cannot reach an expiry tick before the fight
outcome ends it, or if the only route to a pair is
direct seeding bypassing every cast producer. No
retreat-search reruns, no native session, no formula
fits, no pool inflation to manufacture a fight length
the consumer's pinned parameters do not reach.

## Verification and limits

`python tests/test_combat_sim.py` and
`python tests/test_effect_rows.py` at acceptance;
`python tools/validate_evidence.py` and workflow status
for the census evidence. All comparisons are
deterministic offline PORT_ONLY sharing the ported
native-derived tick model; no native draw, turn or
frame is claimed, and no window sizes apply to this
batch consumer. Limits carried from C604-C629 stand
(elapsed 1 per round convention, one admitted save
fixture under the spell-entry data, clock-gated rows
model-pinned only). Runtime scope derives afresh from
AGENTS.md and the live STATE mode at `begin`; this plan
is offline PORT_ONLY (zero game sessions planned or
allowed by this plan - its scope, not a project limit).
G4 remains PARTIAL after this cycle in every outcome;
G2 (trigger_11 PARKED) and G3 (capacity branch PARKED)
unchanged; C8/RL_24/P55/Diary and the retaliation route
stay parked.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
