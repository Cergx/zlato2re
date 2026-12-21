# Review RE-C633 r1 - the full accessory template census finds the gate-bit patterns only inside the subtype encoding, so no counted worn row can be clock-gated and the 2868 fix statement is withdrawn - close RE-C633 PARTIAL (3 of 10 cycle starts used, 7 surrendered), park product-level clock-gated worn rows on the plan's classification boundary (rival b), and select RE-C634/G3 on the level-4 worn-effect divergence

**Verdict: ACCEPT 2867-2869 as executed and recorded within
their stated scopes, with the 2869 correction accepted as
the cycle's decisive result. Decide close_partial:
RE-C633 closes PARTIAL at revision 1 (3 unique starts:
2867 partial census, 2868 partial predicate bind, 2869
completed refutation; no failed, interrupted or unfinished
starts; the rest of the ceiling - seven starts - is
surrendered with the cycle, not transferred). The plan's
own close rule fires on its PARTIAL branch, rival (b):
gate-bit patterns (0x02/0x04/0x08) occur only in subtype
positions of the template flag word (151 accessory
templates, 149 rows censused; 9 templates, 25 rows carry a
gate bit pattern), and a subtype-1 row - the only rows the
native sheet applies and the only rows
`hero_card._template_rows` keeps - has flags&63 == 1 and
therefore cannot carry any gate bit. No qualifying
producer -> consumer pair exists, no counted-inside/
zeroed-outside acceptance was manufactured, and no port
change landed or is implicated. The 2868 statement that a
port fix "is justified" is WITHDRAWN by 2869 and the
withdrawal is accepted: the port already drops every
gate-bearing template row through the measured subtype
filter before any clock gate could apply. Product-level
clock-gated worn rows park here; the FUN_1400dec0 gate
model itself stays pinned by `test_clock_gated_status_rows`
and unchanged. G4 stays PARTIAL for its other open scope
(connected progression and ending); G3 stays PARTIAL with
its level-4 worn-effect divergence as the successor. No
user action required.**

This is the end-of-budget review the r1 plan pre-registers
("in any case after the third start above 2866 (2869)"),
taken after all three budgeted starts because the census,
the predicate bind and the classification leg the plan
named are all executed, and the classification lands on
the pre-registered boundary rival.

## What is actually achieved (2867-2869)

- Iteration 2867 (partial, offline): full accessory
  template census over all 153 header 15/17 templates in
  items.pak (46 with rows, 149 rows): 9 templates
  (5, 16, 35, 76, 89, 213, 216, 225, 239) carry 25 rows
  with gate-bit patterns 0x02/0x04. The admitted fixture
  WEARS template 76; its rows (effect 15, effect 44) carry
  the 0x04 pattern. Candidate bound as classification
  input only: at the fixture's night clock (hour 20) gated
  and ungated readings agree, so retained matches did not
  discriminate. No port change.
  `evidence/rl5-c633-gated-worn-candidate-20261221.json`.
- Iteration 2868 (partial, offline): CallersOf
  FUN_1400dec0 (the clock predicate) returns exactly ONE
  caller - FUN_14007fb0, the modifier manager - so the
  native predicate runs inside the manager for the records
  it aggregates. The port's worn path strips template flags
  before they could reach `_row_gate`. This start stated a
  fix was justified; that statement is withdrawn by 2869
  (below) and is not relied on. No port change.
  `evidence/rl5-c633-predicate-inside-manager-20261221.json`.
- Iteration 2869 (completed, offline): correction and
  refutation at the port level. Template row flags share
  the low six bits between the activation subtype
  (measured natively: only subtype 1 applies on the sheet)
  and the clock bits 0x02/0x04/0x08, so any gate-bearing
  row has subtype != 1 and is already dropped by
  `hero_card._template_rows` (template 76: flags 68 =
  subtype 4, rows effect 15/44). No counted worn row can
  be clock-gated; no fix is needed. FUN_1400dec0 running
  inside the manager stays true for runtime status records
  (already modelled by `_row_gate`). No port change.
  `evidence/rl5-c633-subtype-gate-overlap-refutation-20261221.json`.

## Independent check performed

