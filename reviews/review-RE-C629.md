# Review RE-C629 r1 - the two-record tick walk is pinned at model level and the Training snapshot does carry the older record, but the Training/demo-cast consumer ticks each record individually, so the cross-record removal-plus-repack dance is structurally unobservable on that path - close RE-C629 PARTIAL (3 of 10 cycle starts used, 7 surrendered), name the demo-cast per-record boundary, and select RE-C630/G4 to test the combat round-end whole-list path through real cast appends

**Verdict: ACCEPT 2855-2857 as executed and recorded within their
stated scopes. Decide close_partial: RE-C629 closes PARTIAL at
revision 1 (3 unique starts: 2855 completed, 2856-2857 partial;
no failed, interrupted or unfinished starts; the three
remaining interval starts and the rest of the ceiling - seven
starts in all - are surrendered with the cycle, not
transferred). The r1 plan's own close rule fires verbatim:
"PARTIAL if the removal/repack tick stage is structurally
unobservable in the consumer (named stage and reason
recorded)". 2855 establishes the tail is genuinely open at
product level (the mixed-walk hand computation, including the
0x10-removal re-applying 0x20 to the previous record, is pinned
in `test_effect_rows` at MODEL level only; no consumer test
asserts a two-record list, a same-tick removal+repack, or a
consumer-vs-direct combined total) and pre-registers the pair.
2856 removes the plan's other boundary branch: the Training
snapshot DOES carry the cast effect records
(`demo_cast_effects`, sources, totals, `combined_effect_totals`),
so the older record can enter through the product snapshot
lifecycle. 2857 then binds the decisive stage: the
Training/demo-cast consumer ticks each record INDIVIDUALLY
(`skirmish_ui._tick_demo_effects` passes a one-element list
`tick_timed_durations([record], elapsed)` with the record's own
round delta and rebuilds the kept lists in order), so the
native cross-record index dance - the C607 tail - cannot be
witnessed on that path; the whole-list tick exists only at the
combat round end (`combat_sim` `records[name] =
tick_timed_durations(records[name], 1)`). No port change landed
and none is implicated on this path: the per-record design is
the port's stated convention (each record ages by its own
provenance round, a later append never ages for earlier
rounds), the combined totals are still computed over all kept
records, and the model walk the consumer would need to match
is already pinned. Extending the remaining starts on the same
Training consumer was considered and rejected: more starts on
a structurally per-record tick cannot manufacture the
cross-record stage, and changing `_tick_demo_effects` to a
whole-list tick would be inventing new product semantics
without a native bind for this demo surface - no divergence
is shown against any bound contract, only a stage that does
not exist there. The combat-path two-record setup was not
attempted in this cycle and is a separate consumer with a
separate producer (batch fight records on an actor, appended
by real casts, ticked whole at round end), so it is the
successor outcome RE-C630/G4 below, not a rename of this
cycle: this cycle's three starts are surrendered here. G4
stays PARTIAL. No user action required.**

