<!-- re-plan {"cycle_id":"RE-C632","revision":1,"status":"active","type":"product integration: product-level clock-gated rows (whether any producer with a real consumer appends a clock-gated effect/status row - 0x02 day-only phase 1.0, 0x04 night-only phase 0.0, 0x08 hour window in packed field3, FUN_1400dec0 - reaching a consumer that forwards the save clock, counted inside its window and zeroed outside per the hand-computed gate at named clock stages; producer census plus consumer clock-forwarding bind first, no direct seeding as acceptance)","global_milestone":"G4","baseline_iteration":2863,"review_baseline":2863,"N":3,"latest_review":"reviews/review-RE-C631.md","cycle_hard_max":10,"next_iteration":2864,"review_by_iteration":2867,"review_by_exclusive":true,"review_due_after_iteration":2866,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C632 r1/G4 - Product-level clock-gated rows: producer census for gate bits 0x02/0x04/0x08, then counted-inside/zeroed-outside in a clock-forwarding consumer

[Review C631](reviews/review-RE-C631.md) · [C631 closure](reviews/archive/RE-C631/closure.json) · [C631 r1 final plan](reviews/archive/RE-C631/task-plan-r1.md) · [C631 reports](reviews/archive/RE-C631/iteration-reports.md) · [Review C630 r2](reviews/review-RE-C630-r2.md) · [Effect rows](replay/effect_rows.py) · [Hero card](replay/hero_card.py) · [Magic entries](replay/magic_entries.py) · [Effect rows tests](tests/test_effect_rows.py)

**Predecessor RE-C631 closed COMPLETED at three starts
(2861 partial, 2862-2863 completed; cycle baseline 2860,
seven ceiling starts surrendered).** The combat consumer's
round-end whole-list tick witnessed the reachable branch in
real fights: a passive observer over all admitted entries
at seeds 1-2 found 12 `hero_spell` fights removing a timed
record at a round-end tick, and dark_imbecility's round-4
expiry (index 0 expires+removed, the shifted record
processed fully to 1 s on the wrapped path) is pinned at
named `max_rounds` truncation stages against the hand-
computed walk in `test_infight_expiry_removal_stage`. No
port change landed and none is implicated (no divergence
shown). Per-cast provenance was not individually computed
and the other 11 removing entries are observer-witnessed
only. The tick tail parks after C631: the 0x20 re-apply
branch stays model-pinned and PARKED at product level per
C630 (no admitted hero_spell producer can mint a 0x20
record; reopening only on a genuinely new producer with a
real consumer), and the Training-consumer cross-record
stage stays unobservable per C629. The trigger_11
pedestrian edge stays PARKED per C628; the capacity branch
stays PARKED per C627; the level-4 worn-effect divergence
stays the C619/C623 boundary. G2, G3 and G4 remain PARTIAL.

## Outcome

A clock-gated effect/status row appended by a real producer
feeding a real consumer (admitted `hero_spell` cast appends
through `resolve_entry_cast`/`status_append`; worn/backpack
effect rows in the admitted saves feeding `hero_card`;
Training demo-cast snapshot records feeding
`active_totals`/`combined_totals`) is counted inside its
gate window and contributes zero outside it in that consumer
(`effect_totals`/`combined_totals` gate via `_row_gate` for
FUN_1400dec0: 0x02 requires phase 1.0, 0x04 requires phase
0.0, 0x08 is the hour window from the packed field3), at
named clock stages (inside, outside, and the window boundary
minutes for an hour-window row), with the consumer totals
equal to the hand-computed gate per produced row; or the
completed census shows no producer with a real consumer
appends a clock-gated row, or gated rows are reached only by
a consumer that does not forward the clock (named
producer/flag/consumer boundary), and this cycle closes
PARTIAL with clock-gated rows parked at product level. The
gate model is already native-derived and pinned
(`_row_gate`/`effect_totals`, model-pinned in 2766 and
`test_clock_gated_status_rows`: day row counted only at
phase 1.0, night row only at 0.0, window row counted
10:00-12:00 with pinned boundary minutes, ungated row
identical under every clock), and consumers that forward
`saved_effect_clock` (phase/hour/minute) into the totals
already exist (saved-view worn totals and Training
demo-cast totals in `input_play`/`skirmish_ui`) - so this
cycle adds no model claim, only the product-level witness
of whether any admitted producer actually mints a gated row
for those consumers. The loaded hero sheet passes empty
status records by the native fresh-load rule, so it is not
a gated-row consumer. Direct seeding of a gated row is not
consumer acceptance. No formula fits, no widened gates, no
invented spell/item entries. N=3 is shortened from the
workflow default 6 for the concrete bounded shape: one
producer census start, one acceptance start only on a census
candidate, one conditional defect-fix/confirmation start;
unused starts are surrendered on early review.

- **Producer census first (offline, one start, 2864).**
  Over the producer sets feeding real consumers today:
  (a) all admitted `hero_spell` cast appends
  (`load_magic_entries` through `resolve_entry_cast` with
  the exact `step_attack` inputs spell_args intel 11,
  skill17 1, school_skill 1, target_energy 50,
  amount_draw 0; BUFF append flags = special flags |
  0x400, DMG ids 0/1 constants 0x50/0x41, other arms none):
  record per entry whether any appended row carries gate
  bits 0x02/0x04/0x08 (and, for 0x08, the packed
  start/end-hour encoding in field3); (b) worn/backpack
  effect rows over the admitted saves feeding `hero_card`
  (the input_play stance "worn-only rows are not
  clock-gated" was verified on one fixture - re-verify over
  the admitted save set, per save/row); (c) Training
  demo-cast snapshot records (same cast producers via
  `demo_cast_effects`, so a candidate here must trace to a
  cast producer in (a), not to the snapshot alone).
  Positive controls pinned before trusting any zero: the
  model pin reproduced (`test_clock_gated_status_rows`
  day/night/window/boundary/ungated cases) and the ungated
  0x450 cast rows classified ungated under every clock.
  Consumer leg bound in the same start: which consumers
  forward `saved_effect_clock` (saved-view worn totals,
  Training `active_totals`/`combined_totals`) and which
  never do (loaded sheet's empty status records). Do not
  census-treat `effect_battery` (no product caller) as a
  producer set; it stays parked unless a candidate
  elsewhere forces it. Pre-register the rivals before
  classifying: (a) a qualifying produced gated row reaches
  a clock-forwarding consumer; (b) no producer with a real
  consumer appends a gated row; (c) gated rows are produced
  but no consumer carrying them forwards the clock.
- **Consumer acceptance (2865, only on a census
  candidate).** Drive the qualifying produced row through
  its real consumer with the save clock set inside and
  outside its window (and at the boundary minutes for an
  hour-window row: window start inclusive, end-minute edge
  per the model pin) and assert the totals equal the hand-
  computed gate per produced row (full amount inside, zero
  contribution outside), with an ungated produced row as
  the every-clock control. Hand computation is the basis;
  a direct `effect_totals` call over the same produced rows
  is the cross-check, not the acceptance. No window sizes
  apply unless the acceptance consumer is a Tk surface, in
  which case both established sizes apply to that surface
  only.
- **Defect fix only on shown divergence (2866,
  conditional).** If a consumer's totals diverge from the
  hand gate over the same produced rows, fix that implicated
  site (clock forwarding in `input_play`/`skirmish_ui`, or
  the row-gate join in `hero_card`/`effect_rows`), pinned by
  a failing-then-passing consumer test. No other site
  changes; no gate widening, no constant fits. If the
  consumer already matches the gate, no product change
  lands, the acceptance is the pin, and 2866 is surrendered
  unused via early review.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. This cycle is offline PORT_ONLY (no
   game session planned or allowed by this plan); if a
   native discriminant later becomes necessary, it needs a
   separately reviewed plan revision under standing
   authorization derived afresh from AGENTS.md and the
   live STATE mode - the zero counts here are this
   plan's scope, not a project limit.
2. Producer census over the three consumer-feeding sets
   plus the consumer clock-forwarding bind (2864);
   acceptance drive only on a census candidate (2865);
   conditional defect fix in the same outcome when a
   divergence shows (2866). If the census proves no
   candidate, do not spend the remaining starts inventing
   one - early review on the boundary.
3. Early review on acceptance or boundary; in any case
   after the third start above 2863 (2866). At that review
   this cycle closes honestly. Unused starts surrendered.

## Verification and limits

`python tests/test_effect_rows.py` (the model gate pin),
`python tests/test_hero_card.py` (the sheet/saved consumer),
`python tests/test_combat_sim.py` (the cast-append consumer
surface), plus `python tools/validate_evidence.py`
and workflow status for the census evidence.

All comparisons are deterministic offline PORT_ONLY
sharing the ported native-derived gate model; no native
draw, turn or frame is claimed. Limits carried stand:
the loaded sheet's status records are empty by the native
fresh-load rule (a named limit, not a gated-row consumer),
one admitted save fixture underlies parts of the worn-row
data, the 0x20 branch stays parked per C630, and the
Training cross-record tick stage stays unobservable per
C629. If a gated witness can enter only by direct model
seeding that bypasses every producer, that is the boundary
to name, not a fixture to quietly substitute for consumer
acceptance. G4 remains PARTIAL after this cycle in every
outcome (connected progression and ending stay open); G2
remains PARTIAL with the trigger_11 edge parked; G3
remains PARTIAL with the capacity branch parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates. No
authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2863** (RE-C631 closed COMPLETED at three
starts, seven ceiling starts surrendered). Review
baseline **2863** (factual STATE high-water covered by
the C631 r1 review). N = **3**, shortened from the
workflow default 6 for the concrete shape above (one
census start, one conditional acceptance start, one
conditional defect-fix start). First possible start
**2864**; review due when the third start above 2863 is
consumed (2866) or earlier on acceptance/boundary.

## Close rule

At the r1 review this cycle closes honestly: COMPLETED
only if a produced clock-gated row is observed
counted-inside/zeroed-outside its window in a real consumer
at named clock stages (inside, outside, and boundary minutes
for an hour window) with totals equal to the hand-computed
gate (product change only if a shown divergence required it).
PARTIAL if the completed census shows no producer with a real
consumer appends a clock-gated row, if gated rows are reached
only by a consumer that does not forward the clock (named
producer/flag/consumer boundary), or if the only route to a
gated witness is direct seeding bypassing every producer.
No retreat-search reruns beyond the census criteria, no
native session planned in this plan, no formula fits, no
invented entries, no gate widening.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
