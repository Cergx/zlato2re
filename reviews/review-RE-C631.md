# Review RE-C631 r1 - the combat consumer's round-end whole-list tick witnesses the reachable branch: 12 admitted fights remove a timed record at a round-end tick, and dark_imbecility's round-4 expiry is pinned at named truncation stages against the hand walk - close RE-C631 COMPLETED (3 of 10 cycle starts used, 7 surrendered), park the tick tail, and select RE-C632/G4 on product-level clock-gated rows

**Verdict: ACCEPT 2861-2863 as executed and recorded within
their stated scopes. Decide close_completed: RE-C631 closes
COMPLETED at revision 1 (3 unique starts: 2861 partial,
2862-2863 completed; no failed, interrupted or unfinished
starts; the rest of the ceiling - seven starts - is
surrendered with the cycle, not transferred). The plan's own
close rule fires verbatim: "COMPLETED only if
older-expires-with-shifted-record-fully-processed is observed
at a round-end tick in the fight consumer (truncation stages
tick-1/tick) with post-tick records equal to the hand-
computed walk (product change only if a shown divergence
required it)". 2862 witnessed the removal+shift stage in
real fights through a passive observer (12 admitted entries,
seeds 1-2; dark_imbecility seed 1 hand-checkable), and 2863
landed the named-stage product assertion
(`test_infight_expiry_removal_stage`: `max_rounds` 3 returns
both records, `max_rounds` 4 returns the post-tick list, hand
walk the basis, model only a cross-check). No divergence from
the hand walk was shown at any stage, so no port change
landed and none is implicated - the conditional defect-fix
branch did not fire, and the acceptance test is the pin. G4
stays PARTIAL. No user action required.**

This is the end-of-budget review the r1 plan pre-registers
("in any case after the third start above 2860 (2863)"),
taken after all three budgeted starts because the acceptance
is established at named stages and the remaining legs are
parked boundaries, not planned work that could change the
verdict.

## What is actually achieved (2861-2863)

- Iteration 2861 (partial, offline): an in-fight observer on
  `tick_timed_durations` proves the combat consumer forms
  the whole-list tick in the gods_ice_blood fight (5 calls,
  elapsed 1 per round, every record decremented) - the
  structural observability the per-record demo path could
  not give (C629). No record expired before the round-6
  defeat, so the removal+shift stage stayed open; the final
  list only looks unchanged because casts append higher
  records while older ones tick down. No port change.
  `evidence/rl5-c631-whole-list-tick-observed-20261221.json`.
- Iteration 2862 (completed, offline): the same passive
  observer over ALL admitted entries at seeds 1-2 finds 12
  `hero_spell` fights that remove a timed record at a
  round-end whole-list tick. dark_imbecility (seed 1, 7
  rounds, victory) is hand-checkable: [(73,5,0x450,1 s),
  (73,5,0x450,2 s)] at elapsed 1 -> [(73,5,0x450,1 s)] -
  index 0 expires and is removed, the shifted record is
  processed fully to 1 s, matching the model's pinned
  wrapped-path case. The gods_ice_blood non-removal is
  explained by its 3 s records and the round-6 end. No port
  change. `evidence/rl5-c631-infight-expiry-removal-20261221.json`.
- Iteration 2863 (completed, offline): named-stage product
  assertion landed in `tests/test_combat_sim.py`::
  `test_infight_expiry_removal_stage` isolates the
  dark_imbecility round-4 end tick by `max_rounds`
  truncation (round 3: [(73,5,0x450,256,-1),
  (73,5,0x450,512,-1)]; round 4: [(73,5,0x450,256,-1)]) and
  asserts the hand walk (index 0 expires+removed, shifted
  record processed fully to 1 s on the wrapped path),
  cross-checked through `tick_timed_durations` over the
  same list. Test OK (0.027 s). No port change.

## Independent check performed

Workflow status (RE-C631 r1, review pending at the N=3
budget with three starts 2861-2863 accounted, no reporting
pending), REPORTS 2861-2863, the r1 plan, STATE through
Iteration 2863, GLOBAL_PLAN, USER_ACTIONS and both evidence
records; `python tools/re_workflow.py status` run by the
reviewer. Statically re-read the decisive paths:
`effect_rows.tick_timed_durations` (the 0x10 branch
decrements/repacks or removes; removal at index 0 resumes
at the shifted record on the wrapped path; the shifted
record is then processed fully), and
`tests/test_combat_sim.py::test_infight_expiry_removal_stage`
(lines 395-414: real `simulate_battle` fights truncated at
`max_rounds` 3/4, exact before/after record lists asserted,
hand walk stated in the comment and cross-checked through
the model over the same list - the model is not the
acceptance basis). One framing correction to the plan's
sequencing, not to any executed claim: the plan cast 2861
as the analytic expiry-reachability census; the executed
route reached reachability by observation instead (2861
whole-list structure on the pinned control, 2862 sweep over
all admitted entries at seeds 1-2), and the named-stage
assertion landed in the conditional third start rather than
being surrendered unused. The acceptance the close rule
names - truncation stages tick-1/tick in the fight consumer
equal to the hand-computed walk - is met either way, and no
start was spent manufacturing a candidate the census would
have excluded (no direct seeding, no pool inflation, no
parameter changes). No tests, game or builds run by the
reviewer; the parent runs checks after the owners finish.

