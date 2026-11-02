# RE-C131 r1 review — premise falsified, two adjacent joins landed; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C131`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1577–1579 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1576,
final review baseline 1579, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1577 `82cff178...` start
`2026-11-02T22:19:51.647689+00:00` COMPLETED; 1578 `7ed6f3c4...` start
`2026-11-02T22:22:00.624476+00:00` COMPLETED; 1579 `a3c20b94...` start
`2026-11-02T22:38:13.608504+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`; no other pending gates; `active_cycle`
RE-C131.
Evidence `evidence/product-iteration-1577/1578/1579.json` exist and agree
with their REPORTS bodies. Selectively verified in code/tests:
`hero_parameters` plus the `hero_sheet_parameters`-under-caller merge in
`replay/dialogue_entry.py`/`replay/placed_dialogue.py`; the `day_night`
arm with `no clock source for the day/night flag` in
`replay/cs_dialogue.py`; the sheet pin (page 2061, reply 2063) and the
day/night arm tests. Suite `758 -> 759 -> 760` and floors are
reported, not rerun here. Cycle file touches are port + tests + evidence +
REPORTS/STATE per REPORTS bodies; working-tree modifications outside this
cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1577 FALSIFIED the plan premise by measurement, no behaviour change.
Slot1's 114 per-level records carry no person or item names (0 payloads
contain `P528` or `QST_1_0_44`); only the hero record (`BT_HERO`) holds a
decoded wallet. The four owners' `scripts\persons\<name>.scr` bodies have
no inventory block (measured keys: res_name, radius_see/hear, level, six
stats, reputation, experience_value, reputation_delta, weapon, skills,
magic, ai, sometimes trade_panel). Ownership is established by the
packaged item commands — `RS_PersonTransferItemI` 0x05000001,
`RS_PersonTransferAllItemsI` 0x05000003, `RS_PersonAddItem` 0x05000004,
`RS_PersonRemoveItem` 0x05000005 — **796** calls naming **64** distinct
owners (619 Hero, then Buyer_Of_Stolen 14, Kotar 10, Mine_Gmur1 10).
Every packaged transfer of `QST_1_0_44` is Hero -> Smith (three, smith
graph) or Hustler -> Hero (one, guarded by the evaluated query), so no
packaged path grants the item to the hustler. Conclusion: the answer
depends on cross-graph transfer order and runtime trade — script state,
not save state — so the port keeps the named refusal and the 1576
four-row guard stands. Suite unchanged **758 OK**.
2. 1578 SUPPORTED the adjacent `INTELLIGENCE` parameter with a real save
source. Reader 0x140404F0 matches INTELLIGENCE at 0x140405A3; the arm at
0x140405D1 jumps to 0x140408E5, calling manager method 0x1400D4C0 (a
computed statistic through `[person+0x60]`, 0x14007FB0/0x1400619C — the
formula is not bound and is not needed for the value). The value itself
is saved: `read_hero_sheet` decodes the seven attributes from the
BT_HERO root record (fails closed when missing or ambiguous);
`dialogue_entry.hero_parameters(world)` exposes them and
`placed_dialogue_page`/`open_placed_dialogue` accept
`hero_sheet_parameters`, merged under caller-supplied values. Effect:
`l1_3 (276,114)` `l1.p618_svet_1zav` answers page **2061** (reply 2063);
without the sheet it keeps the named refusal. Corpus 342/842 ->
**343/843**, failures 10 -> 9; items-only 338/838 -> 339/839.
Verification: one placement test, three corpus harnesses supply the
sheet, 26 placement tests OK, full suite **759 OK** (was 758).
3. 1579 SUPPORTED the adjacent day/night call-result target.
`RS_GetDayOrNight` 0x06000000 (handler 0x14040D98): the `push -1` gate
passes for the packaged zero-argument calls, and the success path at
0x14040DAB reads the clock `[0x14088E14]` through vtable slot **+0x0C**
(the same session clock `RS_GetDaysFromBeginningI` reads at +0x18). The
arm accepts the command and writes the caller-supplied value; a missing
value raises instead of guessing day or night. Effect:
`l14_2.p507_astrologist_leader` pages **8450** (8451, 8452, 8454) and
`l9_3.p456_port_slut` pages **6017** (306, 1848, 308);
`l9_3.p433_docks_ghost` still refuses on a distinct residual. Corpus
343/843 -> **344/844**, failures 9 -> 8. Verification: one synthetic
test, three harnesses supply the flag, 70 targeted tests OK, full suite
**760 OK** (was 759), floor 43 -> 44.
4. Acceptance check. Item 1 NOT MET for the named class: the four
non-hero owner rows still refuse with the recorded save-decode reason —
the save cannot supply them. Two equivalent packaging/save-decidable
slices joined instead (hero-sheet parameter, session-clock flag), each
with static binding, exact packaged anchors/consumers and an observing
regression — a coherent pivot on 1577's recorded in-plan guidance, not
fragmentation. No fabricated pages. Item 2 MET: only the bounded
evaluator state moved with its regressions; the C104–C130 joins are not
recertified here.

