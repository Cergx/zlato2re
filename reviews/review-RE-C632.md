# Review RE-C632 r1 - the magic-side gate-bit census is complete at zero and worn flags are not save-visible, while the accessory template flag channel (2866) is discovered but uncensused - close RE-C632 PARTIAL (3 of 10 cycle starts used, 7 surrendered), park product-level clock-gated rows per the plan's boundary branch, and select RE-C633/G4 on the full .itm template flag census plus consumer-join classification

**Verdict: ACCEPT 2864-2866 as executed and recorded within
their stated scopes. Decide close_partial: RE-C632 closes
PARTIAL at revision 1 (3 unique starts, all partial: 2864
magic census, 2865 worn-side save limit, 2866 template
lead; no failed, interrupted or unfinished starts; the
rest of the ceiling - seven starts - is surrendered with
the cycle, not transferred). The plan's own close rule
fires on its PARTIAL branch: no real producer -> consumer
pair with a clock-gated row was produced (the admitted
magic census is complete at zero gate-bearing specials;
worn rows carry no flag words in the save; Training
demo-cast records trace to the same zero cast producers),
gated rows are reached at product level only by direct
model seeding, and the model gate stays pinned by
`test_clock_gated_status_rows`. No port change landed and
none is implicated - no consumer divergence from the hand
gate was shown over any produced row, because no produced
gated row exists in the examined sets. One scope limit is
carried honestly, not claimed excluded: a template-derived
gate bit on a worn accessory row is possible in principle
(2866) and was not censused; that lead is the successor's
whole census, not a reason to extend this cycle - the
producer channel it names (template rows, not save rows
or cast appends) is a genuinely new set discovered in the
last start, and this plan's three starts are spent exactly
on the shape it pre-registered. G4 stays PARTIAL. No user
action required.**

This is the end-of-budget review the r1 plan pre-registers
("in any case after the third start above 2863 (2866)"),
taken after all three budgeted starts because the census
legs the plan named are executed to their save-visible
limits and the remaining leg is a newly discovered
producer set that belongs in its own bounded cycle.

## What is actually achieved (2864-2866)

- Iteration 2864 (partial, offline): first census step -
  across all admitted magic entries, zero specials carry a
  clock-gate bit (0x02/0x04/0x08), so no `hero_spell` cast
  can append a clock-gated status row through the BUFF arm
  (record flags = special flags | 0x400). The gate model
  is already pinned (`test_clock_gated_status_rows`: 0x02
  phase 1.0, 0x04 phase 0.0, 0x08 hour window). The
  worn-row flag census was not done in this step
  (`hero_card` exposes `worn` but not the raw modifier
  rows). No product-level clock-stage assertion written.
  No port change.
  `evidence/rl5-c632-gate-bit-census-20261221.json`.
- Iteration 2865 (partial, offline): worn-side census
  limit - the save carries worn modifier rows only as
  (effect, amount) dword pairs (stride 0x14,
  `save_reader._load_hero_group_mods`), so a worn row's
  clock-gate bits are template/runtime-derived and not
  save-visible; no census API for them was located. With
  the magic side at zero, no real producer -> consumer
  pair with a clock-gated row was produced in this cycle's
  offline steps - the plan's boundary branch applies
  (clock-gated rows parked at product level), the model
  gate staying pinned by its test. A template-derived
  worn gate bit is explicitly not excluded. No port
  change. `evidence/rl5-c632-worn-flags-not-save-visible-20261221.json`.
- Iteration 2866 (partial, offline): lead recorded - the
  port DOES model template effect flags for rings and
  bracelets (`item_stats._accessory_template_mods`:
  (effect, amount, flags, zero) rows from the .itm tail,
  verified against 236.itm), so a template-derived
  clock-gate bit on a worn accessory row is possible in
  principle, unlike the save side. A full .itm template
  scan was not run (needs the `load_item_stats` pipeline
  per uid) and even a positive would need a
  clock-forwarding consumer stage. No port change.
  `evidence/rl5-c632-accessory-template-flags-lead-20261221.json`.

## Independent check performed

