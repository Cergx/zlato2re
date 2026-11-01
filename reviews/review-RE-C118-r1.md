# RE-C118 r1 review — registry and surface support the placement route; the named entry join is unattempted; extend

Decision: `extend_budget`; `cycle_id` `RE-C118`; `cycle_closed:false`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1530–1532 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1529, new
review baseline 1532, counted 3/10 (interval 3/3: r1 1530–1532). Seven
ceiling starts remain. Next interval 0/3, next 1533, review by 1535
(then 6/10). No cycle close, no REPORTS reset, no reporter.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate.

## What the interval actually did (versus the r1 plan)

1. r1 planned ONE entry candidate (a `RS_AddPerson_2`/spawn line or
   per-level `core.scr`/`init.scr` trigger context in `l2_2_1`, or the
   exact anchor-scoped absence of one) plus the alias/collision census as
   first producer. That producer was NOT executed: no spawn line scanned,
   no `l2_2_1` script trigger context read, no person-id/display-name
   collision census, and no anchor-scoped absence statement recorded.
   r1 acceptance item 1 is therefore unmet — deferred, not refuted.
2. 1530 SUPPORTED registry census, and it negatively answers the trigger
   half the C117 close had flagged. The registration idiom
   `push <handler>; push <name>; call [eax+4]` yields exactly **20
   commands** (ch_give … kill_person); the literal `scripts\dialogs`
   (0x1408DEF8) has exactly three code xrefs, all inside
   `cache_all_dialogs` (0x1400E948) and `kill_person` (0x1400E438).
   Dialogues are cached at startup and evicted on death; there is **no
   per-NPC "start dialogue" command** to be found — the entry is
   placement-driven, which is also what the all-11 `RS_StartDialog`
   census implied.
3. 1531 SUPPORTED surface measurement, covering the scr_dialog-key half
   of the alias surface: 261 SEF members, **1,427** person rows,
   **1,245** carrying `scr_dialog`, **863** resolved by the port's
   constructor; the rest are **20 distinct bare keys** with candidate
   split {0:2, 1:10, 2:6, 4:1, 5:1}. `dialogue_member_for_key` refuses
   bare keys by construction (scene qualifier required), so a
   unique-match fallback would settle 10 of the 20 and must fail closed
   on the ambiguous remainder. The person-id/display-name collision half
   stays open.
4. 1532 SUPPORTED in-tree pin of that surface. New
   `tests/test_dialogue_placement.py` (3 checks) re-walks every packaged
   SEF with a blind-scan control, asserts the measured counts and the
   bare-key split, and asserts bare keys raise rather than guess.
   Suite 700 → **703 OK** (floor 3 registered). Zero product files
   changed across the interval beyond the test plus the `run_all.py`
   registration.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: registry → surface → pin is one dependent chain,
  each start consuming the prior start's producer.
- Method note: the interval drifted off the written r1 route (the
  entry-candidate hunt) without an early-review request, but delivered
  serving producers plus a real negative (no start command exists)
  rather than an unrelated campaign — drift with evidence value, not
  scope escape.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why extend rather than revise or close

Why not revise: the outcome and the method both stand. The planned
entry-candidate producer (spawn line or trigger context, or the exact
absence) is still the right next step — it was simply not executed, so
there is no method change to justify `revise_approach`.
Why not close: the cycle's acceptance (ONE named SEF-to-entry record
joined against the visible Zemfira surface) is unattempted, not
evidence-limited. Closing PARTIAL now and reopening the identical join
as a new cycle with seven starts unused is cycle-per-edge
fragmentation.
Decision: same cycle, same outcome, next finite interval — execute the
deferred producer (r2 below), N=3.

## Next slice (r2)

r2/G2/N3, original baseline 1529, review baseline 1532, intervals
1533–1535: the deferred entry-candidate producer — scan the `l2_2_1`
level scripts for the Zemfira spawn/trigger (one `RS_AddPerson_2` /
`add_person` line or one `core.scr`/`init.scr` trigger context, or the
exact anchor-scoped absence: which scripts read, scan coverage, why no
call site can name the entry), complete the person-id/display-name
collision half for this ONE person (1531 already covers the key half),
and join ONE candidate against the `authored_dialogue` binding.
The bare-key unique-match fallback (10 of 20) lands ONLY behind a named
consumer with a stated visible contract: `authored_dialogue` stays
Zemfira-scoped in r2 (it asserts the Zemfira person id and anchors the
acceptance test) and is NOT generalised without a consumer. Static
reads only; no game/input/debugger/writes; no authoritative/legacy
writes; run outputs under `project_root/runs/`. Only operator clears
STOP. Acceptance: ONE named SEF-to-entry record (or the exact recorded
absence) joined against the port's visible Zemfira surface, or the
exact anchor-scoped blocker; no guessed addresses. Existing port
behavior unchanged unless a bounded defect with a stated visible
contract is corrected (with a failing-before/passing-after regression
or a stated reason it cannot). Do not repeat the r1 registry-idiom
census, full-SEF surface walk or placement-pin shapes beyond reuse.

## Handoff

Superseded r1 plan BEFORE replacement:
`reviews/archive/RE-C118/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C118/iteration-reports-before-r2.md`. Same-cycle
disposition (cycle_closed:false):
`reviews/archive/RE-C118/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C118-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C118-r1-to-r2.json`. No reporter
for this in-cycle revision.

Default verifies authentic completed bridge/actual agent_id and
verify-revision, preserves 1530–1532 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1532 (RE-C118 r2/G2/N3 at 3/10: 1530 registry/cache
negative, 1531 surface measurement, 1532 in-tree pin; suite 703 OK; r1
entry-candidate acceptance unmet, route deferred; successor r2/G2/N3
deferred-producer join, review baseline 1532, interval 0/3, next
1533/by 1535), then revises to r2. No REPORTS reset, no cycle
activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