This is the early review on the boundary the r1 plan names
("Review on acceptance or boundary; in any case after the
sixth start (2860)"), taken after three starts because the
boundary outcome is already established by the tick-site
reading and the remaining starts have no planned work on the
Training consumer that could change the verdict.

## What is actually achieved (2855-2857)

- Coverage reconciliation and pre-registration (2855,
  completed, offline): the two-record tick walk IS pinned at
  model level (`tests/test_effect_rows.py` mixed-walk hand
  computation, including the 0x10-removal re-applying 0x20 to
  the previous record) but NOT at product level - no consumer
  test asserts a two-record status list, the same-tick
  removal+repack, or a consumer-vs-direct combined total. The
  pre-registered pair: newer (cast append, round r2)
  [0x13,16,0x20,210 s], older (Training snapshot, round r1)
  [0x14,5,0x10,60 s], newer first; at elapsed 60 the hand walk
  removes the older and repacks the newer to 90 s (7681), the
  model returning exactly that, with E=59/E=30 negative
  controls (no removal). The reconciliation distinguishes
  already-pinned model cases from the open product tail so no
  start is spent re-pinning.
- Consumer-path scoping (2856, partial): the Training snapshot
  carries the cast effect records (`demo_cast_effects`,
  sources, `demo_cast_effect_totals`, `combined_effect_totals`)
  among its keys, so the older record CAN enter through the
  product snapshot lifecycle and the plan's boundary branch
  "records outside the snapshot" does NOT apply. Tick sites
  bound: `skirmish_ui.py` 1395-1408 (single record) and
  `combat_sim.py` round end (whole list). The acceptance test
  itself was not written in this start.
- Product-level tick scope (2857, partial): the demo-cast
  consumer ticks each record individually
  (`skirmish_ui._tick_demo_effects`: one-element list, own
  round delta from its provenance `ticked_round`, kept lists
  rebuilt in order), so the native cross-record index dance
  (a 0x10 removal re-applying the 0x20 branch to the previous
  record, the shifted record then processed fully) is
  structurally unobservable on that path - a one-element list
  can never exercise the re-application. The whole-list tick
  exists only at the combat round end in `combat_sim`.
  Combined totals in the UI are still computed over all kept
  records after the per-record ticks, so total equality is
  assertable but cannot witness the dance. No port change.
  The combat-path two-record product setup (a fight carrying
  two timed records on one actor) was NOT attempted.

## Corrections and fragmentation assessment

- No prior claim is corrected this cycle. 2856 corrects the
  plan's open either/or in favour of the snapshot path
  carrying the older record; 2857 corrects the plan's
  implicit assumption that the consumer tick stage would
  witness the walk, by binding the per-record design in
  `_tick_demo_effects` (its docstring states the convention:
  one elapsed minute per round, each record ticked with its
  own round delta so a later append never ages for earlier
  rounds).
- Fragmentation: C629 is one bounded boundary determination,
  not a chain extension: reconcile/pre-register (2855), scope
  the product path for the older record (2856), bind the tick
  stage (2857). The tail now stops at its named boundary on
  the Training consumer under its own pre-registered rule,
  and the successor moves to the one remaining consumer that
  ticks whole lists (combat round end) with its producer
  scoped first - not a retry of the demo-cast stage. The
  per-record ticking may itself be the intended product
  semantics for the demo surface (each record ages by its own
  provenance); in that case the cross-record dance is
  model-only by design there, and no defect is claimed.

## What is NOT established (labels)

- Model level (native-derived, pinned in 2765/2855): the
  two-record `tick_timed_durations` walk for FUN_1405719c,
  including the corrected 0x20 re-apply after a 0x10 removal
  and the pre-registered pair hand computation (older removed
  at elapsed 60, newer repacked to 90 s / 7681; no removal at
  E=59/E=30).
- Product level (code-bound, 2856-2857): the Training snapshot
  carries `demo_cast_effects` and totals, so a second record
  can enter via snapshot restore; the demo-cast tick is
  per-record by design, so the cross-record dance is
  structurally unobservable on that consumer. No consumer
  two-record aging test was written and no combined-vs-direct
  product assertion was run in this cycle.
- Unobserved / unsupported: any product consumer witnessing
  older-removed-while-newer-repacks under the whole-list
  walk; whether a fight (`combat_sim` round end) can carry
  two timed records on one actor to an expiry tick; product-
  level clock-gated rows (model-only, 2766).
- PORT_ONLY: every comparison in this cycle is offline
  PORT_ONLY over the ported native-derived tick model; no
  native draw, turn or frame is claimed.

## Boundary and reopening condition

The Training/demo-cast consumer boundary is named per the r1
close rule: stage = the demo-cast tick
(`skirmish_ui._tick_demo_effects`), reason = per-record
ticking by stated convention, so a one-element list can never
exercise the cross-record re-application. The tail reopens on
that consumer only if a genuinely new product surface feeds a
whole actor record list through `tick_timed_durations` in the
Training UI (a semantics change that would need its own
native bind, not a test-only revision). The combat round-end
whole-list path is not parked as unobservable - it is
unattempted, and RE-C630 scopes its producer first. The
trigger_11 pedestrian edge stays PARKED per C628 (exit-select
remains the verified route; reopening only on a bound
actor-position reader proven for another consumer). The
capacity branch stays PARKED per C627 (no third successor
absent genuinely new positive evidence). The level-4
worn-effect divergence stays the C619/C623 boundary.

## Successor RE-C630/G4 (baseline/review baseline 2857, N=4)

Live status-record aging at combat round end: whether a real
`simulate_battle` fight (hero cast appends via the admitted
`hero_spell` route) can carry two timed records on one actor
to a round-end whole-list tick where the older expires while
the newer repacks, with the fight's final records equal to
the hand-computed whole-list walk over the appended records.
N=4 is shortened from the default 6 for the concrete risk
2857 named: the producer is unproven (which spell entries
append timed 0x10/0x20 records, whether repeated casts
accumulate qualifying records on the target, and whether the
fight lasts long enough at elapsed 1 per round for an expiry
tick to occur before the outcome ends it).

1. **Producer enumeration first (offline, at most two
   starts).** Enumerate the admitted cast producers
   (`load_magic_entries` entries through `resolve_entry_cast`:
   main+side row appends via `status_append`, field2 flag bits
   0x10/0x20, packed durations from base/k duration) and the
   fight constraints in `simulate_battle` (hero EP/AP
   affordability per round, appended-record accumulation on
   the target, poison interaction, outcome/death ending the
   fight before any expiry). Pre-register the rivals before
   the acceptance drive: (a) a qualifying entry/fight exists
   - two timed records on one actor reach an expiry tick;
   (b) producers accumulate only non-qualifying records
   (e.g. 0x10-only rows such as the pinned `gods_ice_blood`
   0x450 records in `tests/test_combat_sim.py`); (c) qualifying
   records exist but the fight outcome ends before the expiry
   tick at elapsed 1 per round. Direct seeding of a records
   list is not consumer acceptance (it re-pins the model
   walk already pinned in 2855).
2. **Consumer acceptance (deterministic fight, both rivals
   discriminated by stage).** Drive the qualifying fight
   through `simulate_battle` itself and assert at the expiry
   tick stage - using `max_rounds` truncation at tick-1 and
   at the tick as the observable stages, since the batch
   consumer returns final records - that the older record is
   removed at that round-end tick while the newer repacks in
   the same tick, the final record list equal to the
   hand-computed whole-list walk (including any 0x20
   re-apply to the previous record after a 0x10 removal, and
   the shifted record then processed fully). No window
   sizes apply (batch consumer, deterministic by seed).
3. **Defect fix only on shown divergence.** If the fight
   result diverges from the hand walk over the same appended
   records, fix that implicated site (round-end tick wiring
   in `combat_sim` or the append join), pinned by a
   failing-then-passing `test_combat_sim` test. No other
   site changes; no formula fits, no gate widening.

Close rule: COMPLETED only if older-expires-while-newer-
repacks is observed at a round-end tick in the fight consumer
with final records equal to the hand-computed walk (product
change only if a shown divergence required it). PARTIAL if
enumeration shows no qualifying producer, or qualifying
records cannot reach an expiry tick before the fight outcome
ends it - the boundary named with producer/stage/reason. No
direct-seeding acceptance, no retreat-search reruns, no
native session planned (offline PORT_ONLY; runtime scope
derives afresh from AGENTS.md and the live STATE mode only
if a native discriminant becomes necessary and is separately
reviewed). Product-level clock-gated rows stay a limit
unless a castable entry in this route produces one (model-
pinned in 2766). Early review on acceptance or boundary;
unused starts surrendered. G4 remains PARTIAL after this
cycle in every outcome; G2 remains PARTIAL with the
trigger_11 edge parked; G3 remains PARTIAL with the capacity
branch parked; RL_24/P55/Diary (C8) and the retaliation
route stay parked.

## Optimization / operations

No measured bottleneck was demonstrated this interval; the
three offline starts were cheap, and the cost was scope, not
compute. No tooling cycle is justified: the producer
enumeration RE-C630 needs is a bounded read over existing
magic-entry data and the existing `simulate_battle` test
surface, not new infrastructure.

## Independent check performed

Read AGENTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md
(whole), AUTONOMOUS_RE_STATE.md header through Iteration
2857, AUTONOMOUS_RE_LOOP.md charter opening, AUTONOMOUS_RE_GLOBAL_PLAN.md,
AUTONOMOUS_RE_TASK_PLAN.md RE-C629 r1, AUTONOMOUS_RE_REPORTS.md
(2855-2857), AUTONOMOUS_RE_USER_ACTIONS.md and
reviews/workflow-status.json; ran
`python tools/re_workflow.py status` (RE-C629, review pending
early on the plan's boundary after three starts, no reporting
pending). Independently re-read all three evidence files
whole (reconciliation-prereg, consumer-path-scope,
per-record-tick-scope) and checked the decisive claims
against source: `skirmish_ui._tick_demo_effects` ticks
`tick_timed_durations([record], elapsed)` per record with its
own `ticked_round` delta (replay/skirmish_ui.py:1385-1414);
the whole-list tick exists only at `combat_sim.py:1799`
(round end, `records[name] = tick_timed_durations(records[name], 1)`);
the model walk including the 0x10-removal 0x20 re-apply is in
`effect_rows.tick_timed_durations` (replay/effect_rows.py:356-430).
For the successor, read the cast-append producer chain
(`magic_entries.resolve_entry_cast` main+side rows via
`status_append`, `combat_sim.new_battle_state` records,
`simulate_battle` round-end tick and the pinned
`gods_ice_blood`/`dark_boiling_blood` hero-spell tests)
statically. No tests, game, debugger or builds run by the
reviewer; the parent runs checks after the owners finish.

## RESULTS_RU content for the reporter (RE-C629)

"RE-C629, старты 2855–2857, закрыт частично (PARTIAL). Цель:
в тренировочном режиме порта показать на уровне продукта,
как старая запись эффекта снимается в тот же ход, когда
младшая перестраивает остаток времени. Итог: на уровне модели
такой переход уже закреплён тестом, а снимок тренировки
действительно переносит записи эффектов, поэтому старая
запись может войти в продукт; однако тренировочный
потребитель обрабатывает каждую запись по отдельности,
поэтому общий межзаписный переход там наблюдаем быть не
может — это названная граница, а не ошибка расчёта. Порт не
менялся. Главная оговорка: тот же переход возможен только
на боевом конце хода целым списком записей; этот путь не
проверялся. Новых игровых возможностей не добавлено.
Преемник RE-C630/G4 сначала проверит, какой боевой путь
вообще может нести две такие записи. Подробности:
reviews/review-RE-C629.md."
