<!-- re-plan {"cycle_id":"RE-C630","revision":1,"status":"active","type":"product integration: live status-record aging at combat round end (two timed records carried on one actor in a simulate_battle fight through real hero_spell cast appends; the older expires at a round-end whole-list tick while the newer repacks under the documented native walk; producer enumeration first, no direct seeding as acceptance)","global_milestone":"G4","baseline_iteration":2857,"review_baseline":2857,"N":4,"latest_review":"reviews/review-RE-C629.md","cycle_hard_max":10,"next_iteration":2858,"review_by_iteration":2862,"review_by_exclusive":true,"review_due_after_iteration":2861,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C630 r1/G4 - Live status-record aging at combat round end: two timed records on one actor through real cast appends

[Review C629](reviews/review-RE-C629.md) · [C629 closure](reviews/archive/RE-C629/closure.json) · [C629 r1 final plan](reviews/archive/RE-C629/task-plan-r1.md) · [C629 r1 reports](reviews/archive/RE-C629/iteration-reports.md) · [Effect rows](replay/effect_rows.py) · [Combat sim](replay/combat_sim.py) · [Magic entries](replay/magic_entries.py) · [Combat sim tests](tests/test_combat_sim.py)

**Predecessor closed honestly on a different consumer.** RE-C629
closed PARTIAL at three starts (2855 completed, 2856-2857
partial; the remaining three interval starts and the rest of
the ceiling — seven starts — surrendered): the two-record
tick walk is pinned at MODEL level (2855: mixed-walk hand
computation including the 0x10-removal re-applying 0x20 to the
previous record; pre-registered pair newer [0x13,16,0x20,210 s]
/ older [0x14,5,0x10,60 s], at elapsed 60 older removed and
newer repacked to 90 s / 7681) but not at product level, and
the Training snapshot DOES carry the cast effect records
(2856), so the older record can enter via the product snapshot
lifecycle. The decisive boundary is the tick stage itself:
the Training/demo-cast consumer ticks each record INDIVIDUALLY
(2857: `skirmish_ui._tick_demo_effects` passes
`tick_timed_durations([record], elapsed)` with the record's
own round delta), so the cross-record dance is structurally
unobservable there. Per the r1 close rule that consumer
closes PARTIAL with the boundary named (stage = demo-cast
tick, reason = per-record ticking by stated convention); no
port change landed and no defect is claimed on that path —
the per-record design may be the intended demo semantics.
The whole-list tick exists only at the combat round end
(`combat_sim` `records[name] = tick_timed_durations(records[name], 1)`),
and that producer was not attempted in C629. The trigger_11
pedestrian edge stays PARKED per C628 (exit-select remains
the verified route; reopening only on a bound actor-position
reader proven for another consumer). The capacity branch
stays PARKED per C627. The level-4 worn-effect divergence
stays the C619/C623 boundary. G2, G3 and G4 remain PARTIAL.

## Outcome

In the `simulate_battle` combat consumer, a fight driven by
real in-fight cast appends (the admitted `hero_spell` route
through `resolve_entry_cast`: main+side effect rows appended
to the target actor's record list) carries two timed records
on one actor to a round-end whole-list tick at which the
older record expires and is removed while the newer record
repacks in that same tick (the documented native walk,
including any 0x20 re-apply to the previous record after a
0x10 removal and the shifted record then processed fully),
with the fight's resulting record list equal to the
hand-computed whole-list walk over the same appended records;
or the producer enumeration shows no admitted spell/fight
can carry a qualifying pair to an expiry tick (flags,
durations, affordability, or fight outcome ending the fight
first), the boundary is named with producer, stage and
reason, and this cycle closes PARTIAL. The tick model is
already native-derived and pinned (`tick_timed_durations`
for FUN_1405719c, pinned at model level in 2765 and
pre-registered in 2855), and whole-list ticking at round end
is already the `combat_sim` wiring with single-producer
records pinned by the `gods_ice_blood` / `dark_boiling_blood`
hero-spell tests — so this cycle adds no model claim, only
the two-record fight-level witness. Direct seeding of a
records list is not consumer acceptance (it re-pins the
model walk). No retreat-search reruns, no formula fits, no
widened gates, no new spell entries invented. Review on
acceptance or boundary; in any case after the fourth start
(2861). Unused starts surrendered. N=4 is shortened from the
workflow default 6 for the concrete risk 2857 named: the
producer is unproven until enumerated (which entries append
timed 0x10/0x20 records, whether repeated casts accumulate a
qualifying pair on the target, and whether a fight lasts to
an expiry tick at elapsed 1 per round before its outcome
ends it).

- **Producer enumeration first (offline, at most two
  starts).** Enumerate the admitted cast producers:
  `load_magic_entries` entries through `resolve_entry_cast`
  (main+side row appends via `status_append` in
  `magic_entries`/`effect_rows`), the appended records'
  field2 flag bits (0x10 low-halfword / 0x20 high-or-low
  timed branches) and packed durations (base/k duration
  through the resolver's time path), accumulation on the
  target across repeated casts (`status_append` appends
  until capacity), and the fight constraints in
  `simulate_battle` (hero EP/AP affordability per round,
  `tick_poison` interaction at round end, actor death /
  outcome ending the fight before the expiry tick). Reference
  points already pinned: `gods_ice_blood` accumulates five
  0x10-bearing records (flags 0x450) on Ilon and the fight
  ends in defeat at round 6 before any expiry
  (`tests/test_combat_sim.py`); `dark_boiling_blood` casts
  rounds 1-3. Pre-register the rivals before the acceptance
  drive: (a) a qualifying entry/fight exists — two timed
  records on one actor reach an expiry tick; (b) producers
  accumulate only non-qualifying records (no 0x20 pair, or
  no second timed record); (c) qualifying records exist but
  the fight outcome ends before the expiry tick. Record per
  entry: appends per cast, flags, packed duration, affordable
  cast count, expiry round vs fight-end round.
- **Consumer acceptance (deterministic fight).** Drive the
  qualifying entry/fight through `simulate_battle` itself
  (fixed seed; batch consumer, so no window sizes apply) and
  assert at the expiry-tick stage — observable by running
  the same fight truncated at `max_rounds` = tick-1 and at
  the tick, since the consumer returns final records — that
  the older record is present before the tick, removed at
  that round-end tick, and the newer record repacked in the
  same tick, with the post-tick record list equal to the
  hand-computed whole-list walk over the appended records
  (including any 0x20 re-apply and the shifted record's full
  processing). Hand computation is the basis; a direct
  `tick_timed_durations` call over the appended records is
  the cross-check, not the acceptance.
- **Defect fix only on shown divergence.** If the fight
  result diverges from the hand walk over the same appended
  records, fix that implicated site (round-end tick wiring
  in `combat_sim`, or the append join in `magic_entries`),
  pinned by a failing-then-passing `test_combat_sim` test.
  No other site changes; no gate widening, no constant fits.
  If the consumer already matches the walk, no product
  change lands and the acceptance is the pin.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. This cycle is offline PORT_ONLY (no game session
   planned or allowed by this plan); if a native discriminant
   later becomes necessary, it needs a separately reviewed
   plan revision under standing authorization derived afresh
   from AGENTS.md and the live STATE mode — the zero counts
   here are this plan's scope, not a project limit.
2. Producer enumeration and rival pre-registration (at most
   two starts); fight acceptance via truncation stages;
   conditional defect fix in the same outcome when a
   divergence shows.
3. Early review on acceptance or boundary. A producer that
   cannot carry a qualifying pair to an expiry tick is a
   boundary outcome, not a reason to seed records directly,
   invent spell entries, or extend fights artificially.

## Verification and limits

`python tests/test_combat_sim.py` (the hero-spell / round-end
tick consumer surface) and `python tests/test_effect_rows.py`
(the model walk cross-check), plus
`python tools/validate_evidence.py` and workflow status if
evidence is written.

All comparisons are deterministic offline PORT_ONLY sharing
the ported native-derived tick model; no native draw, turn
or frame is claimed, and no window sizes apply to this batch
consumer. Limits carried from C604-C629 stand: the port's
combat round-end convention is elapsed 1 per round for the
whole-list tick, one admitted save fixture underlies the
spell-entry data, and product-level clock-gated rows stay a
named limit unless a castable entry in this route produces
one (model-pinned in 2766) — not creep for this cycle. If a
qualifying pair can enter only by direct model seeding that
bypasses every cast producer, that is the boundary to name,
not a fixture to quietly substitute for consumer acceptance.
G4 remains PARTIAL after this cycle in every outcome
(connected progression and ending stay open, and the C607
Training-consumer stage stays unobservable per C629); G2
remains PARTIAL with the trigger_11 edge parked; G3 remains
PARTIAL with the capacity branch parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits. Protect
unrelated changes.

## Accounting

Cycle baseline **2857** (RE-C629 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review baseline
**2857** (factual STATE high-water covered by the C629 r1
review). N = **4**, shortened from the workflow default 6
for the concrete unproven-producer risk named above. First
possible start **2858**; review due when the fourth start
above 2857 is consumed (2861) or earlier on
acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if
older-expires-while-newer-repacks is observed at a round-end
tick in the fight consumer (truncation stages tick-1/tick)
with post-tick records equal to the hand-computed walk
(product change only if a shown divergence required it).
PARTIAL if enumeration shows no qualifying producer (named
entry/flag/duration boundary), if qualifying records cannot
reach an expiry tick before the fight outcome ends it
(named stage and reason), or if the only route to a pair is
direct seeding bypassing every cast producer. No
retreat-search reruns, no native session, no formula fits.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