## Corrections and fragmentation assessment

- No executed claim is corrected. 2862 supersedes 2861's
  open stage ("no expiry witnessed yet") with witnessed
  removals, and explains the pinned control's non-removal
  (3 s records, round-6 end) instead of leaving it as an
  unexplained negative.
- Fragmentation: C629 (Training per-record boundary), C630
  (0x20 producer census, partial), C631 (reachable-branch
  witness, completed) moved stage by stage to a witnessed
  product-level stage; that chain now stops. The tick tail
  parks after this cycle in every remaining branch: the
  0x20 re-apply branch stays model-pinned and product-
  parked per C630 (reopening only on a genuinely new
  producer with a real consumer - NPC casts do not exist
  in the fight consumer and `effect_battery` has no
  product caller), and the Training-consumer cross-record
  stage stays unobservable per C629. No further tick-tail
  successor is prescribed; the successor takes the next
  named G4 leg (product-level clock-gated rows), a
  different flag dimension of the same row model, not a
  rename of this acceptance.

## What is NOT established (labels)

- Product level (witnessed, this cycle): the combat
  consumer's round-end whole-list tick removes an expired
  0x10 record and processes the shifted record fully in
  the same tick, pinned at named truncation stages in
  `test_infight_expiry_removal_stage` (dark_imbecility
  seed 1, rounds 3->4), with 12 admitted fights showing
  removals through the passive observer. Per-cast
  provenance of the appended records was not individually
  computed, and the other 11 removing entries are
  observer-witnessed only, not named-stage pinned - those
  legs do not block the verdict (one qualifying instance
  at named stages was the acceptance), but they are not
  claimed beyond the sweep.
- Model level (native-derived, pinned in 2765/2855,
  unchanged): the full two-record walk including the 0x20
  re-apply after a 0x10 removal.
- Parked / unobserved: the 0x20 re-apply branch at product
  level (C630 boundary); the Training-consumer cross-record
  stage (C629 boundary); product-level clock-gated rows.
- PORT_ONLY: every comparison is offline PORT_ONLY over the
  ported native-derived tick model; no native draw, turn
  or frame is claimed.

## Boundary and reopening condition

No new boundary is created by this close: the acceptance is
met. The carried boundaries stand: the 0x20 re-apply branch
reopens at product level only if a genuinely new producer
with a real consumer appears (e.g. a wired weapon-effect
battery whose rows carry 0x20, bound to native evidence) -
not by direct seeding, pool inflation or parameter changes.
The trigger_11 pedestrian edge stays PARKED per C628; the
capacity branch stays PARKED per C627; the level-4
worn-effect divergence stays the C619/C623 boundary.

## Successor RE-C632/G4 (baseline/review baseline 2863, N=3)

Product-level clock-gated rows: whether any producer with a
real consumer appends a clock-gated effect/status row
(flags gate bits 0x02 day-only requiring phase 1.0, 0x04
night-only requiring phase 0.0, 0x08 hour window carried in
the packed field3 - the `FUN_1400dec0` row gate, model-pinned
in 2766 and `test_clock_gated_status_rows`), and whether such
a row, carried into a consumer that forwards the save clock
(`saved_effect_clock` phase/hour/minute into `effect_totals`/
`combined_totals` in the saved view and the Training demo-cast
path), is counted inside its window and zeroed outside it
exactly per the hand-computed gate, boundaries included; or
the completed census shows no producer with a real consumer
appends a gated row (named producer/flag boundary), and this
cycle closes PARTIAL with clock-gated rows parked at product
level. N=3 is shortened from the workflow default 6 for the
concrete bounded shape: one producer census start, one
acceptance start only on a census candidate, one conditional
defect-fix/confirmation start; unused starts are surrendered
on early review. Direct seeding of a gated row is not
consumer acceptance; no invented spell/item entries, no
formula fits, no widened gates.

