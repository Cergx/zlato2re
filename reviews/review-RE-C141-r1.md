# RE-C141 r1 review — placed audio reached the backend but never the view or the ear; revise

Decision: `revise_approach`; `cycle_id` `RE-C141`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All three
canonical starts/reports 1607–1609 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1606,
review baseline 1606, counted 3/10 (interval 3/3). Seven ceiling starts
remain. No close.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1607 `a14cea1d...` start
`2026-11-03T18:11:45.920345+00:00` COMPLETED; 1608 `acc903ce...` start
`2026-11-03T18:43:26.826676+00:00` COMPLETED; 1609 `c14b0f9d...` start
`2026-11-03T19:12:31.831525+00:00` COMPLETED — all three body hashes
recomputed from the REPORTS text here and matched (exact bytes, no trailing
newline). `review` pending on this cycle only, `reporting:null`,
`active_cycle` RE-C141; no other pending gates. Evidence
`evidence/product-iteration-1607/1608/1609.json` exist and agree with their
REPORTS bodies. Selectively verified in code (read-only):
`play_placed_audio(view, player)` plays every `audio_commands` reference
through the player (`replay/placed_dialogue.py` lines 29–44);
`play_view_audio(view)` reports started/failed/no-backend honestly
(`replay/input_play.py` lines 6044–6074); the viewer stores
`state['audio_backend']`, constructs it from `sounds.pak` (lines 799–810),
closes it at exit (lines 5145–5146), and calls `play_view_audio` on open
(line 4454), on reply-close (line 4549) and on the plain page path (line
4555). Suites `788 -> 789 -> 789` and floors `20 -> 21 -> 21` are reported,
not rerun here; `--slice` unchanged and evaluator splits unchanged per all
three REPORTS bodies. Cycle file touches are port + tests + evidence +
REPORTS per REPORTS bodies. The 1609 boundary note (probe `_dare_probe.ogg`
written under `runtime/disposable/base`, not `work`, deleted in the same
run) is confirmed absent from the tree by filename search; the two
`runs/dplay-audio/*/` residue directories belong to 1608's reported worker
runs, not to the probe. Working-tree modifications outside this cycle
preserved untouched. Reviewer writes only this review, the archive copies,
and the revision receipts below.

## What the r1 interval actually did (versus the r1 plan)

1. 1607 wired the missing consumer: the placed route recorded `D_PlaySound`
references and dropped them (Kotar-only playback). `play_placed_audio`
plays every recorded reference through the same `DareAudioBackend`; the
viewer keeps `state['audio_backend']` and calls `play_view_audio` on open
and on reply with a stated status suffix. Anchor `l10_2_1` (269,34) page
14529 records exactly `Canceler\vy_po_delu.ogg`; the recorder receives it
once and a view without audio asks the player for nothing. Corpus: 35
pages and 34 replies record audio (69 in total). Suite 789 OK, floor
20 → 21. Honest limit stated in the body: the test proves the reference
reaches the backend, not that the device played it.
2. 1608 proved the reference does NOT play here and corrected the
unwitnessable claim: a real attempt through the backend starts the worker
(`STARTED_PORT_ONLY_DARE_STREAM`, pid 15368, 21666 bytes) and the worker
exits returncode 1 with `DARE stream cursor became invalid`. The 1607
suffix `(N voice line(s) playing)` was withdrawn as unwitnessable; the
status now reports `(N voice line(s) started on the DARE worker; result
not yet known)` and, for a finished failed worker, `(N voice line(s)
started; M worker(s) failed: …)` with the worker's own message. All
three suffixes are pinned. Suite 789 OK. Deliberately not fixed: the
DARE stream failure itself.
3. 1609 diagnosed the failure with two controls and refused the false
relaxation. Backend layout (`runs/dplay-audio/<uuid>/resource.ogg`,
absolute path, cwd = game dir): valid token via `StreamCreateFile`,
`StreamPlay` starts, cursor mode 0 = **-1** → the fatal message.
Same OGG inside the game directory: token 1610612737 (0x60000001),
`StreamPlay` = 1, cursor **mode 0 = 0, mode 1 = -1, mode 2 = 0**,
unchanged after 800 ms. Interpretation: the stream starts in both
layouts but reports no progress, so neither a token nor a successful
`StreamPlay` proves a line was heard. NOT done, deliberately: relaxing
the worker criterion to "exited 0". No product change; the status still
reports started/failed honestly. Boundary stated plainly: control B
needed the resource inside the game directory and
`runtime_base` resolves to `base`, not `work`, so a probe copy
`_dare_probe.ogg` was written there and deleted in the same run —
0 files remain, no configuration changed, not repeated.
4. Acceptance check. Item 1 NOT MET as written: the plan required ONE
recorded placed audio command carried through the placed-dialogue viewer
path (`placed_dialogue_view`/`open_placed_dialogue` plus the reply-close
view) and played/named through the backend and consumer. What landed is
the consumer half: the playback call plus the honest viewer status on
every path. What is missing is the view half — neither
`placed_dialogue_view` nor the reply-close `placed_close` view carries
`audio_commands` (`replay/placed_dialogue.py` lines 87–142, 204–228:
`view_effects` returns trade/item/party only; the close view likewise),
so the verification exercised the consumer against the raw evaluator page
(`placed_dialogue_page`), never against the actual viewer view the
acceptance names. And playback itself is measured unheard (1608 failure +
1609 no-progress controls). Item 2 MET: only the bounded join moved with
observing regressions; the C104–C140 joins are not recertified here.

