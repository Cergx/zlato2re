# RE-C149 r1 review — live close status captured, but single-anchor with teleport and no stored-view pin; revise

Decision: `revise_approach`; `cycle_id` `RE-C149`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All three
canonical starts/reports 1635–1637 preserved verbatim (1635 PARTIAL, 1636
PARTIAL, 1637 COMPLETED). No failed/interrupted/research-only/unfinished IDs.
Original baseline 1634, review baseline 1634, counted 3/10 (interval 3/3).
Seven ceiling starts remain. No close.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1635 `b52246ef...` start
`2026-11-04T11:13:16.342463+00:00` PARTIAL; 1636 `9cc268ff...` start
`2026-11-04T11:50:53.282296+00:00` PARTIAL; 1637 `26dbf8f5...` start
`2026-11-04T11:55:00.850606+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`, `active_cycle` RE-C149; no other pending
gates. Evidence `evidence/product-iteration-1635/1636/1637.json` and
`runs/iteration1635/1636/1637-c149/` iteration reports are present;
contents below are taken from the canonical REPORTS bodies, not rerun
here. Selectively verified in code (read-only): the seed constant plus
its port-convention docstring (`replay/input_play.py` 6069–6089);
`placed_session_inputs` used by BOTH live placed paths — open (4453)
and reply (4493); the eight-field effect branch (4510–4517) naming via
`effect_status_notes` (4521) with kind-branched close wording
(4568–4576); the pure naming function (6092–6128); the defect source —
`configured_session_inputs` defaults `random_seed` to None
(`replay/dialogue_entry.py` 653–654). Selectively verified in the 1637
run artifacts (read-only): `status.json` five phases (`teleported`,
`before`, `after_p`, `after_screenshot`, `after_reply`), `errors: []`,
`after_p` naming page 10082 with 2 replies, `after_reply`
`reply closed the conversation and 1 variable write(s): soul_povtor=2`;
the capture script declares the teleport (lines 179–190) and schedules
teleport → `p` → `2` → screenshot → finish (lines 235–239), so the
reply path itself was untouched. Suites stay `803 OK`, floors stay 35,
`--slice` unchanged, entry 352/857 zero refusals and reply 269/338/0/0
per all three REPORTS bodies. Cycle file touches are port + evidence +
REPORTS per REPORTS bodies; 1637 added the seed constant and the live
call-site join with NO new test. Working-tree modifications outside
this cycle preserved untouched. Reviewer writes only this review, the
archive copies, the revision closure/receipts, the successor r2 plan
plus REPORTS metadata, and the prepend-only GLOBAL/USER entries below.

## What the r1 interval actually did (versus the r1 plan)

1. 1635 launched the real viewer on its own Tk loop and captured a LIVE
status line (`placed dialogue: nobody is placed within reach of (89,
150)` — from the running window, not a model). It found and fixed a
real regression the `--slice` path had masked since 1623:
`state['audio_backend']` and the placed quest surface were written
before `state = {...}` existed, so `--play` raised `UnboundLocalError`
while `--slice` stayed green. Both blocks moved after the dict; suite
803 OK. Walk blocked with the reason pinned: 258 arrow presses moved
the player only a few cells because the dispatcher drops keys while
`state['walking']` (`elif state['walking']: return`).
2. 1636 tried the two in-plan movement alternatives in-process and
pinned the limiter for each: settle-aware keys (256 ticks, no status
change — the `player.step` branch never executes, so `walking` was not
the limiter) and click-to-move on the target cell's screen position
(423 ticks, no status change; `live_movement()` with `command_screen` /
`controlled` / `camera` not resolvable through `gc`, so the click was
never effectively sent). Conclusion recorded: the actor cannot be
walked to the NPC from this harness without the mover object or a
closer start scene.
3. 1637 set the actor position in-process to (103,122) — a DECLARED
intervention — and pressed the viewer's OWN keys: `p` gave
`PORT_ONLY placed dialogue: Слуга Чернобога
(L93_2.P292_Chernobogs_Guardian2), page 10082, 2 replies...`, `2`
(reply 568) gave `placed dialogue: reply closed the conversation and 1
variable write(s): soul_povtor=2`. The run exposed a real live-only
defect: `configured_session_inputs('RL_5')` returns `random_seed:
None`, so reply 568 refused with `no random stream source for the
range [1, 7]`. Fix: `input_play.PORT_ONLY_RANDOM_SEED = 12345` with a
docstring declaring it a port convention (native seed lives in the
runtime thread block, not recoverable from a save),
`placed_session_inputs()` supplying it, used by both live placed
paths — so the viewer answers what the measured corpus answers.
4. Acceptance check. Item 1 NOT MET as written: the capture is ONE
anchor (writes-only guardian reply 568) of the planned per-anchor set
(tribe-only 4456, param 5190, writes-only Alfey 13764, trade+write
10383), reached by teleport rather than walk, with NO captured
status-string regression pinned through the stored-view anchors. Item
2 NOT MET as written: the bounded join moved (seed constant + both
live call sites) WITHOUT its observing regression — 1637 added
product code with no test, floors unchanged. The live Tk line for an
effect-carrying close IS genuinely captured through the real reply
path, but the plan's verification half is missing.

