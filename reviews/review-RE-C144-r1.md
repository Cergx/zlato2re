# RE-C144 r1 review — teardown named, duration proven, trigger still open; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C144`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1618–1620 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1617,
final review baseline 1620, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256 values from the active file (1618 `6bd882ed...`, 1619
`01e1c8a6...`, 1620 `700799a9...`); bodies match the run reports and the
evidence JSONs `evidence/product-iteration-1618/1619/1620.json`.
Selectively verified in code (read-only): the duration/proxy docstring
(`replay/dare_audio.py` lines 27–54: 1.6 s fails / 2.0 s plays, byte
constant kept only because the port does not decode OGG) and the consumer
wording (`replay/input_play.py` lines 6089–6091: `measured DARE byte proxy
for the ~2 s duration floor, expected not to report a stable position`).
Suite 790 OK, `--slice` unchanged, splits unchanged (entry 352 zero
refusals; reply 268/338/0-refusal/1-no-page) per all three reports.
Working-tree modifications outside this cycle preserved untouched.
Reviewer writes only this review, the archive copies,
closure/reporter-inputs, the transition receipts, the successor plan
plus fresh REPORTS header, and the prepend-only GLOBAL/USER entries
below.

## What the r1 interval actually did (versus the r1 plan)

1. 1618 answered HALF the planned static question and corrected the
cursor semantics. Static: the clearing site `0x100017C0–0x10001819` is a
**teardown** routine — vtable slot `+8` on the objects at `+0x1002F08C`,
`+0x1002F094`, `+0x1002F090`, zeroes them, then `mov [esi+0x1002F030], 0`
and `[esi+0x1002F034], 0` — exactly the slot
`_DARE_StreamGetFilePosition@8` tests for emptiness, which is why a
torn-down stream yields `-1` with error 5. Measured immediate polling
(0/5/10/…/320 ms): position is **not** monotone — `a2` reports 46508 once
then 0; `vy_po_delu` reports 0 then -1; `togda_izvinite` reports 88200
then stable 176400. The 61/7 split is a split of **cursor behaviour**,
not audibility. Port wording corrected from "expected to abort" to
"expected not to report a stable position". No audible line claimed.
2. 1619 proved the boundary is **duration, not size**, by controlled
experiment: six synthesized tones from one encoder (440 Hz, 44100 Hz
mono, only duration varying). 0.5 s never reports; 1.0 s and 1.6 s report
88200 once then 0; 2.0 s, 2.5 s and 4.0 s hold 176400 — all far below the
34303-byte figure that separated the packaged corpus. The byte correlation
was a **proxy**. Constant docstring and viewer status now say so.
3. 1620 confirmed the duration reading on the corpus: all 68 placed
references decoded with libsndfile and joined to the 1616 play/fail
result. Longest failing 1.678 s
(`Shurba_Hals_Girlfriend\zdravstvuj_eshe_raz.ogg`), shortest playing
2.313 s (`Canceler\togda_izvinite.ogg`), no overlap — matching the
synthesized 1.6 s / 2.0 s boundary. Byte constant kept as documented
proxy (port does not decode OGG at runtime). No suite test added
(libsndfile would be a new runtime dependency).
4. Acceptance check. Item 1 NOT MET: the plan asked for the slot-clear
**condition** — which call/site zeroes the slot early for short streams,
what threshold or check it applies — or the exact anchor-scoped reason
static recovery stays inconclusive. What arrived is the **teardown**
routine plus the tag scheme (`and ecx,0xf0000000; cmp ecx,0x20000000`
selecting one object type in that teardown), not the decision that
triggers it. The duration boundary is measured three ways, not explained
as a decoder branch. Item 2 MET: only the bounded join moved (teardown
naming + duration/proxy docs + consumer wording), with the extended
placed-audio test as observing regression; C104–C143 joins not
recertified here.

## Corrections and operational assessment

- The teardown site is a genuine named read (module-level clear of the
exact slot the `-1` read tests), not a rewording of the empirical bound.
- The duration boundary is genuine measurement, not speculation:
controlled synth sweep (content/encoder constant) plus independent corpus
decode with no overlap, both pointing between 1.6 s and 2.0 s.
- The byte-constant demotion is correct: every synth file plays-or-fails
far below 34303 bytes, so size cannot be the cause; keeping the constant
is justified only as a runtime proxy and is now labelled as such.
- The cursor demotion is correct: single-shot 46508-then-0 and 0-then--1
trajectories refute monotone progress; "stable position" is the honest
contract.
- No fragmentation: locate-teardown (1618) → isolate-variable (1619) →
confirm-on-corpus (1620) is one dependent chain on the same audio path.
Arithmetic/session/census/admission arms and Zemfira/Alfey routes did not
drift.
- Control/boundary discipline held: bounded headless observation with
verified same-run cleanup (`_dare_synth` and `_dare_play_*` removed, no
`_dare*` leftovers); `work` only, never `base`; no game launch, input
injection, debugger, authoritative/legacy writes.
- Pin discipline held: entry 352 / reply 268/338/0/1 and `--slice`
intact throughout; placed-audio test asserts the new wording (floor 22).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual that matters is a deep static decoder question with a small
payoff, while recorded-but-unmodelled effect families with visible
consumers wait.