## Corrections and operational assessment

- Real root-shape finding, decided by measurement not force: (a) the DARE
stream starts but reports no progress in this configuration (two layouts,
token + `StreamPlay` + cursor modes measured), so the worker's
cursor-advance criterion cannot pass and no token/`StreamPlay` success may
stand in for a heard line; (b) the viewer's view drops the reference
before the new consumer, so no status line — honest or not — can fires on
a real placed page yet.
- Self-caught pin discipline held twice: the 1607 `playing` suffix was
withdrawn in 1608 as a claim the code cannot make, and the 1609 easy
relaxation ("exited 0 means played") was explicitly refused.
- No fragmentation: consumer → honest status → stream diagnosis is one
dependent chain on the same audio path. The arithmetic/session/census/
admission arms and the Zemfira/Alfey routes did not drift.
- Control discipline held: bounded headless/function-level observation
with verified cleanup plus bounded product corrections; one stated
boundary violation (probe written to `base`, removed same-run, not
repeated), no game launch, input injection, debugger,
authoritative/legacy writes. Captured/admitted/PORT_ONLY labels
unchanged: calculated PORT_ONLY playback attempt; the native DARE stream
progression stays unmodelled and the status says started/failed, never
played. Two `runs/dplay-audio/*/` worker directories are 1608's reported
external effect, not residue to clean.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice joins the recorded reference to the actual view and faces the
audibility gap. Optional user actions cannot block it.

## Why revise rather than close or extend

The planned target — one recorded audio command through the viewer view
and heard/named via the backend — is half-met on a different surface:
the consumer exists and is honest, but the view it consumes from carries
no audio, and the backend is measured not to progress the stream here.
Closing PARTIAL now would pay the full close overhead (archives/
transition/reporter) while the same outcome's view half and the
audibility decision are both still open and both in-plan; the three
starts are one dependent chain, not three spent directions. Extending
the budget without changing the target would re-aim at the same
already-half-joined surface without naming the view gap the interval
itself exposed. The residual needs the same outcome with a corrected
approach: carry `audio_commands` through `view_effects` into both viewer
views (initial page and reply-close), verify against the actual view
(not the raw page), and then resolve audibility honestly — either a
heard line under a grounded success criterion, or a stated anchor-scoped
reason the placed audio stays started-but-unheard in this configuration
with the exact criterion gap named. Decision: revise in-cycle at 3/10
with six ceiling starts remaining, and reselect below.

## Next slice (RE-C141 r2)