Workflow status (RE-C632 r1, review pending at the N=3
budget with three starts 2864-2866 accounted, no reporting
pending), REPORTS 2864-2866, the r1 plan, STATE through
Iteration 2866, GLOBAL_PLAN, USER_ACTIONS, LOOP head, and
all three evidence records; `python tools/re_workflow.py
status` run by the reviewer. Statically re-read the
decisive paths: `effect_rows._row_gate` (0x02 requires
phase 1.0, 0x04 requires phase 0.0, 0x08 is the packed
hour window, 0x200 always invalidates - FUN_1400dec0) and
`test_clock_gated_status_rows` as its pin;
`item_stats._accessory_template_mods` (headers 15/17 only,
exact tail shape, row[3] must be zero) and
`load_item_stats` (template_mods populated only for
headers 15/17, `None` otherwise);
`hero_card._template_rows` and `effect_totals`. That last
read adds one reviewer-verified consumer boundary the
cycle's reports did not state: template flags are stripped
before any consumer - `_template_rows` returns
(effect, amount) pairs only and applies a subtype filter
(`(flags & 63) == 1`, from the native bracelet_swap /
subtype239 observations), and `effect_totals` sums worn
rows ungated; only status records pass through
`modifier_value`/`_row_gate` with the forwarded clock.
So even a gate-bearing template row today reaches no
gated consumer arithmetic - the flag channel exists on
the template side (2866) but is dropped at the
`hero_card` join, and its low bits simultaneously carry
the subtype encoding, which overlaps 0x02/0x04/0x08
exactly (a subtype-1 row has flags&63 == 1 and therefore
cannot carry any gate bit; known rows: 236.itm flags
65/65, ring 233 flags 129, bracelet 76 flags 68 - subtype
4, native-observed unapplied). Whether template low bits
are ever clock gates rather than subtype is unproven and
is the successor's pre-registered rival, not a claim here.
No tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Corrections and fragmentation assessment

- No executed claim is corrected. 2865 completes the
  worn-row leg 2864 left open by locating why it cannot be
  censused from the save (flags are template/runtime-side),
  and 2866 finds the one modeled flag channel. Scope is
  stated exactly as executed: the magic census is
  complete over its set; the worn census is complete only
  to the save-visible limit; the template census is not
  done and is not claimed.
- Fragmentation: the flag-dimension chain C629 (Training
  per-record boundary) -> C630 (0x20 producer census) ->
  C631 (reachable tick branch witnessed) -> C632 (clock-
  gate producer census) has now walked the cast/state
  producers to a named boundary. The one live thread -
  the template flag channel - is carried into RE-C633 as
  a distinct producer set with its own census, not spent
  by renaming this cycle or extending past its planned
  shape. The model gate itself needs no further work: it
  is native-derived and pinned, and stays pinned in every
  outcome below.

## What is NOT established (labels)

- Product level (this cycle): no admitted `hero_spell`
  cast appends a clock-gated row (complete census, zero);
  no save-visible worn/backpack row carries gate bits
  (flags are not stored in the save); Training demo-cast
  records trace to the same zero cast producers. No
  produced gated row was driven through any consumer, so
  no counted-inside/zeroed-outside product witness exists.
- Model level (native-derived, pinned in 2766, unchanged):
  the FUN_1400dec0 gate semantics (day/night/hour-window/
  0x200) in `_row_gate`, pinned by
  `test_clock_gated_status_rows` with boundary minutes.
- Uncensused / unobserved: template flag words over all
  .itm accessories (headers 15/17); whether template low
  bits are subtype encoding only or can act as clock
  gates in the native manager list; any native clock-stage
  sheet read of a worn accessory at day/night stages.
  PORT_ONLY boundary (reviewer-verified join): the port's
  `hero_card` template join strips flags and subtype-
  filters, and worn totals sum ungated, so a template
  gate bit could not gate a worn total in the port today
  even if one exists natively.
- PORT_ONLY: every comparison this cycle is offline
  PORT_ONLY sharing the ported native-derived gate model;
  no native draw, turn or frame is claimed.

## Boundary and reopening condition

The boundary this cycle establishes: at product level,
clock-gated rows are parked - every producer feeding a
real consumer today (admitted casts, save-visible worn
rows, Training demo casts) either mints no gated row or
carries no visible flags, and the only route to a gated
witness in the examined sets is direct seeding, which the
plan excludes as acceptance. Reopening conditions, any
one sufficient: (1) the RE-C633 template census finds a
template row whose flags carry a gate bit in a position
that can reach a consumer (subtype-1-applied rows cannot,
by the &63 overlap - a candidate there would itself
refute the subtype reading); (2) a native discriminant
shows a worn template row's low bits gating by clock at
named stages; (3) a genuinely new producer with a real
consumer appears. The 0x20 re-apply branch stays PARKED
per C630; the Training cross-record stage stays
unobservable per C629; the tick tail stays parked after
C631. The trigger_11 pedestrian edge stays PARKED per
C628; the capacity branch stays PARKED per C627; the
level-4 worn-effect divergence stays the C619/C623
boundary.

## Successor RE-C633/G4 (baseline/review baseline 2866, N=3)