1. **Producer census first (offline, one start, 2864).**
   Over the producer sets that feed real consumers today:
   (a) all admitted `hero_spell` cast appends
   (`load_magic_entries` through `resolve_entry_cast`/
   `status_append` with the exact `step_attack` inputs -
   BUFF append flags = special flags | 0x400, DMG constants
   0x50/0x41), recording per entry whether any appended
   row's flags carry 0x02/0x04/0x08 and, for hour-window
   rows, the packed start/end encoding; (b) worn/backpack
   effect rows in the admitted saves feeding `hero_card`
   (the input_play stance "worn-only rows are not
   clock-gated" was verified on one fixture - re-verify
   over the admitted save set); (c) the Training demo-cast
   snapshot records (same cast producers via
   `demo_cast_effects`). Positive control pinned before
   trusting a zero: the model pin
   (`test_clock_gated_status_rows`: day row counted only at
   phase 1.0, night row only at 0.0, window row counted
   10:00-12:00 with the pinned boundary minutes, ungated
   row identical under every clock) reproduced, plus the
   ungated 0x450 cast rows as the known-negative control.
   Also bind the consumer leg: which consumers forward
   `saved_effect_clock` (saved view worn totals, Training
   `active_totals`/`combined_totals`) and which never do
   (the loaded sheet passes empty status records by the
   native fresh-load rule) - a gated row reaching only a
   clock-less consumer is a named boundary, not acceptance.
   Pre-register the rivals before classifying: (a) a
   qualifying produced gated row reaches a clock-forwarding
   consumer; (b) no producer with a real consumer appends a
   gated row; (c) gated rows are produced but no consumer
   carrying them forwards the clock. `effect_battery`
   (no product caller) is out of census scope and stays
   parked unless a candidate elsewhere forces it.
2. **Consumer acceptance (2865, only on a census
   candidate).** Drive the qualifying produced row through
   its real consumer (saved-view/Training totals with the
   save clock set inside and outside the window, and at
   the window boundary minutes for an hour-window row) and
   assert the totals equal the hand-computed gate per
   producer row (counted inside, zero contribution
   outside), with an ungated produced row as the
   every-clock control. Hand computation is the basis; the
   direct `effect_totals` call over the same rows is the
   cross-check, not the acceptance.
3. **Defect fix only on shown divergence (2866,
   conditional).** If a consumer's totals diverge from the
   hand gate over the same produced rows, fix that
   implicated site (clock forwarding in `input_play`/
   `skirmish_ui`, or the row-gate join), pinned by a
   failing-then-passing test at the consumer surface. No
   other site changes; no gate widening, no constant fits.
   If the consumer already matches the gate, no product
   change lands, the acceptance is the pin, and 2866 is
   surrendered unused via early review.

If the census proves no candidate, the remaining starts are
not spent inventing one: request early review on the boundary
with the census table (producer/flag/window leg named per
set), and RE-C632 closes PARTIAL with clock-gated rows parked
at product level.

## Close rule

COMPLETED only if a produced clock-gated row is observed
counted-inside/zeroed-outside its window in a real consumer
at named clock stages (inside, outside, and boundary minutes
for an hour window) with totals equal to the hand-computed
gate (product change only if a shown divergence required it).
PARTIAL if the completed census shows no producer with a real
consumer appends a clock-gated row, if gated rows are reached
only by a consumer that does not forward the clock, or if the
only route to a gated witness is direct seeding bypassing
every producer. No retreat-search reruns beyond the census,
no native session planned in this plan, no formula fits, no
invented entries.

## Verification and limits

`python tests/test_effect_rows.py` (the model gate pin),
`python tests/test_hero_card.py` (the sheet/saved consumer),
`python tests/test_combat_sim.py` (the cast-append consumer
surface) and `python tools/validate_evidence.py` plus
workflow status for the census evidence. All comparisons are
deterministic offline PORT_ONLY sharing the ported
native-derived gate model; no native draw, turn or frame is
claimed, and no window sizes apply unless the acceptance
consumer is a Tk surface, in which case both established
sizes apply to that surface only. Limits carried stand: the
loaded sheet's status records are empty by the native
fresh-load rule (2860s hero_card stance), one admitted save
fixture underlies parts of the worn-row data, and the 0x20
branch stays parked per C630. G4 remains PARTIAL after this
cycle in every outcome (connected progression and ending stay
open); G2 remains PARTIAL with the trigger_11 edge parked;
G3 remains PARTIAL with the capacity branch parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked.
Withdraw root and children before updates. No authoritative
or legacy writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.

## RESULTS_RU content for the reporter (RE-C631)

"RE-C631, старты 2861–2863, закрыт успешно (COMPLETED).
Цель: в настоящем бое порта показать, как запись эффекта
истекает в конце хода, а следующая запись при этом
обрабатывается в том же ходу. Итог: наблюдатель в бою
показал, что боевой обработчик конца хода действительно
обрабатывает весь список записей; затем по всем допущенным
заклинаниям нашлось 12 боёв с таким истечением, а один бой
закреплён отдельным тестом на двух соседних стадиях —
там старшая запись истекает и снимается, а младшая сразу
обрабатывается дальше, ровно по ручному расчёту. Порт не
менялся: расхождений не оказалось, тест и есть закрепление.
Главная оговорка: происхождение каждой записи по отдельности
не раскладывалось, а остальные 11 боёв подтверждены только
наблюдателем, без отдельного теста на стадиях. Новых игровых
возможностей не добавлено. Преемник RE-C632/G4 проверит
записи эффектов, зависящие от игрового времени суток и часа.
Подробности: reviews/review-RE-C631.md."
