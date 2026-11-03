# RE-C143 r1 review — the -1 reads named; the early slot-clear stays open; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C143`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All three canonical
starts/reports 1615–1617 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1614,
final review baseline 1617, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256 values from the active file (1615 `443a20d7...`, 1616
`94e4cbb9...`, 1617 `b87a8a51...`); bodies match the run reports and the
evidence JSONs `evidence/product-iteration-1615/1616/1617.json`.
Selectively verified in code (read-only): worker game-dir copies
(`replay/dare_audio.py` lines 152–160) with the location measurement in
its comment; the finished-vs-aborted separation (`_collect_worker`
removes the run dir; the PowerShell text throws `DARE stream ended
before reporting any position` when the slot clears before any position
and sets `ended` only after a reported position, lines 230–254);
consumer statuses (`replay/input_play.py` lines 6074–6095: finished /
aborted-with-phrase / started, abort matched against the four measured
phrases). Suite 790 OK, `--slice` unchanged, splits unchanged (entry 352
zero refusals; reply 268/338/0-refusal/1-no-page) per all three reports.
Working-tree modifications outside this cycle preserved untouched.
Reviewer writes only this review, the archive copies,
closure/reporter-inputs, the transition receipts, the successor plan
plus fresh REPORTS header, and the prepend-only GLOBAL/USER entries
below.

## What the r1 interval actually did (versus the r1 plan)

1. 1615 answered HALF the planned question with two findings. Static:
`dare.dll` export `_DARE_StreamGetFilePosition@8` (RVA 0x72B0) indexes a
stream table at `0x1002F030` and, when the slot dword is 0, writes
`[0x10161078] = 5` and returns -1 — so -1 is an EMPTY SLOT
(ended/freed), not a bad token. Measured: DARE only streams a file
living inside the game directory (`runs/` gives `StreamCreateFile` 0;
`work/game` gives token 1610612737, `play=1`, `pos=176400` at 400 ms),
so the backend now copies each resource to
`work/game/_dare_play_<uuid>` and removes it with the worker; the stale
`runs/dplay-audio` root is gone. `togda_izvinite.ogg` now rc 0 with
`position_after:176400`; short resources fail honestly (`ended before
reporting any position`, 3/3 on three named). Self-inflicted false
success recorded and corrected (per-call baseline). Suite 790 OK,
splits/`--slice` intact.
2. 1616 re-measured the corpus THROUGH the fixed backend, each call with
its own baseline: 68 references, 61 play / 7 abort, the same seven
files and the same boundary as 1613 (shortest playing still 102018
samples). Conclusion earned: the location defect caused spurious worker
failures for playable resources, nothing more. No product change.
3. 1617 joined the criterion to the consumer: `play_view_audio` reports
finished (rc 0 + `"ended":true`), aborted (measured phrase only, not
the CLIXML dump), or started. Fixture updated to the measured message;
finished pinned synthetically. Suite 790 OK, splits/`--slice` intact.
4. Acceptance check. Item 1 HALF-MET: what -1 MEANS at the DLL level is
named with exact site/condition (empty slot, error 5). What was NOT
delivered: the plan asked for the condition behind the ABORT — which
call/site CLEARS the slot early for short streams, what threshold or
check it applies. That mechanism is still open; the honest limit is
stated in the assignment (1615 named the -1 semantics, not why DARE
ends those streams early). No anchor-scoped reason for static
inconclusiveness was recorded either (the static work SUCCEEDED at its
half — it found the -1 site). Item 2 MET: only the bounded join moved
(the fork is location + finished/aborted statuses), with the extended
placed-audio test as observing regression; C104–C142 joins not
recertified here.

## Corrections and operational assessment

- The -1 semantics are a genuine named read, not a rewording of the
empirical bound: empty-slot + error 5 at a pinned export/RVA/site.
- The location defect is real (creation 0 vs 1610612737 on identical
bytes) and the fix is correctly bounded (writable `work` tree only,
removed with the worker, no `_dare_play_*` leftovers, `base`
untouched).
- No fragmentation: name (1615) → re-measure through the fix (1616) →
consumer join (1617) is one dependent chain on the same audio path.
Arithmetic/session/census/admission arms and Zemfira/Alfey routes did
not drift. 1616's corpus sweep is a control through the fixed backend,
not a second effect family.
- Control/boundary discipline held: bounded headless observation with
verified same-run cleanup; `work` only, never `base`; no game launch,
input injection, debugger, authoritative/legacy writes. The 1615
self-error was caught by re-run with a per-call baseline, not hidden.
- Pin discipline held: finished requires a reported position first;
abort is phrase-only; the count stays advisory; every reference still
attempted.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the
residual that matters is a narrow static question with a decisive test
(find the slot-clearing site). Optional help cannot block it.