## Corrections and operational assessment

- Teleport is acceptable evidence for the status-naming question, not
for locomotion: coordinates were set, the reply path
(`choose_placed_reply_by_number` → `choose_placed_reply` → seeded
`open_placed_dialogue_at` → eight-field branch → `effect_status_notes`
→ kind-branched wording) was untouched, and both keys were the
viewer's own events through its real mainloop with the status read
from the live label. The walk gap is stated, not hidden: unassisted
viewer-input walking to an NPC remains unproven after two distinct
failed strategies.
- `PORT_ONLY_RANDOM_SEED = 12345` is an honest convention, not an
invented native value: 12345 has been the project's fixed corpus
measurement parameter since C126 (caller-seed arm 1564, consumer join
1565, viewer contract 1566; the 211-close census and every split pin
measure with it), and the native seed is session/thread state
(`0x1406EC31` advancing `[eax+0x14]`, per C125/C132) that no save
carries — the port must supply a caller seed. The docstring declares
exactly this; no native value is claimed. The measurement that would
settle a native value — sampling the native thread-block RNG state
during a live native RNG reply — is a native-runtime observation
outside the save-driven port contract: explicitly out of scope, not a
blocker.
- No fragmentation: live run with blocker (1635) → two movement
probes with limiters (1636) → declared-position live capture with
seed fix (1637) is one dependent chain on the same live-status path.
- Control/boundary discipline held: bounded foreground Tk observation
with artifacts under `runs/`, plus bounded product corrections only;
no authoritative/legacy writes. Calculated PORT_ONLY only; tribe
effect recorded not modelled — stated, not claimed.
- Pin discipline otherwise held: suites 803 OK, `--slice` and both
corpus splits intact throughout. The gap is precise: the 1637 product
change has zero test coverage.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual is one cheap headless test on the already-captured string.

## Why revise rather than close or extend

The r1 target's substance — a live Tk status line naming an
effect-carrying close — is durably captured through the real reply
path, but acceptance as written demands per-anchor captures plus a
stored-view regression, and the interval's own product fix (seed + two
call sites) landed without any observing test. Closing PARTIAL now
would pay the full close overhead (archives/transition/reporter)
while the same outcome's verification half is still open and in-plan —
the exact C146-r1 situation, resolved the same way. Extending the
budget without changing the target would re-aim at the same live
surface without naming the missing pin. A movement-only capture
without the teleport is NOT the cheap step (two distinct strategies
already failed; the mover object is not discoverable via `gc`), and
per-anchor live pixels multiply foreground cost for no new question.
The cheap, measurable step is one headless stored-view regression
pinning the EXACT 1637 live close string through the handler path with
the declared seed — it locks the wording, the seed fix and both call
sites, and fails before / passes after by construction (without the
seed, reply 568 refuses). Decision: revise in-cycle at 3/10 with seven
ceiling starts remaining, and reselect below.

## Next slice (RE-C149 r2)