The full .itm template flag census and its consumer join:
enumerate every uid in items.pak (`items\data\*.itm`)
through the `load_item_stats` pipeline, classify each
header 15/17 template_mods row by (effect, amount, flags,
subtype = flags&63, gate bits = flags&0x0E) plus the
packed window field for any 0x08 row, with the known-row
controls pinned first (236.itm (24,40,65,0)/(27,3,65,0),
ring 233 flags 129, bracelet 76 flags 68) and the model
gate pin reproduced as the standing positive control;
bind the consumer join (the only template_mods consumer
is `hero_card._template_rows`, which strips flags,
subtype-filters to subtype 1, and feeds ungated worn
sums; status records are the only clock-gated consumer
arithmetic today). Then, only on a qualifying candidate -
a produced template row that both applies on the native
sheet reading and carries a gate bit in a position the
subtype encoding does not already claim - drive it
through its real consumer at named clock stages (inside,
outside, boundary minutes for an hour window) against the
hand-computed gate; or close on the named classification
boundary (template low bits are subtype encoding; no
gate-bearing applied row exists; the port's flag-stripping
join is then consistent with everything observed) with
clock-gated worn rows parked. N=3 is shortened from the
workflow default 6 for the concrete bounded shape: one
census start, one classification/consumer-join start
(acceptance only on a candidate), one conditional
defect-fix start; unused starts are surrendered on early
review. Pre-register the rivals before classifying:
(a) a qualifying gate-bearing applied template row reaches
a clock-forwarding consumer; (b) gate-bit patterns occur
only in subtype positions (flags&63 in {2,4,8...}) and
never on an applied row - the subtype reading stands and
template flags are not clock gates; (c) zero gate bits
(flags&0x0E == 0) across all template rows - the 2866 lead
closes negative. No direct seeding as acceptance, no
invented templates, no gate widening, no formula fits, no
native session in this plan; if classification leaves the
subtype-vs-gate reading materially ambiguous for a
specific row, that row and the native day/night sheet
discriminant it needs are recorded for a separately
reviewed revision under standing authorization derived
afresh from AGENTS.md and the live STATE mode.

## Close rule

COMPLETED only if a produced clock-gated template row is
observed counted-inside/zeroed-outside its window in a
real consumer at named clock stages (inside, outside, and
boundary minutes for an hour window) with totals equal to
the hand-computed gate (product change only if a shown
divergence required it - e.g. the flag-stripping join
proven wrong by a qualifying row). PARTIAL if the census
and classification show no qualifying producer -> consumer
pair (rivals (b) or (c)), if the only route to a gated
witness is direct seeding bypassing every producer, or if
the subtype-vs-gate reading of a candidate row can only be
discriminated natively and no native stage is in plan. No
retreat-search reruns beyond the census criteria, no
formula fits, no invented entries, no gate widening.

## Verification and limits

`python tests/test_effect_rows.py` (the model gate pin),
`python tests/test_item_stats.py` (template_mods rows and
controls), `python tests/test_hero_card.py` (the template
join and worn totals), plus `python
tools/validate_evidence.py` and workflow status for the
census evidence. All comparisons are deterministic
offline PORT_ONLY sharing the ported native-derived gate
model; no native draw, turn or frame is claimed, and no
window sizes apply unless the acceptance consumer is a Tk
surface, in which case both established sizes apply to
that surface only. Limits carried stand: the loaded
sheet's status records are empty by the native fresh-load
rule (not a gated-row consumer), `template_mods` is
populated only for headers 15/17 in the exact tail shape
(rejected shapes are a named census limit, not excluded
silently), non-accessory templates carry no modeled flag
channel, and the 0x20 branch stays parked per C630. G4
remains PARTIAL after this cycle in every outcome
(connected progression and ending stay open); G2 remains
PARTIAL with the trigger_11 edge parked; G3 remains
PARTIAL with the capacity branch parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.

## RESULTS_RU content for the reporter (RE-C632)

"RE-C632, старты 2864–2866, закрыт частично (PARTIAL).
Цель: проверить, есть ли в настоящем порту записи
эффектов, которые действуют только днём, только ночью или
только в определённые часы, и правильно ли их учитывает
потребитель. Итог: по всем допущенным заклинаниям таких
записей нет ни одной; в сохранениях у надетых вещей флаги
таких записей вообще не хранятся, поэтому и по ним
пропустить ничего нельзя; тренировочные записи берут
свои источники из тех же заклинаний. Сама модель
«действует только в свои часы» уже была раньше выведена и
закреплена тестом, и она не менялась. Порт не менялся.
Осталась одна непроверенная нить: флаги могут быть в
описаниях самих вещей в игровых шаблонах, но не в
сохранениях; следующий цикл проверит все шаблоны и то,
как порт читает эти флаги."

## Reporter input paths (closed cycle RE-C632)

- reviews/review-RE-C632.md
- reviews/archive/RE-C632/closure.json
- reviews/archive/RE-C632/task-plan-r1.md
- reviews/archive/RE-C632/iteration-reports.md
- reviews/transitions/RE-C632-to-RE-C633.json
- evidence/rl5-c632-gate-bit-census-20261221.json
- evidence/rl5-c632-worn-flags-not-save-visible-20261221.json
- evidence/rl5-c632-accessory-template-flags-lead-20261221.json