## Why close partial rather than extend or revise

The r1 target named the DLL condition behind the early clear. Half
arrived: the teardown site is named with bytes, and the boundary is now a
measured ~2 s duration with the byte figure demoted to proxy. What did
not arrive is the trigger — which decoder branch decides a short stream
is done early. Extending spends ceiling starts re-averaging the same
68-row split or rewording the finished/aborted statuses, which 1618–1620
already pinned. Revising keeps the same outcome while trading the
successor choice for more words. The interval spent its N=3 budget
honestly at 3/10 with deliverables worth keeping (named teardown +
corrected cursor contract + proven duration boundary + proxy docs +
consumer wording), so: close PARTIAL at 3/10 with seven ceiling starts
intentionally unused, stop the audio-measurement line here, and carry the
visible-surface gap as the narrow successor below.

## Next slice (RE-C145 r1)

RE-C145 r1/G2/N3, baseline 1620, review baseline 1620, interval 0/3,
next 1621, review by 1624 (then 3/10), hard ceiling 10. Make one
recorded-but-unmodelled placed effect visible instead of measuring audio
a fifth way: carry the **single recorded deferred quest request** (1
reply in the 1599 effect-surface census: 463 state writes / 9 item moves /
27 policy / 69 audio / 1 deferred) to the placed-close consumer — name
the recording run at the evaluator level, carry it through `view_effects`
to the `placed_close` view, and name it in the reply-close status with
the existing fail-closed "native quest effect unresolved" contract. The
Kotar quest/diary pipeline (`QuestRegistrations`/`DiaryRegistrations`)
is the reuse reference; no quest state is mutated. Out of scope: a second
effect family in the same interval (state_writes, tribes/person-parameter
policy stays ordered-second), party-path work (Kotar-only, zero in
placed), trade-panel rework beyond reuse, corpus recounts beyond the
single anchor, all-Saves rescans, node-tag switch beyond the join,
operand/tag semantics beyond reuse, route-cause retries, panel
position-mapping retries, screen-join retries, save-menu hunt, whole VM,
debugger re-arm/single-step implementation beyond a single observation,
live patching, native actor activation/AI/follow/combat, live
pose/proximity, native close/audio/world parity beyond the applied join,
new slot/schema, trade/door/equipment/travel, parked campaign or
C100–C144 recertification beyond reuse. Bounded static RE plus bounded
headless/function-level observation with verified cleanup plus one
bounded product correction only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C144 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C144/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C144/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C144/closure.json`. Reporter inputs:
`reviews/archive/RE-C144/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C144-r1-to-RE-C145.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C144-r1-to-RE-C145.json`. ONE verified existing
@task C144 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1621. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1618–1620 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1620, then activates successor RE-C145 r1/G2/N3. New
review baseline 1620, interval 0/3, next 1621, review by 1624. C143
CLOSED PARTIAL finalr1 preserved; C142–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C144
current_revision: 1
final_revision: 1
original_baseline: 1617
review_baseline: 1620
counted: 3/10
N: 3
interval: 3/3
next: 1621
review_by: 1624
hard_ceiling: 10
preserved_iterations: [1618, 1619, 1620]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C144-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C144/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C144/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C144/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C144-r1-to-RE-C145.pre-transition.json
receipt: reviews/transitions/RE-C144-r1-to-RE-C145.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C144
reporter: one_verified_existing_@task_C144_reporter_before_1621
next_cycle:
  cycle_id: RE-C145
  type: placed deferred quest visibility — carry the single recorded deferred command to the placed-close consumer
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1620
  review_baseline: 1620
  latest_review: reviews/review-RE-C144-r1.md
state_next: RE-C145 r1/G2/N3 at 0/10, review baseline 1620, interval 0/3, next 1621/by 1624
unresolved_blocker: DLL short-stream end-of-stream decision still not named (teardown site 0x100017C0–0x10001819 found, ~2 s duration boundary measured three ways, byte figure demoted to proxy); state_writes/deferred/tribe-relation families recorded with no visible surface except the single deferred now carried as successor; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