RE-C149 r2/G2/N1, original baseline 1634, review baseline 1637, counted
3/10, new interval 0/1, next 1638, review by 1639 (then 4/10), hard
ceiling 10. The r1 chain stands — do not re-derive here: 1635 fixed
the `--play` `UnboundLocalError` and captured the live nobody-in-reach
status (suite 803 OK); 1636 eliminated settle-aware keys and
click-to-move (256/423 ticks, mover unresolvable); 1637 captured the
live page + close-with-`soul_povtor=2` statuses via declared teleport
plus the viewer's own `p`/`2` keys, and joined the declared
`PORT_ONLY_RANDOM_SEED` through `placed_session_inputs` into both live
placed paths (suite 803 OK, splits/slice intact). Next slice: ONE
stored-view regression test (floor 35 → 36, suite 803 → 804 OK)
through the exact handler call shape — open the l93_4 guardian stored
view with `placed_session_inputs('RL_5')`, reply 568 via
`choose_placed_reply`, assert `placed_close` with
`effect_status_notes == ['1 variable write(s): soul_povtor=2']` (the
1637 live payload) and `placed_session_inputs('RL_5')['random_seed']
== 12345`; evaluator splits (entry 352/857 zero refusals; reply
269/338/0/0) and `--slice` (10082/[10086, 568]) intact; no fabricated
effects, no save mutation. Ordered alternatives, explicitly NOT
co-targets in this interval: unassisted-walk capture without the
teleport, per-anchor live pixels (4456/5190/13764/10383), native
thread-block RNG sampling. Out of scope: a second effect family in the
same interval, party-path work (Kotar-only, zero in placed),
trade-panel rework beyond reuse, corpus recounts beyond the split
pins, all-Saves rescans, node-tag switch beyond the join,
operand/tag semantics beyond reuse, route-cause retries, panel
position-mapping retries, screen-join retries, save-menu hunt, whole
VM, debugger re-arm/single-step beyond a single observation, live
patching, native actor activation/AI/follow/combat, live
pose/proximity, native close/audio/world parity beyond the applied
join, new slot/schema, trade/door/equipment/travel, parked campaign
or C100–C148 recertification beyond reuse. Bounded headless
observation with verified cleanup plus one bounded test-only product
pin; runtime copies only under `runtime/disposable/work`, never
`base`; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C148 joins
are not recertified here.

## Handoff

Superseded r1 plan BEFORE this revision:
`reviews/archive/RE-C149/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C149/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C149/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C149-r1-to-r2.pre-revision.json`. Ready
REVISION receipt LAST:
`reviews/transitions/RE-C149-r1-to-r2.json`. No reporter for this
in-cycle revision. Default verifies authentic completed bridge/actual
agent_id and verify-revision; preserves 1635–1637 canonical bodies
(1635 PARTIAL, 1636 PARTIAL, 1637 COMPLETED), Iteration1411/history/
lessons and all accounting; aligns sole STATE/NEXT at 1637 (RE-C149
r2/G2/N1 at 3/10: r1 live-capture chain preserved, suite 803 OK,
floor 35; stored-view pin of the live close string plus seed open;
successor r2/G2/N1 pin, review baseline 1637, interval 0/1, next
1638/by 1639); then revises to r2. No REPORTS reset, no cycle
activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: revise_approach
cycle_id: RE-C149
current_revision: 1
next_revision: 2
original_baseline: 1634
review_baseline: 1634
counted: 3/10
review_budget_N: 1
interval: 0/1
next: 1638
review_by: 1639
hard_ceiling: 10
preserved_iterations: [1635, 1636, 1637]
acceptance_met: false
cycle_closed: false
cycle_remains_open: true
project_complete: false
review_path: reviews/review-RE-C149-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C149/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C149/iteration-reports-before-r2.md}
  - {kind: closure, path: reviews/archive/RE-C149/revision1-closure.json, cycle_closed: false}
recovery: reviews/transitions/RE-C149-r1-to-r2.pre-revision.json
receipt: reviews/transitions/RE-C149-r1-to-r2.json
receipt_kind: in_cycle_plan_revision
closed_cycle: null
reporter: none
state_next: RE-C149 r2/G2/N1 at 3/10, review baseline 1637, interval 0/1, next 1638/by 1639
unresolved_blocker: live close status captured on one anchor via declared teleport with the viewer-owned keys, but per-anchor live pixels, unassisted viewer-input walk (settle-aware keys and click-to-move both failed, mover unresolvable) and any stored-view regression of the captured string are all still open; the 1637 seed fix has no test
user_only_blocker: null
```
