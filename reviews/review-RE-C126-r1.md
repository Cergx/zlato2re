# RE-C126 r1 review — random-range class joined handler to viewer; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C126`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
starts/reports 1564–1566 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1563,
final review baseline 1566, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1564 `4fa6f984...` start
`2026-11-02T18:28:03.487611+00:00` COMPLETED; 1565 `66b2c9a9...` start
`2026-11-02T18:40:07.273325+00:00` COMPLETED; 1566 `471097b4...` start
`2026-11-02T18:48:38+00:00` COMPLETED. `review:null`,
`reporting:null`: no pending gates; `active_cycle` RE-C126.
Evidence `evidence/product-iteration-1564.json` through `-1566.json`
exist and agree with their REPORTS bodies. Selectively verified:
`replay/cs_dialogue.py` `RS_GET_RAND_MINMAX_I = 0x0700000A`, one
LCG advance per call, low/high argument read, `random_seed is None`
refusal; `replay/dialogue_entry.py` and `replay/placed_dialogue.py`
forward `random_seed`; `replay/input_play.py`
`placed_view_at_player_pixels` forwards it; `tests/`
`TestRandomRangeReader`, `test_the_random_range_reader_reaches_a_packaged_reentry`,
`test_the_seed_unlocks_two_placed_graphs_and_one_residual`,
`test_the_viewer_forwards_the_random_stream_source` all present.
Working-tree modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1564 SUPPORTED the producer half. `RS_GetRandMinMaxI` 0x0700000A →
   handler **0x14041BF8**: argument gate 0x14038C6C (failure returns the
   double at 0x14091510 = 0.0); body pushes `[0x14089748]` (high) and
   `[0x14089740]` (low), calls **0x140061E4**, which returns low when
   high <= low and otherwise draws from the generator **0x1406C09F**:
   `state = state*0x343FD + 0x269EC3`, return `(state>>16) & 0x7FFF`.
   Value is `low + trunc((draw * 2^-15) * ((high - low) + 0.99999)`
   (constants 0x1408D7B8 = 3.051850947599719e-05, 0x1408D7B0 = 0.99999).
   Census: **893** call nodes in **117** members; re-entry anchors
   `priest.age.cs` (`priest_povtor = rand(0,7)`), `37_1_soul.age.cs`
   (`soul_povtor`), `bear_1.age.cs` (`bear_1_povtor = rand(0,3)`).
   Product: caller-supplied `random_seed`, one LCG advance per call,
   refusal `no random stream source` when absent; `placed_dialogue_page`
   forwards it. Observing: `priest.age.cs` with LastPhrase 3950 /
   LastAnswer 568 writes `priest_povtor` **1.0** at seed 12345 and
   **0.0** at seed 7; without a seed the same path refuses. Reduced
   corpus 290/778 -> **292/782**. Suite **741 OK** (was 736).
2. 1565 SUPPORTED the consumer half on the full corpus with person
   parameters, item counts and level persons. Exactly three placed rows
   change: `l8.p633_totalizgmur` (l36 184,120) -> page **16950** and
   `l5_male2` (l5_1 206,149) -> page **2671**, both of which stop at
   `no random stream source` without a seed; `l1_2.p396_tipograf_leader`
   (l1_2 57,229) clears the random arm and then fails on the next named
   limit `unsupported call result target 'svet_tipmoney_time_now'`.
   Corpus 331/358 graphs (829 rows) without a seed -> **333/358
   (833 rows)** with seed 12345. One behavioural test pins the two
   pages and the two refusals; placement floor 19 -> 20. Suite
   **742 OK**.
3. 1566 SUPPORTED the viewer cutover. `open_placed_dialogue` and
   `placed_view_at_player_pixels` take `random_seed` and forward it to
   `placed_dialogue_page`; default None keeps fail-closed, so nothing is
   invented. Viewer test drives l36 (184,120) `l8.p633_totalizgmur`:
   page **16950** with seed 12345, refusal without. Viewer floor 6 ->
   7. Suite **743 OK**. Accounting note: begin was skipped; the marker
   carries the real start time and the iteration is counted once.
4. Acceptance check. Item 1: named class (`nap_dlg`) with handler,
   packaged anchors and packaged consumers joined ✓; residual
   `money` graph half-met — its random leg evaluates, but the full
   graph page stays refused on the distinct `svet_tipmoney_time_now`
   class ✗ with reason. Item 1 therefore HALF-MET at graph level.
   Item 2 MET: only bounded change is the random arm plus the seed
   contract with observing regressions; consumer counts moved only on
   the named class; no other port behavior changed. No fabricated
   pages.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: producer → consumer verification → viewer cutover
  is one dependent chain on the same random-range producer.
