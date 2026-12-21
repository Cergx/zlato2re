<!-- re-plan {"cycle_id":"RE-C629","revision":1,"status":"active","type":"product integration: live status-record aging at product level (older record removed while newer repacks in the Training consumer; older via the product Training snapshot lifecycle, newer via a real cast append; combined total equal to the direct one-call aggregation at every asserted stage)","global_milestone":"G4","baseline_iteration":2854,"review_baseline":2854,"N":6,"latest_review":"reviews/review-RE-C628.md","cycle_hard_max":10,"next_iteration":2855,"review_by_iteration":2861,"review_by_exclusive":true,"review_due_after_iteration":2860,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C629 r1/G4 - Live status-record aging at product level: older record removed while the newer repacks in the Training consumer

[Review C628](reviews/review-RE-C628.md) · [C628 closure](reviews/archive/RE-C628/closure.json) · [C628 r1 final plan](reviews/archive/RE-C628/task-plan-r1.md) · [C628 r1 reports](reviews/archive/RE-C628/iteration-reports.md) · [C607 history tail](docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md) · [Effect rows](replay/effect_rows.py) · [Effect rows tests](tests/test_effect_rows.py) · [Skirmish viewer path tests](tests/test_skirmish_viewer_path.py)

**Predecessor closed honestly on a different gap.** RE-C628
closed PARTIAL at three starts (2852 completed, 2853-2854
partial; the remaining three interval starts and the rest of
the ceiling — seven starts — surrendered): offline, an
independent script reproduces the retained trigger_11
geometry exactly (2652 reachable positions from the fresh
entrance (3354,643), none inside the mask frame or its
480 px neighbourhood, nearest (2670,1195) at 3145 px,
0 footprint-passing active points) with three rivals
pre-registered before any load (2852). The single native
session verified the fresh-start route end to end but was a
delivery failure for the west-drive read: no actor-position
reader exists, so no rival was discriminated and no
activation was attempted (2853). The plan's one allowed retry
was spent on a recorded method failure — differential
sampling bound a small counter (offset 32, 6/0), not a map
position (2854). Per the r1 close rule the pedestrian edge is
PARKED: exit-select remains the verified port route, no
active-anchor connection, no radius expansion, no third
native session. It reopens only on a bound actor-position
reader proven for another consumer. The capacity branch
stays PARKED per C627 (records zero across 618 sheet-open
samples while the sheet showed 44.0; no port-available input
in any examined route; no third successor absent genuinely
new positive evidence). The level-4 worn-effect divergence
stays the C619/C623 boundary. G2 and G3 remain PARTIAL.

## Outcome

At product level in the RL_5 Training consumer, two live
status records of distinct provenance ages coexist through
product paths — the older carried in by the Training snapshot
lifecycle (captured and restored across Training off/on) and
the newer appended by a real in-session cast — and a round
tick removes the older record at its expiry in the same tick
stage where the newer record repacks (high-to-low packed
duration), with the consumer's combined worn+status total
equal to the direct one-call `combined_totals` /
`effect_totals` aggregation over the same rows at every
asserted stage (cast append, busy stage, post-tick stage),
at both window sizes; or that tick stage is structurally
unobservable in the consumer (or a second record cannot be
carried through the product snapshot path), the boundary is
named with its stage and reason, and this cycle closes
PARTIAL. This is the tail C607 named unobserved in 2771
("the older record's removal while the newer repacks - the
hero cannot survive the extra round at LIFE 15 and both
executed retreats were already distance-maximizing") and
the G4 ledger still lists as remaining. The tick model is
already native-derived and pinned (`tick_timed_durations`
for FUN_1405719c, including the corrected 0x20 re-apply
after a 0x10 removal, pinned at model level in 2765;
single-record consumer repack and removal observed in
2762-2768; save-clock threading for gated rows in 2766), so
this cycle adds no native session and no new model claim —
only the product-level two-record tick. No retreat-search
reruns (C607 exhausted 149 + 816 attempts; they do not renew
this tail), no formula fits, no widened gates. Review on
acceptance or boundary; in any case after the sixth start
(2860). Unused starts surrendered.

- **Reconcile coverage first (offline, no load; at most one
  start).** Map what C604-C607 already pin at model level
  (`tests/test_effect_rows.py`, including the hand-computed
  mixed-walk index dance) and at consumer level (2762-2771
  stages in `tests/test_skirmish_viewer_path.py`) against the
  named tail, then pre-register the record pair before
  writing the consumer test: durations, flags and packed
  fields for both records, their provenance rounds, the
  hand-computed expected record list and combined totals per
  tick following the documented native walk (including the
  0x20 branch re-applying to the previous record after a
  0x10 removal and the shifted record then being processed
  fully), and the exact observable stage at which
  removal-plus-repack is asserted. Do not re-pin model-only
  cases already pinned; if reconciliation shows the tail is
  already product-pinned, say so with the pin and close on
  that evidence at early review instead of manufacturing
  starts.
- **Consumer acceptance (hidden Tk, both sizes).** The older
  record enters through the product Training snapshot
  lifecycle (the seeding path 2765 named for a second live
  record: a record captured in a Training snapshot and
  restored by Training on, with its provenance round), and
  the newer through a real in-session cast append (the
  admitted cast route of C603/C607, e.g. elem_brick_wall's
  five-dword status record). Drive round ticks through the
  consumer (End turn / stepped NPC response) and assert at
  each stage: the live record list with packed fields; the
  older record removed at its expiry tick while the newer
  repacks in that same tick; consumer combined total ==
  direct `combined_totals` over the real worn rows and the
  same records with the save clock; busy refusals inert
  through the tick (no extra debit, roll or duplicate
  presentation). The asserted stage must not depend on the
  hero surviving an extra NPC response — use the stepped /
  busy stages C607 already proved observable, or record the
  stage as unobservable and take the boundary branch.
- **Lifecycle pins.** Training off/on preserves the surviving
  record exactly (identity, provenance round, packed
  duration) through snapshot capture/restore; a save load,
  discard or snapshot-less Training end clears both records,
  as pinned for one record in C603/C604. If the consumer
  already matches the model everywhere, no product change
  lands and the acceptance is the pin.
- **Defect fix only on shown divergence.** If the consumer
  diverges from the direct model call — the tick index dance
  in `replay/effect_rows.tick_timed_durations` or the
  cast/tick wiring that feeds it — fix that implicated site,
  pinned by a failing-then-passing consumer test at both
  sizes. No other site changes; no gate widening, no
  constant fits.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. This cycle is offline PORT_ONLY (no game session
   planned or allowed by this plan); if a native discriminant
   later becomes necessary, it needs a separately reviewed
   plan revision under standing authorization derived afresh
   from AGENTS.md and the live STATE mode — the zero counts
   here are this plan's scope, not a project limit.
2. Coverage reconciliation and pre-registration; consumer
   acceptance at both sizes; lifecycle pins; conditional
   defect fix in the same outcome when a divergence shows.
3. Early review on acceptance or boundary. A structurally
   unobservable tick stage is a boundary outcome, not a
   reason for retreat searches or a native session.

## Verification and limits

`python tests/test_effect_rows.py`,
`python tests/test_skirmish_viewer_path.py` (the joined cast /
tick consumer stages), plus `python tools/validate_evidence.py`
and workflow status if evidence is written. A gated-Tk skip
is not coverage.

All comparisons are deterministic hidden-Tk PORT_ONLY sharing
the ported native-derived tick model; no native draw, turn or
frame is claimed. Limits carried from C604-C607 stand: one
admitted save fixture, the port's one minute per round, and
clock-gated rows pinned at model level in 2766 (product-level
gated rows enter scope only if a castable entry in this route
produces one — otherwise they stay a named limit, not creep).
If the older record can enter only by direct model seeding
that bypasses every product path, that is the boundary to
name, not a fixture to quietly substitute for consumer
acceptance. G4 remains PARTIAL after this cycle in every
outcome (connected progression and ending stay open); G2
remains PARTIAL with the trigger_11 edge parked; G3 remains
PARTIAL with the capacity branch parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits. Protect
unrelated changes.

## Accounting

Cycle baseline **2854** (RE-C628 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review baseline
**2854** (factual STATE high-water covered by the C628 r1
review). N = **6**, the workflow default min(6, 10 minus all
cycle starts). First possible start **2855**; review due
when the sixth start above 2854 is consumed (2860) or
earlier on acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if
older-removal-while-newer-repacks is observed in the product
consumer at both sizes with combined==direct at every
asserted stage and the lifecycle pins green (product change
only if a shown divergence required it). PARTIAL if the
removal/repack tick stage is structurally unobservable in
the consumer, if a second live record cannot be carried
through the product snapshot path, or if reconciliation
shows a different named boundary than the ledger tail. No
retreat-search reruns, no native session, no formula fits.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