## Corrections and operational assessment

- No product correction: 1577's falsification is a negative result with
the real mechanism identified (transfer census 796/64), not a missing
scan; 1578 leaves the 0x1400D4C0 formula unbound by design (value comes
from the saved sheet); 1579's fail-closed clock refusal is required, not
optional — a session value must not be invented.
- Honest caveat carried: 1579 measured that 1.0 and 0.0 give the same
page count, so the flipped rows do not branch on the flag value at this
state — the arm records the call result; value-dependent branching is
not proven.
- No fragmentation: falsification → recorded pivot guidance → two joins
on the same evaluator path; the shared person-parameter helper and the
item-count path did not drift.
- Control discipline held: static + save reads, checkable packaged
anchors, bounded product files plus observing regressions; no game
launch, input, debugger, memory writes, authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
joins; hero-sheet values are the client's saved sheet, while
day_night/days/seed stay caller-supplied session inputs with fail-closed
refusals — no native clock/session parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is static + save/package reads plus existing tests, needing no
foreground/input. Optional user actions cannot block it.

## Why close partial rather than extend or revise

The named outcome (save-derived per-actor inventory) is falsified, not
deferred: ownership lives in packaged transfer order plus runtime trade.
Extending spends ceiling starts refining already-joined arms or rewording
the same falsification. Revising keeps the same outcome while trading a
coherent distinct successor for rewording. The residuals need distinct
methods: an explicit transfer-model design decision for the four owners
(order-dependent graph state), caller-seed contracts for the four random
rows, the C128-named runtime observation for the tag-15 store. Decision:
close PARTIAL at 3/10 with seven ceiling starts intentionally unused,
and reselect below.

## Next slice (RE-C132 r1)

RE-C132 r1/G2/N3, baseline 1579, review baseline 1579, interval 0/3,
next 1580, review by 1583 (then 3/10), hard ceiling 10. Explicitly model
the packaged item transfers (order-dependent graph state — a design
decision worth its own cycle) for the four non-hero item-owner rows:
the 796-call/64-owner transfer census from 1577 as reuse, a stated
ordering rule over the packaged calls, exact anchors, and the port join
through the existing item-count path with an observing regression — or
the exact anchor-scoped reason it stays fail-closed. Successor
alternative in order: the `docks_ghost` residual. Out of scope: tag-15
sense beyond reuse (needs the C128-named runtime observation),
node-tag switch beyond the chosen rows, operand/tag-21/6/8/id-0/
party-name/parameter/clock semantics beyond reuse, route-cause retries,
panel position-mapping retries, screen-join retries, save-menu hunt,
keyboard delivery retries, live Tk viewer capture, whole VM, debugger
re-arm/single-step implementation, live patching, native actor
activation/AI/follow/combat, live pose/proximity, native close/audio/
world parity beyond the recorded join, new slot/schema, trade/door/
equipment/travel, parked campaign or C100–C131 recertification beyond
reuse. Static + save/package reads plus one bounded product correction
only; no game launch, no input, no debugger, no memory writes; no
authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP. The C104–C131 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C131/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C131/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C131/closure.json`. Reporter inputs:
`reviews/archive/RE-C131/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C131-r1-to-RE-C132.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C131-r1-to-RE-C132.json`. ONE verified existing
@task C131 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1580. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1577–1579 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1579, then activates successor RE-C132 r1/G2/N3. New review baseline
1579, interval 0/3, next 1580, review by 1583. C130 CLOSED COMPLETED
finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED
PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126
CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved;
C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1
preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED
finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED
PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117
CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1
preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL
finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111
CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/
C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED
preserved. Reviewer does not edit STATE/status/RESULTS_RU/
product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C131
current_revision: 1
final_revision: 1
original_baseline: 1576
review_baseline: 1579
counted: 3/10
N: 3
interval: 3/3
next: 1580
review_by: 1583
hard_ceiling: 10
preserved_iterations: [1577, 1578, 1579]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C131-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C131/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C131/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C131/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C131-r1-to-RE-C132.pre-transition.json
receipt: reviews/transitions/RE-C131-r1-to-RE-C132.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C131
reporter: one_verified_existing_@task_C131_reporter_before_1580
next_cycle:
  cycle_id: RE-C132
  type: packaged item-transfer ownership model for the four non-hero item-owner rows
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1579
  review_baseline: 1579
  latest_review: reviews/review-RE-C131-r1.md
state_next: RE-C132 r1/G2/N3 at 0/10, review baseline 1579, interval 0/3, next 1580/by 1583
unresolved_blocker: four non-hero item-owner rows need an explicit packaged-transfer ownership model (order-dependent graph state); four random rows need caller seeds; tag-15 store still needs the C128-named runtime observation or stays guarded; docks_ghost refuses on a distinct residual
user_only_blocker: null
```