Workflow status (RE-C633 r1, review pending at the N=3
budget with three starts 2867-2869 accounted, no reporting
pending), REPORTS 2867-2869, the r1 plan, STATE through
Iteration 2869, GLOBAL_PLAN, USER_ACTIONS, LOOP head, and
all three evidence records; `python tools/re_workflow.py
status` run by the reviewer. Statically re-read the
decisive paths: `hero_card._template_rows`
(`(flags & 63) == 1` filter with the native bracelet_swap /
subtype239 measurements cited in-file) and `effect_totals`
(worn rows enter the combined list as flags 0x40 absolute;
only status records pass `_row_gate` with the forwarded
clock), and `effect_rows._row_gate` (0x02 phase 1.0, 0x04
phase 0.0, 0x08 packed hour window - FUN_1400dec0). One
reviewer-verified corroboration strengthens 2869 beyond
its stated limit: `tests/fixtures/immunity_sum.json`
retains the native L20 sheet points for slot1 - base light
immunity 41 = 5+11+25 with ring 233's subtype-1 effect-44
row (25) counted and bracelet 76's subtype-4 effect-44 row
(25) not counted, and 51 = 5+11+25+10 after swapping 76
for ref 14 (effect 44, 10). At that sheet's night clock a
clock-gate reading of 76's 0x04 pattern would have counted
its 25 (light 66); the retained native sheet does not.
The subtype reading is therefore not merely unrefuted:
the one retained native point that could have shown the
gate reading on a worn template row shows the opposite.
No tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Corrections and fragmentation assessment

- One executed claim is corrected and the correction is
  accepted: 2868's "fix justified" statement rested on
  reading the template flag channel as gate bits reaching
  the worn consumer; 2869 shows the same low bits are the
  measured subtype encoding, the worn consumer already
  filters on it, and the retained immunity-sum sheet
  corroborates the filter natively. 2867's candidate and
  2868's single-caller bind both stand as observations;
  only the fix conclusion is withdrawn, in place, by its
  own successor start.
- Fragmentation: the flag-dimension chain C629 (Training
  per-record boundary) -> C630 (0x20 producer census) ->
  C631 (reachable tick branch witnessed) -> C632 (magic
  gate census at zero) -> C633 (template census: gate
  patterns only in subtype positions) has now walked every
  modelled producer set to a named boundary. Product-level
  clock-gated rows have no route from any examined
  producer to any real consumer, and this review closes
  that thread instead of extending it: no further cycle is
  spent on clock-gated rows absent a genuinely new producer
  with a real consumer. The successor pivots to the
  longest-carried reproduced defect in G3 (below) rather
  than another effect-record tail.

## What is NOT established (labels)

- Product level (this cycle): no counted worn row in the
  port can be clock-gated (subtype filter drops every
  gate-bearing template row); no produced template row was
  driven through a consumer at named clock stages, because
  no qualifying candidate exists. No port change.
- Model level (native-derived, pinned in 2766, unchanged):
  the FUN_1400dec0 gate semantics in `_row_gate`, pinned by
  `test_clock_gated_status_rows`, applying to runtime
  status records as modelled.
- Census level (complete over its set): all 153 header
  15/17 accessory templates - gate-bit patterns exist
  (25 rows) but only where flags&63 != 1.
- PORT_ONLY: every comparison this cycle is offline
  PORT_ONLY sharing the ported native-derived gate model;
  no native draw, turn or frame is claimed. The retained
  immunity-sum native sheet points above are earlier
  captured evidence, cited as corroboration only.

## Boundary and reopening condition

The boundary this cycle establishes: template low bits
are subtype encoding at product level - gate-bit patterns
in template flags never reach a consumer as clock gates,
because the only applied rows (subtype 1) cannot carry
them and the port's worn join drops the rest, consistent
with the retained native sheets. Reopening conditions,
any one sufficient: (1) a template row is shown natively
to apply on the sheet while carrying subtype != 1 with a
clock-dependent contribution (a day/night worn-accessory
sheet discriminant contradicting immunity_sum); (2) a
genuinely new producer mints a real clock-gated record
reaching a consumer (not direct seeding); (3) a subtype-1
row carrying a gate bit appears (impossible under
flags&63 == 1, so this would itself refute the encoding).
The 0x20 re-apply branch stays PARKED per C630; the
Training cross-record stage stays unobservable per C629;
the tick tail stays parked after C631. The trigger_11
pedestrian edge stays PARKED per C628; the capacity branch
stays PARKED per C627.

