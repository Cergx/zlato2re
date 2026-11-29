# RE-C404 r1 review — close PARTIAL; finish the P333 snapshot and bound-control consumer

**CLOSED PARTIAL (PORT_ONLY).** Baseline/review baseline2434; r1 N=2. Two canonical partial starts/reports2435–2436 count (2/10), final interval2/2. No failed, interrupted or unfinished starts. The eight unused ceiling starts do not transfer.

## What plays now

The production L3_3 reply selector now uses `L3_1`, matching the open selector (`replay/input_play.py:5043–5053,5182–5193`). In the earned mocked-mainloop Tk route, page1283/reply10721 reaches page544 and commits `shantazhist_povtor=3.0`; re-open page4648/reply4649 closes with exactly one `set-tribes-relation`. The focused test joins declared `current_owner`, `script_owners`, `quest_requests`, Diary and Hero item-count values before open and after reply4649, and retains committed `podstrekatel_povtor=3.0` (`tests/test_c395_destination_context.py:212–249`). `runs/iteration2436-c404/manifest.json` retains PID/argv/action labels and product/test hashes. This remains calculated-port behavior under mocked mainloop, not physical-input, graphical or native parity.

Recorded verification: C395 1 OK32.217s, validator0, commits `c3c9734966`, `2511042454`. No tests or validator were rerun in review.

## First unmet predicate

**One exact L3_1 save/session snapshot is not retained and reused.** Open calls `configured_area_save_inputs` and `configured_session_inputs` afresh (`replay/input_play.py:5096–5105`); every reply resolves and reads them again (`5182–5193`). No snapshot identity is stored with the placed view or recorded in the manifest. Equal owner/ledger/request/Diary/item fields therefore do not establish that the open and replies consumed one pinned byte/session snapshot, nor that a selector/source change after open cannot alter continuation.

## Remaining acceptance gaps

- The test calls observer-supplied `approach`, `placed` and `reply` callbacks directly (`tests/test_c395_destination_context.py:212,225,229,231,238`). It invokes the travel button, not the bound approach control or production P/digit event path (`replay/input_play.py:5330–5384,8947–8955`).
- The walk assertion records only aggregate `status/steps/end` (`tests/test_c395_destination_context.py:212–217`). It does not observe the exact live Player/start or every one-lattice step, force a mid-path blocked step, or prove pre-step rollback and same-command retry. Current failure handling restores the whole path start (`replay/input_play.py:4849–4857`).
- Root/title/status, old onward-action retirement, callback exceptions and destroyed-root teardown are not asserted. The manifest has no save snapshot identity, per-step/fault/retry trace or those UI/lifecycle joins.

Close at the earned input-alignment/state-continuity milestone. C405 changes the acceptance surface: pin one input snapshot, invoke the real bound controls, and observe atomic movement refusal/retry plus the full consumer/lifecycle artifact. It does not reopen C400/C401/C402 proof tails or claim native parity. Optimization UNMEASURED; no user action. G2/G4 remain PARTIAL; `project_complete:false`.

## Successor and default handoff

RE-C405 r1/G2/N3: baseline/review baseline2436; next2437; review by2439. Default verifies the specialist receipt/result, verifies `reviews/transitions/RE-C404-to-RE-C405.json`, aligns STATE/NEXT, activates C405, then dispatches and acknowledges one C404 reporter before begin2437. Preserve both immutable partial finish bodies and starts2435–2436. Sole Current NEXT after reporting: **RE-C405 r1/G2/N3 (baseline/review baseline2436; next2437, review by2439): pin one L3_1 P333 input snapshot and drive actual bound approach/P/digit controls with per-step rollback/retry and complete state/UI/teardown joins. PORT_ONLY.**
