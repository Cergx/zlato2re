# RE-C412 r1 final review — CLOSED PARTIAL; select ordinary L3_3 terminal play

**Decision: `close_partial` → RE-C413 r1/G2/N3.** Keep C412 baseline/review baseline2451. The single canonical partial start/report2452 counts (early final interval1/3; cycle1/10). No failed, interrupted or unfinished start remains. `acceptance_met:false`; G2 and `project_complete:false`. The nine unused ceiling starts do not transfer. One C412 reporter is required after verified successor activation.

## Actual behavior and retained proof

- `configured_source_snapshot` now records one `configured_save_slots()` resolution, selected save metadata/file name, one payload SHA-256 and a canonical derived SHA-256 (`replay/dialogue_entry.py:685–753`). Ordinary `PlacedSession` deep-copies rows/counts/session and retains only the admission identity tuple (`replay/placed_session.py:129–149`); terminal `inspect` exposes that tuple (`replay/placed_terminal.py:777–835`).
- The recorded real no-area RL_5 child executes P284 page12841→12843, reply13192 close with `L93_Navy_Final=1.0`/`result=0.0`, then reopens12841. `source-resolutions.txt` contains one line `10`; `source-reads.txt` contains one payload SHA. Three retained identity tuples are equal. Missing and ambiguous children receive the same argv/stdin as the accepted child and fail before a page.
- Recorded check, not rerun: `python -m unittest tests.test_c409_terminal_acceptance` — 1 OK2.107s; assignment records commit `8f24216100`. The three manifest product/test hashes match the current files. This review ran no test, build, game, debugger, input or capture.

This remains calculated PORT_ONLY terminal behavior. No native actor admission, movement, timing, audio, RNG, captured/graphical parity or physical input was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**The post-admission source-change arm is vacuous and occurs after the accepted page has closed.** `source-change` only sets `ZLATO2RE_TEST_SOURCE_FAULT=missing` (`replay/placed_terminal.py:4617–4627`). It does not change the selected save, file, resolver result or injected snapshot, and no later command calls `configured_source_snapshot`; open/reply reuse the already copied rows/counts/session. The command runs after both replies have closed P284, not after accepted open. Equal identity metadata therefore cannot prove that a changed source is ignored by a live consumer.

The test compares only `source_snapshot` metadata. It never compares admitted rows/counts/session, and `inspect` does not emit those populations. The finish/evidence phrase “guarded source change after open leaves admitted identity unchanged” is withdrawn; the narrower fact is that an unused environment flag changed while cached metadata remained equal.

## Remaining acceptance gaps and corrections

- The manifest omits accepted stdout, refused/ambiguous PIDs and every return code, ambiguous stdout, source-read lines, actual committed/owner/script-owner/request/party/policy/Diary projections, source-change before/after state, stream hashes and complete product/resource hashes. It pins only three source/test files and omits `placed_session.py`.
- The three identities are post-close inspect, post-flag inspect and post-reopen inspect. They are not admission/open/reply/re-open phase joins. Page/reply keys remain hardcoded in the test rather than derived from emitted offers.
- Missing/ambiguous exact-stdin retry is retained, but the artifact does not join child identities/return codes or prove every declared publication field absent at refusal.
- Evidence2452 and the immutable finish body remain unchanged. Their “full identity” wording is authoritative only for save/file/payload/derived metadata; their “manifest joins identities, counts and streams” wording is withdrawn.

## Operational finding and successor

C407–C412 repeatedly split one source-consumer proof across six cycles. C412 earned useful identity instrumentation but no new gameplay, and another source-artifact revision would repeat that fragmentation. Close honestly and park the RL_5 source-change/state/artifact tail.

**RE-C413 r1/G2/N3** selects a distinct playable consumer: ordinary terminal movement from the exact L3_3 entry to P333, then authored dialogue close with one tribe relation. C411 already proves the mocked-mainloop Tk route; C406 proves direct terminal dialogue at the target. C413 joins those existing pieces through the real `--walk` terminal instead of reopening source proof.

1. **2453 — exact terminal admission.** Add only the packaged `l3_1/tg_exit_L3_3.scr/l3_3/L3_3_e_L3_1(157,38,5)` incoming context to ordinary terminal walk mode. Resolve the entry from the existing edge/entry readers, place the supported Player at its cell center, reject wrong area/entry/blocked footprint before mutation, and keep Restart page-free at that exact origin. Reuse the existing bounded cardinal planner; no new pathfinder or teleport.
2. **2454 — real ordinary consumer.** In a distinct `python -m replay.placed_terminal --walk` child, use `go`/`open` and emitted ordinals to reach P333 page1283, play10721→544→10725 close, reopen4648 and choose4649. Expose the existing close record through ordinary output/inspect so the child proves exactly one `set-tribes-relation`; do not invent a persistent tribe-state model. Retain actual argv/PID/commands/streams, walker start/end/steps, source identity and complete before/after declared state.
3. **2455 — reached defect only or early review.** Repair only a defect reached by that consumer and rerun directly affected terminal/movement/dialogue checks. Otherwise review early. Close completed only for exact-entry ordinary walking plus the authored P333 close/reopen/relation with expected state deltas and a fresh joined artifact; otherwise close partial at the first missing predicate.

Acceptance is PORT_ONLY only. Native parity, physical input, graphical/captured parity, new save schema, generalized travel, P55/Vega/Konal, quest/Diary installation, commerce, combat and speculative optimization remain outside scope. C407/C411/C412 proof tails stay parked. No user action.

## Default handoff and reporting

Keep `Iteration:2452`, mode, STOP, owner, roles, searchable STATE and the immutable finish body. Record **RE-C412 final r1 CLOSED PARTIAL at1/10 (PORT_ONLY)**: one resolution/one payload read and stable save/file/payload/derived metadata are retained; exact missing/ambiguous same-stdin refusal is retained. Withdraw post-open source-change isolation and complete manifest claims. First missing predicate: no selected-source/injected-snapshot substitution or consumer re-read occurs after accepted open.

Independently verify the specialist bridge receipt/result and bind its run ID. Run `python tools/re_workflow.py verify-transition --receipt reviews/transitions/RE-C412-to-RE-C413.json`, align factual STATE/NEXT without rewriting owner files, then `activate`. Dispatch and acknowledge one C412 reporter from `reviews/archive/RE-C412/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2453. Preserve start/report2452; the nine unused C412 ceiling starts do not transfer. Sole Current NEXT after reporting: **RE-C413 r1/G2/N3 (baseline/review baseline2452; next2453, review by2455): ordinary terminal walk from exact L3_3 entry to P333, authored close/reopen and one tribe relation with a fresh joined consumer artifact. PORT_ONLY.**