## Successor RE-C634/G3 (baseline/review baseline 2869, N=4)

The level-4 worn-effect divergence: the port's sheet
effect rule is correct at the measured level-20 points
but contradicted below level 20 - at level 4 the native
sheet excludes worn effect 8 (ref 6) and effect 11
(ref 76) and both failing backpack records, which no
current candidate explains (2801-2803); the effect gate's
inclusion narrowed to gate-passing records at level 20
(2800) and the worn rows then bracketed across
L1/L4/L10/L15/L18/L19/L20 (2802-2808), but its level
dependence is unmeasured and its native structure
unidentified (C619/C623 boundary, carried through every
closure since). This is a reproduced native-vs-port
defect on the hero sheet - a player-visible surface - not
a parked branch with an unmet reopening gate, and it is
the next coherent outcome: bind the worn-row application
rule across the retained level points, then fix the
implicated consumer site only if a divergence over the
same produced rows is shown, with a consumer acceptance
test at named level points. N=4 is shortened from the
workflow default 6 for the concrete risk that this rule
has already resisted C619-C623: one retained-points
rejoin start, one static consumer-bind start (the manager
predicate operands and the worn-row entry into
FUN_14007fb0, appender still unbound), one start for a
native discriminant at a named level/clock point only if
the static legs leave rivals undiscriminated, and one
conditional defect-fix/acceptance start; unused starts are
surrendered on early review. Runtime scope derives afresh
from AGENTS.md and the live STATE mode at begin; this plan
authorizes no inherited offline-only limit - a native
sheet read, if the plan's own legs call for it, runs under
standing authorization in the disposable work tree only.
No formula fits beyond candidates the retained points can
refute, no invented records, no direct seeding as
acceptance, and the capacity x1.1 branch is not mixed
into this divergence (separate object, PARKED per C627).

## Close rule

COMPLETED only if the worn-row application rule at the
divergent low-level points is bound (static or native
discriminant) and the port consumer reproduces the hand
rule at named level points - with a product fix at the
implicated site only if a divergence over the same
produced rows is shown. PARTIAL if the retained points
and static legs bound no candidate (level dependence
stays a named boundary with the discriminating
measurement recorded), if the only route is direct
seeding, or if a needed native discriminant is not
feasible under standing authorization and no static leg
separates the rivals. No retreat-search reruns beyond the
named points, no invented templates or records.

## Verification and limits

`python tests/test_hero_card.py` (the template join, worn
totals and sheet points), `python tests/test_item_stats.py`
(template_mods rows and controls),
`python tests/test_effect_rows.py` (the model gate pin),
plus `python tools/validate_evidence.py` and workflow
status for the rejoin evidence. All comparisons are
deterministic PORT_ONLY except any native discriminant the
successor plan itself names; no native draw, turn or frame
is claimed for offline legs. Limits carried stand: the
loaded sheet's status records are empty by the native
fresh-load rule; trigger-time relocation stays a named
boundary (C617 stop rule); classes 9/15/17 and header 8
beyond 918 stay unmeasured; the capacity branch stays
PARKED per C627. G4 remains PARTIAL (connected progression
and ending stay open); G2 remains PARTIAL with the
trigger_11 edge parked; G3 remains PARTIAL in every
outcome. RL_24/P55/Diary (C8) and the retaliation route
stay parked. Withdraw root and children before updates.
No authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.

## RESULTS_RU content for the reporter (RE-C633)

"RE-C633, старты 2867–2869, закрыт частично (PARTIAL).
Цель: проверить все шаблоны колец и браслетов — нет ли
там записей, действующих только днём, только ночью или в
определённые часы, которые порт неправильно учитывает у
надетой вещи. Итог: такие биты в шаблонах нашлись (9
шаблонов, 25 записей), но все они лежат в тех же младших
битах флага, где закодирован тип активации записи, а
применяются только записи одного типа — поэтому ни одна
применяемая запись не может зависеть от часа, а порт и
так отбрасывает остальные. Нативная сверка старых листов
подтверждает: запись браслета 76 не применяется ни днём,
ни ночью. Вывод 2868 о нужном исправлении отозван, порт
не менялся. Часовые записи остаются только моделью для
статусных записей заклинаний, как и прежде. Следующий
цикл берёт давнее расхождение листа героя на низком
уровне."
