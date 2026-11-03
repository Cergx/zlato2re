<!-- re-reports {"cycle_id":"RE-C143","revision":1,"review_baseline":1614,"N":3} -->

# Active autonomous RE iteration reports

C143 r1/G6/N3 (DARE short-stream abort path -- name the DLL condition behind cursor -1), baseline 1614, review baseline 1614; counted 0/10, interval 0/3, next 1615/review by 1618, hard 10. r1 inputs of C142 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C142/task-plan-r1.md`, all three reports `reviews/archive/RE-C142/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C142/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C142-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1612 COMPLETED, 1613 COMPLETED, 1614 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C142 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1612 exonerated the failing file with the reference decoder — libsndfile decodes the anchor, headers do not separate it, trajectories decide, abort not anchor-unique, no product change; 1613 measured the split over the whole 68-reference placed corpus — 61 play at >=102018 samples/43279 bytes, 7 abort at <=73996/34303, no overlap; 1614 joined the 43279-byte floor to the consumer as advisory expectation with every reference still attempted — suite 790 OK, floor 22; seven ceiling starts unused).
Review: reviews/review-RE-C142-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C142/.
Recovery: `reviews/transitions/RE-C142-r1-to-RE-C143.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C142-r1-to-RE-C143.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1614 preserving 1612-1614/1411/history/lessons/all accounting, activates, then ONE verified existing @task C142 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1615. No reviewer activation/dispatch.
C141 CLOSED COMPLETED finalr2 at 5/10 preserved; C140 CLOSED COMPLETED finalr1 preserved; C139 CLOSED PARTIAL finalr1 preserved; C138 CLOSED COMPLETED finalr1 preserved; C137 CLOSED COMPLETED finalr1 preserved; C136 CLOSED COMPLETED finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr1 preserved; C113 CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL finalr1 preserved; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2 preserved; C109/C108/C107/C106/C105 PARTIAL preserved; C104 COMPLETED preserved; C103 PARTIAL preserved; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1615, "iteration_id": "Iteration1615", "cycle_id": "RE-C143", "started_utc": "2026-11-03T21:05:19.282143+00:00"} -->

<!-- re-report {"iteration": 1615, "iteration_id": "Iteration1615", "cycle_id": "RE-C143", "outcome": "completed", "body_sha256": "443a20d7e3769a9ac0738deacd320aedec90e89f528c50c172c2d8086dbb06aa"} -->
# Iteration1615 — RE-C143 r1 (the DLL condition named; the copy location fixed)

Intended: name the condition behind the cursor `-1`.

Actual, two findings:

**1. Static: what `-1` means.** `dare.dll` export `_DARE_StreamGetFilePosition@8` (RVA 0x72B0)
indexes a stream table at `0x1002F030` (`lea eax,[eax+eax*8]; shl eax,3`), and when the slot dword
is **0** it writes `[0x10161078] = 5` and returns `or eax,-1`. So `-1` is not "bad token": it is
**empty stream slot**, i.e. the stream has ended or been freed.

**2. Measured: the copy must live in the game directory.** Same bytes, same worker:
- in `runs/`: `StreamCreateFile` returns **0** — creation fails, whatever the cwd;
- in `runtime/disposable/work/game`: token **1610612737**, `play=1`, `pos=176400` at 400 ms.

So the backend now copies each resource into `runtime/disposable/work/game/_dare_play_<uuid>`
(the writable tree, never `base`) and removes it with the worker; the stale `runs/dplay-audio` root
is gone.

Consequences:
- `Canceler\togda_izvinite.ogg` now returns **rc 0** with `{"position_after":176400,"ended":false}`.
- the short resources still fail, but with an honest message: `DARE stream ended before reporting
  any position` — the worker now distinguishes a finished line (ended after a position) from an
  aborted one (ended before any).
- `Canceler\vy_po_delu.ogg`, `Ra_Town_Smith\a2.ogg`, `Piven\novosti_to_est.ogg` failed **3/3**
  repetitions from the new location.

My own measurement error, recorded rather than hidden: the first post-fix run appeared to give
rc 0 for the failing resource; the wait loop compared `len(b.results) < 1` against an accumulator
that already held the previous result, so it printed the **previous** file's result. Re-run with a
per-call baseline gave rc 1 three times.

Verification: suite **790 OK**, `--slice` unchanged, evaluator splits unchanged. One leftover
`_dare_play_*` directory from the interrupted run was removed; none remain.
<!-- /re-report -->

<!-- re-start {"iteration": 1616, "iteration_id": "Iteration1616", "cycle_id": "RE-C143", "started_utc": "2026-11-03T21:38:19.175565+00:00"} -->

<!-- re-report {"iteration": 1616, "iteration_id": "Iteration1616", "cycle_id": "RE-C143", "outcome": "completed", "body_sha256": "94e4cbb9ce96d32eb62b0bfd4789e5aa58c39da8d28f0d8ffdee2ebecb614c28"} -->
# Iteration1616 — RE-C143 r1 (the corpus re-measured through the fixed backend)

Intended: check whether 1615's location fix moved the corpus split.

Actual — it did not:
- 68 unique placed references played through `DareAudioBackend` (copies in `work/game`), each with a
  **per-call result baseline**, so the 1615 measurement bug is not repeated.
- **61 play / 7 abort**, the same seven files as 1613 and the same boundary: the shortest playing
  resource is still **102018** samples.
- every failure carries `DARE stream ended before reporting any position`; no success reports
  `ended:true`, because the poll ends on the stable-cursor rule before a line finishes.
- conclusion: the location defect caused **spurious worker failures for playable resources**; it did
  not change which resources DARE can play. That is what 1615 fixed, and 1616 shows the fix was
  exactly that and no more.

Artifacts: `runs/iteration1616-c143/remeasure.py`, `remeasure-results.json` (68 rows with
returncode, stdout and stderr tail). Boundary: only `work/game` was written, no `_dare_play_*`
directories remain, `base` untouched.

No product change.
<!-- /re-report -->

<!-- re-start {"iteration": 1617, "iteration_id": "Iteration1617", "cycle_id": "RE-C143", "started_utc": "2026-11-03T21:42:15.752498+00:00"} -->

<!-- re-report {"iteration": 1617, "iteration_id": "Iteration1617", "cycle_id": "RE-C143", "outcome": "completed", "body_sha256": "b87a8a5181fd53ce3de3596ca53272378e3f941df0a6e9db1ed6b480a1359143"} -->
# Iteration1617 — RE-C143 r1 (finished vs aborted, named)

Intended: use 1615's criterion on the consumer side.

Actual:
- `play_view_audio` now separates three outcomes instead of two:
  - **finished** — a worker result with returncode 0 and `"ended":true` in its JSON →
    `(N voice line(s) finished on the DARE worker)`;
  - **aborted** — a failing worker whose message matches one of the measured phrases
    (`DARE stream ended before reporting any position`, `DARE stream reported no position`,
    `DARE_StreamCreateFile failed`, `DARE stream cursor became invalid`) →
    `(N voice line(s) started; M worker(s) failed: <phrase>)`, with the phrase only, not the
    CLIXML dump;
  - **started** — still running, or nothing reported yet.
- the test fixture was updated from the retired message to the measured one; the finished case is
  pinned with a synthetic worker result.
- verification: suite **790 OK**, `--slice` unchanged, evaluator splits unchanged.

Interval 3/3: review due at this boundary.
<!-- /re-report -->