RE-C141 r2/G6/N2, original baseline 1606, review baseline 1606, counted
3/10, new interval 0/2, next 1610, review by 1612 (then 5/10), hard
ceiling 10. The consumer half stands (playback call, honest
started/failed/no-backend suffixes, three pins, suite 789, floor 21).
Next slice: carry `audio_commands` through `view_effects` so both viewer
views (`placed_dialogue_view` on the initial page and the reply-close
`placed_close` view) expose the recorded references, and verify the
consumer against the ACTUAL VIEW — anchor to be measured in-cycle (the
1607 `l10_2_1` anchor stays the first candidate), evaluator splits and
the `--slice` (10082/[10086, 568]) intact. Then face audibility on the
same outcome: either a heard line under the DLL's own grounded success
criterion, or the exact anchor-scoped reason the placed audio stays
started-but-unheard in this configuration — which success signal was
demanded, what the DLL returned for it, and why that signal cannot mean
"heard" here. Ordered alternative, not co-target: carry the traded item
through the recorded trade-panel request (needs native trade semantics —
the larger subsystem, so it stays second). Out of scope: a second effect
family in the same interval, party-path work (Kotar-only, zero in
placed), trade-panel rework beyond reuse, corpus recounts beyond the
split pins, all-Saves rescans, node-tag switch beyond the join,
operand/tag-21/6/8/13/14/15/16/17/18/id-0/party-name/parameter/clock
semantics beyond reuse, route-cause retries, panel position-mapping
retries, screen-join retries, save-menu hunt, whole VM, debugger
re-arm/single-step beyond a single observation, live patching, native
actor activation/AI/follow/combat, live pose/proximity, native
close/audio/world parity beyond the applied join, new slot/schema,
trade/door/equipment/travel, parked campaign or C100–C140 recertification
beyond reuse. Bounded headless/function-level observation with verified
cleanup plus bounded product corrections only; runtime copies only under
`runtime/disposable/work`, never `base`; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C140 joins are not recertified here.

## Handoff

Superseded r1 plan BEFORE this revision:
`reviews/archive/RE-C141/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit: `reviews/archive/RE-C141/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C141/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C141-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C141-r1-to-r2.json`. No reporter for
this in-cycle revision. Default verifies authentic completed bridge/actual
agent_id and verify-revision; preserves 1607–1609 canonical bodies
(COMPLETED x3), Iteration1411/history/lessons and all accounting; aligns
sole STATE/NEXT at 1609 (RE-C141 r2/G6/N2 at 3/10: 1607 placed consumer
join with honest-limit statement, suite 789 OK, floor 21; 1608 real
attempt measured failed with unwitnessable suffix withdrawn, suite 789
OK; 1609 two-layout no-progress diagnosis with false relaxation refused;
view half open plus audibility unproven; successor r2/G6/N2 view-carry
plus grounded audibility verdict, review baseline 1606, interval 0/2,
next 1610/by 1612); then revises to r2. No REPORTS reset, no cycle
activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: revise_approach
cycle_id: RE-C141
current_revision: 1
next_revision: 2
original_baseline: 1606
review_baseline: 1606
counted: 3/10
review_budget_N: 2
interval: 0/2
next: 1610
review_by: 1612
hard_ceiling: 10
preserved_iterations: [1607, 1608, 1609]
acceptance_met: false
cycle_closed: false
cycle_remains_open: true
project_complete: false
review_path: reviews/review-RE-C141-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C141/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C141/iteration-reports-before-r2.md}
  - {kind: closure, path: reviews/archive/RE-C141/revision1-closure.json, cycle_closed: false}
recovery: reviews/transitions/RE-C141-r1-to-r2.pre-revision.json
receipt: reviews/transitions/RE-C141-r1-to-r2.json
receipt_kind: in_cycle_plan_revision
closed_cycle: null
reporter: none
state_next: RE-C141 r2/G6/N2 at 3/10, review baseline 1606, interval 0/2, next 1610/by 1612
unresolved_blocker: viewer view carries no audio_commands (view_effects drops them; test used raw page) and DARE stream reports no progress in either layout (token/streamplay prove nothing; heard line unverified)
user_only_blocker: null
```