- Control discipline held: static reads, checkable packaged anchors,
  unit tests only; no game launch, input, debugger, memory writes,
  authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
  join through the existing evaluator with a caller-supplied seed;
  native page/reply pairing PORT_ONLY; no gameplay/input parity
  claimed. Seed-as-input is the explicit portability limit: native
  stream state is session state, so a stored seed would invent
  determinism; fail-closed refusal preserves the contract.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
  slice is static queries plus existing tests, needing no
  foreground/input. Optional user actions cannot block it.
- Provenance note: address constants (0x14041BF8, 0x140061E4,
  0x1406C09F, gate 0x14038C6C, 0x14091510/0x14089748/0x14089740,
  0x1408D7B8/0x1408D7B0) come from the 1564 handler evidence;
  census/residual/consumer-viewer facts come from the 1565/1566
  evidence. Not re-derived here.

## Why close rather than extend or revise

The r1 plan named ONE random-range class and allowed the residual
`money` graph as its in-class tail. Both landed: the nap_dlg legs join
and the tipograf random leg clears — the single remaining refusal names
a different call-result class (`svet_tipmoney_time_now` timer value;
slot evidence shows live values 0.0/410732.0, not a dice range). Chasing
it inside this outcome would cross the plan's own `No second target
class` boundary. Extending would spend coverage budget on a distinct
producer with its own command/handler contract; revising keeps the same
outcome but trades a distinct successor for refinement of an
already-joined arm (the port's honest analogue writes
`state[name] = value` from the caller seed, and no differing random
semantic was observed). Decision: close PARTIAL at 3/10 with seven
ceiling starts intentionally unused, and reselect one coherent coverage
successor below. The seed-as-input limit stays an explicit open edge,
not a silent drop.

## Next slice (RE-C127 r1)

RE-C127 r1/G2/N3, baseline 1566, review baseline 1566, interval 0/3,
next 1567, review by 1569 (then 3/10), hard ceiling 10. Bind ONE new
hold-out class the C126 plan explicitly scoped out: the
`svet_tipmoney_time_now` call-result target blocking the tipograf
leader graph — producer command/handler addresses, exact packaged
anchors, and the port join through the existing evaluator with an
observing regression — or the exact anchor-scoped reason its native
value is unobservable from save/packaged inputs (explicit fail-closed
analogue, no invented state). Successor alternatives in order:
unsupported predicate operands 8 + tag-8 1 via a small-tag dispatch
reaching a `D_Say` argument; non-hero item owners + residual `item`
targets. Out of scope: tag-50 `this` provenance beyond reuse, node-tag
switch beyond the chosen target, operand/tag-21 semantics beyond the
chosen target, C100–C126 recertification beyond reuse. Static reads plus
one bounded product correction only; no game launch, no input, no
debugger, no memory writes; no authoritative/legacy writes; run outputs
under `project_root/runs/`. Only operator clears STOP. The C104–C126
joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C126/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C126/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C126/closure.json`. Reporter inputs:
`reviews/archive/RE-C126/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C126-r1-to-RE-C127.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C126-r1-to-RE-C127.json`. ONE verified existing
@task C126 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1567. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1564–1566 canonical bodies (COMPLETED x3),
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1566, then activates successor RE-C127 r1/G2/N3. New review baseline
1566, interval 0/3, next 1567, review by 1569. C125 CLOSED PARTIAL
finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED
PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121
CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL
finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED
COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved;
C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED
PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL
finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL;
C102 COMPLETED preserved. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C126
current_revision: 1
final_revision: 1
original_baseline: 1563
review_baseline: 1566
counted: 3/10
N: 3
interval: 3/3
next: 1567
review_by: 1569
hard_ceiling: 10
preserved_iterations: [1564, 1565, 1566]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C126-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C126/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C126/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C126/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C126-r1-to-RE-C127.pre-transition.json
receipt: reviews/transitions/RE-C126-r1-to-RE-C127.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C126
reporter: one_verified_existing_@task_C126_reporter_before_1567
next_cycle:
  cycle_id: RE-C127
  type: svet_tipmoney_time_now call-result target (tipograf timer)
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1566
  review_baseline: 1566
  latest_review: reviews/review-RE-C126-r1.md
state_next: RE-C127 r1/G2/N3 at 0/10, review baseline 1566, interval 0/3, next 1567/by 1569
unresolved_blocker: none — tipograf full-graph page open on the distinct svet_tipmoney_time_now class with live slot values (successor method); seed-as-input limit recorded
user_only_blocker: null
```