## Why close partial rather than extend or revise

The r1 target named the DLL condition behind the abort. Half arrived:
the -1 read site is named with bytes. The other half — the early
slot-clear for short streams — did not: seven resources still abort,
no line is claimed audible, and the empirical 73996/102018 bound still
stands as a measurement rather than a mechanism. Extending spends
ceiling starts re-averaging the same 68-row split or rewording the
finished/aborted statuses, which 1616–1617 already pinned. Revising
keeps the same outcome while trading the successor choice for more
words. The interval spent its N=3 budget honestly at 3/10 with a
deliverable worth keeping (named -1 + fixed backend + measured split
unchanged + consumer statuses), so: close PARTIAL at 3/10 with seven
ceiling starts intentionally unused, carry the mechanism question as
the narrow successor below, and keep the broader families ordered
second.

## Next slice (RE-C144 r1)

RE-C144 r1/G6/N3, baseline 1617, review baseline 1617, interval 0/3,
next 1618, review by 1621 (then 3/10), hard ceiling 10. Finish the
audio mechanism the r1 plan left open: find where `dare.dll` CLEARS
the stream slot early for short streams (the code that zeroes the slot
the -1 read observes) and name the actual condition — which call/site,
what threshold or check (duration, decoded sample count, or internal
buffer count). Decisive static test: the candidate clearer must sit on
the path from `StreamPlay` to the slot write and must separate the
seven aborting resources from the shortest playing one (102018
samples). Ordered alternative, not co-target: the recorded-but-
unmodelled families (`state_writes` 463, `deferred_commands` 1,
set-tribes-relation), which change no visible surface. Out of scope: a
second effect family in the same interval, party-path work (Kotar-only,
zero in placed), trade-panel rework beyond reuse, corpus recounts
beyond the clearer pins, all-Saves rescans, node-tag switch beyond the
join, operand/tag semantics beyond reuse, route-cause retries, panel
position-mapping retries, screen-join retries, save-menu hunt, whole
VM, debugger re-arm/single-step implementation beyond a single
observation, live patching, native actor activation/AI/follow/combat,
live pose/proximity, native close/audio/world parity beyond the
applied join, new slot/schema, trade/door/equipment/travel, parked
campaign or C100–C143 recertification beyond reuse. Bounded static RE
plus bounded headless/function-level observation with verified cleanup
plus one bounded product correction only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy
writes; run outputs under `project_root/runs/`. Only operator clears
STOP. The C104–C143 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C143/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C143/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C143/closure.json`. Reporter inputs:
`reviews/archive/RE-C143/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C143-r1-to-RE-C144.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C143-r1-to-RE-C144.json`. ONE verified existing
@task C143 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1618. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1615–1617 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole
STATE/NEXT at 1617, then activates successor RE-C144 r1/G6/N3. New
review baseline 1617, interval 0/3, next 1618, review by 1621. C142
CLOSED COMPLETED finalr1 preserved; C141–C102 verdicts unchanged (see
entries below). Reviewer does not edit STATE/status/RESULTS_RU/product/
evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C143
current_revision: 1
final_revision: 1
original_baseline: 1614
review_baseline: 1617
counted: 3/10
N: 3
interval: 3/3
next: 1618
review_by: 1621
hard_ceiling: 10
preserved_iterations: [1615, 1616, 1617]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C143-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C143/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C143/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C143/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C143-r1-to-RE-C144.pre-transition.json
receipt: reviews/transitions/RE-C143-r1-to-RE-C144.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C143
reporter: one_verified_existing_@task_C143_reporter_before_1618
next_cycle:
  cycle_id: RE-C144
  type: DARE short-stream slot-clear — find the code that ends short streams early
  global_milestone: G6
  N: 3
  revision: 1
  baseline_iteration: 1617
  review_baseline: 1617
  latest_review: reviews/review-RE-C143-r1.md
state_next: RE-C144 r1/G6/N3 at 0/10, review baseline 1617, interval 0/3, next 1618/by 1621
unresolved_blocker: DLL slot-clear condition for short streams not recovered (empirical bound 73996/102018 samples stands); state_writes/deferred_commands/tribe-relation families recorded with no visible surface; reply/dismiss Tk steps function-level only; native session/save/world parity stays open
user_only_blocker: null
```
