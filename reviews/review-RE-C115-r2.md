# RE-C115 r2 review — three packaged consumers landed; close partial, dialogue next

Decision: `close_partial`; `cycle_id` `RE-C115`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All SIX canonical
COMPLETED starts/reports 1515–1520 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1514, final
review baseline 1520, counted 6/10 (intervals 3+3: r1 1515–1517, r2
1518–1520). Four ceiling starts intentionally unused. No r3.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all six canonical bodies, with
read-only spot-checks of `replay/ui_panel.py::gpanel_character_labels`,
`replay/item_catalog.py::packaged_item_name/packaged_item_description` and
`tests/test_sdb_content_layer.py` + floor in `tests/run_all.py` (9). No
harness reruns, no re-analysis, no product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or
commits by reviewer. REPORTS markers carry the six body_sha256/started_utc
values consistent with the assignment facts — no provenance variance to
reconcile. Unrelated working-tree modifications preserved untouched and
unattributed to this cycle. `reporting:null`: no pending reporting gate.

## Acceptance — decoder consumed three times, registry tail still open

1. **SUPPORTED decoder + corpus + census (1515/1516/1517).** Per r1 review,
   unchanged: `walk_sdb`/`walk_sdb_auto` (XOR-0xAA text-only, exact-EOF),
   4→9-check corpus test with the measured 27 magic-plaintext / 16
   magic-less-XOR / 2 magic-less-ASCII split, inventory on the shared
   decoder, 45 tables / 21,518 records. Not re-derived here.
2. **SUPPORTED UI-label consumer (1518).** `gpanel_character_labels` joins
   nine Hero-sheet tags by explicit tag → key map (strength 6 through
   reputation 16) from `sdb\user_interface.sdb`, failing closed on
   duplicate/missing/blank; avoids the positional intelligence/wisdom swap;
   viewer passes labels into `describe(values, labels)` with unchanged
   default. Test: all nine asserted + foreign-table `{}`.
3. **SUPPORTED packaged-name consumer (1519).** `packaged_item_name` reads
   `sdb\items\lit_names.sdb` by UID, explicitly not native-confirmed;
   inventory rows show `<name> (packaged name)` instead of
   "Name unavailable"; two-pin native guard stays authoritative. Samples
   0/1/4/1847, None for 99999, ValueError on bad references.
4. **SUPPORTED packaged-description consumer (1520).** Same shape over
   `sdb\items\descriptions.sdb` (trailing CR/LF stripped); inspection
   fallback appends `(packaged description)`; native-confirmed path keeps
   precedence. Suite **696 tests OK**, floor 9.
5. **OPEN registry tail.** UID-to-class table, 64,846 exception,
   per-item serializer VA and keyed-record/port-save join remain unbound
   with no new anchor-scoped blocker recorded — the consumers did not need
   the tail, per plan item 3. Hence `acceptance_met:false`.
6. **SUPPORTED bounds and pins.** Static reads only; no game launch, input,
   debugger or memory writes. Optimization UNMEASURED. No native
   Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all six verbatim.
- Bound note: r2 planned ONE named row ("a second table is a
  next-interval producer, not a silent campaign") but landed three
  (labels, names, descriptions). Each is fail-closed, provenance-labelled
  and test-guarded, so this is benign over-delivery, not a defect — but it
  is exactly why the cycle must close here rather than absorb a fourth
  table as a silent campaign.
- No fragmentation: one content layer, one decoder, one corpus test, one
  dedup, three same-shape consumers in one outcome. Product changes with
  tests in every r2 start; the 1516 test caught a real claim error (kept).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only.
  No user-only blocker, no new approval gate. LOOP not stale.

## Why close rather than extend or revise

Why not extend: the r2 milestone (ONE row joined) is met three times
over. A third interval of same-shape tables has diminishing
native-contract gain and turns C115 into an open-ended campaign; the four
remaining candidates need distinct acceptance, not more C115 budget.
Closing at 6/10 with four unused matches C114 precedent.

Why not `revise_approach`: the method (static content-layer work) is
unchanged but the outcome is replaced (generic consumption → bounded
dialogue-phrase join with its own surface/contract), so an honest close
with a distinct successor is required — never a same-task rename.

## Close handoff

Close C115 PARTIAL finalr2/G2 at 6/10; open successor **RE-C116
r1/G2/N3: dialogue-phrase consumption (dialogsphrases-anchored)**,
baseline/review 1520, interval 0/3, next 1521, review by 1523 (then 3/10),
hard ceiling 10. Concrete next anchor: join ONE named dialogsphrases
phrase set (phrase keys, expected dialogue surface, exact evidence, decode
provenance stated) against the port's visible dialogue path. Class-65
property semantics and the serializer VA stay deferred: honestly
unresolved since C112–C114 with no new hypothesis, and the plan forbids
window rescans without one. Playable-build goals are too broad for one
cycle; the dialogue consumer is the next spine step.

Final r2 plan BEFORE replacement:
`reviews/archive/RE-C115/task-plan-r2.md`. Full-cycle reports BEFORE
reset: `reviews/archive/RE-C115/iteration-reports.md`. Cycle disposition
(cycle_closed:true): `reviews/archive/RE-C115/closure.json`. Recovery:
`reviews/transitions/RE-C115-to-RE-C116.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C115-to-RE-C116.json`. Reporter inputs:
`reviews/archive/RE-C115/reporter-inputs.json`. No reporter for the
superseded r1 revision (already resolved with cycle_closed:false).

Default verifies authentic completed bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1520 (RE-C115 CLOSED PARTIAL
finalr2/G2 6/10: 1515 decoder, 1516 corpus guard, 1517 dedup+census, 1518
UI labels, 1519 packaged names, 1520 packaged descriptions, suite 696 OK;
registry tail open; successor RE-C116 r1/G2/N3 dialogue-anchored,
baseline/review 1520, interval 0/3, next 1521/by 1523), preserves
1515–1520 canonical COMPLETED bodies, Iteration1411/history/lessons and all
accounting, activates, then dispatches ONE verified existing @task C115
reporter with fresh parent-clock UTC/unique complete result/ack BEFORE
1521. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence,
dispatch, activate, stage or commit.
