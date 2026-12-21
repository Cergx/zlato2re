<!-- re-plan {"cycle_id":"RE-C633","revision":1,"status":"active","type":"product integration: the full .itm template flag census and its consumer join (whether any header 15/17 accessory template row carries a clock-gate bit 0x02/0x04/0x08 in FUN_1400dec0 - 0x02 day-only phase 1.0, 0x04 night-only phase 0.0, 0x08 hour window in packed field3 - in a position that reaches a consumer, classified against the observed subtype encoding flags&63; census plus consumer-join classification first, counted-inside/zeroed-outside at named clock stages only on a qualifying candidate, no direct seeding as acceptance)","global_milestone":"G4","baseline_iteration":2866,"review_baseline":2866,"N":3,"latest_review":"reviews/review-RE-C632.md","cycle_hard_max":10,"next_iteration":2867,"review_by_iteration":2870,"review_by_exclusive":true,"review_due_after_iteration":2869,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C633 r1/G4 - The full .itm template flag census and its consumer join: every header 15/17 template row classified by subtype and gate bits, then counted-inside/zeroed-outside only on a qualifying candidate

[Review C632](reviews/review-RE-C632.md) · [C632 closure](reviews/archive/RE-C632/closure.json) · [C632 r1 final plan](reviews/archive/RE-C632/task-plan-r1.md) · [C632 reports](reviews/archive/RE-C632/iteration-reports.md) · [Review C631](reviews/review-RE-C631.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Item stats tests](tests/test_item_stats.py)

**Predecessor RE-C632 closed PARTIAL at three starts
(2864-2866, all partial; cycle baseline 2863, seven
ceiling starts surrendered).** The magic-side clock-gate
census is complete at zero: no admitted special carries
0x02/0x04/0x08, so no `hero_spell` cast appends a
clock-gated status row through the BUFF arm (flags |
0x400). The save carries worn modifier rows only as
(effect, amount) pairs, so worn gate bits are not
save-visible, and Training demo-cast records trace to the
same zero cast producers; product-level clock-gated rows
park on the plan's boundary branch, the model gate still
pinned by `test_clock_gated_status_rows`. No port change
landed and none is implicated. The one lead left open,
explicitly unexcluded: the port models accessory template
flags from the .itm tail (`_accessory_template_mods`,
2866) - uncensused. The C632 review additionally verified
the consumer join: `hero_card._template_rows` strips
flags (returns (effect, amount) pairs, subtype-1 filter
from the native bracelet_swap/subtype239 observations)
and worn sums in `effect_totals` are ungated; only status
records pass `_row_gate` with the forwarded clock. The
0x20 re-apply branch stays model-pinned and PARKED at
product level per C630; the Training cross-record stage
stays unobservable per C629; the tick tail stays parked
after C631. The trigger_11 pedestrian edge stays PARKED
per C628; the capacity branch stays PARKED per C627; the
level-4 worn-effect divergence stays the C619/C623
boundary. G2, G3 and G4 remain PARTIAL.

## Outcome

Every header 15/17 accessory template row in items.pak,
read through the `load_item_stats` pipeline per uid, is
classified by effect, amount, flags, subtype
(flags & 63) and gate bits (flags & 0x0E, with the packed
window fields for any 0x08 row), with the known-row
controls pinned before trusting the table (236.itm
(24,40,65,0)/(27,3,65,0) - subtype 1, no gate bits; ring
233 flags 129 - subtype 1; bracelet 76 flags 68 -
subtype 4 with bit pattern 0x04, native-observed unapplied
in bracelet_swap). The consumer join is bound in the same
census: the only modeled consumer of `template_mods` is
`hero_card._template_rows` (flag-stripping, subtype-1
filter), feeding ungated worn sums; status records are
the only clock-gated consumer arithmetic. Then either a
qualifying candidate - a produced template row that both
applies on the native sheet reading (subtype position
cleared by the census classification) and carries a gate
bit in a position the subtype encoding does not already
claim - is driven through its real consumer counted
inside its window and zeroed outside it at named clock
stages (inside, outside, and the window boundary minutes
for an hour-window row) with totals equal to the
hand-computed gate; or the classification closes the lead
on a named boundary and this cycle closes PARTIAL with
clock-gated worn rows parked. Note the arithmetic the
census must respect: gate bits 0x02/0x04/0x08 all lie
inside flags&63, so a subtype-1 row (flags&63 == 1, the
only rows the native sheet applies per bracelet_swap/
subtype239) cannot carry any gate bit at all; a row with
flags&63 in {2,4,8...} carries the bit pattern but its
native reading is "not applied", and whether such a row
could instead be a clock-gated row that applies only in
its window is exactly the rival the classification must
state, not assume. Direct seeding of a gated row is not
consumer acceptance. No formula fits, no widened gates,
no invented templates. N=3 is shortened from the workflow
default 6 for the concrete bounded shape: one census
start, one classification/consumer-join start (acceptance
only on a qualifying candidate), one conditional
defect-fix start; unused starts are surrendered on early
review.

- **Template census first (offline, one start, 2867).**
  Enumerate every uid present as `items\data\*.itm` in
  items.pak; run `load_item_stats` per uid (record load
  failures/shapes where `template_mods` is `None` -
  non-15/17 headers and rejected tail shapes are named
  census limits, counted, not silently skipped). For
  every template row record (uid, header, effect, amount,
  flags, subtype = flags&63, gate bits = flags&0x0E) and,
  for any row with 0x08, the packed start/end-hour
  encoding. Positive controls pinned before trusting any
  zero: the known rows above reproduced exactly, and the
  model pin reproduced (`test_clock_gated_status_rows`:
  day row counted only at phase 1.0, night row only at
  0.0, window row counted 10:00-12:00 with pinned boundary
  minutes, ungated row identical under every clock).
  Consumer leg bound in the same start: every modeled
  consumer of `template_mods` (today only
  `hero_card._template_rows` via `effect_totals`/
  `effective_stats`), whether any path forwards template
  flags into `_row_gate`/`modifier_value`, and which
  consumers forward `saved_effect_clock` (saved-view worn
  totals, Training `active_totals`/`combined_totals`)
  versus never (loaded sheet's empty status records).
  Pre-register the rivals before classifying: (a) a
  qualifying gate-bearing applied template row reaches a
  clock-forwarding consumer; (b) gate-bit patterns occur
  only in subtype positions (flags&63 a power of two
  > 1) and never on an applied row - the subtype reading
  stands, template flags are not clock gates at product
  level (named boundary, including any 76-like row);
  (c) zero gate bits (flags&0x0E == 0) across all template
  rows - the 2866 lead closes negative. Do not census
  `effect_battery` (no product caller) or non-accessory
  templates (no modeled flag channel) as producer sets;
  they stay parked.
- **Classification and consumer acceptance (2868, only on
  a qualifying candidate).** Classify each gate-bit row
  against rivals (a)-(c) using the census table and the
  native-observed subtype evidence already in the port
  (bracelet_swap, subtype239). Only if a row qualifies
  under (a): drive the produced row through its real
  consumer with the save clock set inside and outside its
  window (and at the boundary minutes for an hour-window
  row: window start inclusive, end-minute edge per the
  model pin) and assert the totals equal the hand-computed
  gate per produced row (full amount inside, zero
  contribution outside), with an ungated produced row as
  the every-clock control. Hand computation is the basis;
  a direct `effect_totals` call over the same produced
  rows is the cross-check, not the acceptance. No window
  sizes apply unless the acceptance consumer is a Tk
  surface, in which case both established sizes apply to
  that surface only. If classification lands on (b) or
  (c), 2868 records the classification and the named
  boundary - no acceptance is manufactured.
- **Defect fix only on shown divergence (2869,
  conditional).** If a qualifying candidate's consumer
  totals diverge from the hand gate over the same produced
  rows (e.g. the flag-stripping join in
  `hero_card._template_rows` drops a proven gate bit), fix
  that implicated site only (the template-row join in
  `hero_card`, or clock forwarding in
  `input_play`/`skirmish_ui`), pinned by a
  failing-then-passing consumer test. This requires the
  candidate's gate reading to be established by the census
  classification first; a subtype-position bit alone does
  not justify widening the applied set. No other site
  changes; no gate widening, no constant fits. If the
  consumer already matches the gate, no product change
  lands, the acceptance is the pin, and 2869 is surrendered
  unused via early review.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. This cycle is offline PORT_ONLY (no
   game session planned or allowed by this plan); if the
   subtype-vs-gate reading of a specific candidate row
   can only be discriminated natively (a worn accessory
   sheet read at named day/night clock stages), record
   that row and the discriminant and finish on the
   classification boundary - the native measurement needs
   a separately reviewed plan revision under standing
   authorization derived afresh from AGENTS.md and the
   live STATE mode. The zero counts here are this plan's
   scope, not a project limit.
2. Template census plus consumer-join bind (2867);
   classification and acceptance drive only on a
   qualifying candidate (2868); conditional defect fix in
   the same outcome when a divergence shows (2869). If
   the census proves no candidate, do not spend the
   remaining starts inventing one - early review on the
   boundary.
3. Early review on acceptance or boundary; in any case
   after the third start above 2866 (2869). At that review
   this cycle closes honestly. Unused starts surrendered.

## Verification and limits

`python tests/test_item_stats.py` (template_mods rows and
the known-row controls), `python tests/test_effect_rows.py`
(the model gate pin), `python tests/test_hero_card.py`
(the template join and worn totals), plus
`python tools/validate_evidence.py` and workflow status
for the census evidence.

All comparisons are deterministic offline PORT_ONLY
sharing the ported native-derived gate model; no native
draw, turn or frame is claimed. Limits carried stand:
`template_mods` is populated only for headers 15/17 in
the exact tail shape (rejected shapes counted as a named
limit); non-accessory templates have no modeled flag
channel; the loaded sheet's status records are empty by
the native fresh-load rule (a named limit, not a gated-row
consumer); the 0x20 branch stays parked per C630, and the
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

Cycle baseline **2866** (RE-C632 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review
baseline **2866** (factual STATE high-water covered by
the C632 r1 review). N = **3**, shortened from the
workflow default 6 for the concrete shape above (one
census start, one classification/acceptance start, one
conditional defect-fix start). First possible start
**2867**; review due when the third start above 2866 is
consumed (2869) or earlier on acceptance/boundary.

## Close rule

At the r1 review this cycle closes honestly: COMPLETED
only if a produced clock-gated template row is observed
counted-inside/zeroed-outside its window in a real consumer
at named clock stages (inside, outside, and boundary minutes
for an hour window) with totals equal to the hand-computed
gate (product change only if a shown divergence required it).
PARTIAL if the census/classification shows no qualifying
producer -> consumer pair (gate-bit patterns only in
subtype positions, or zero gate bits across all template
rows), if the only route to a gated witness is direct
seeding bypassing every producer, or if a candidate row's
subtype-vs-gate reading can only be discriminated by a
native stage this plan does not include (named row and
discriminant recorded). No retreat-search reruns beyond
the census criteria, no native session planned in this
plan, no formula fits, no invented templates, no gate
widening.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
