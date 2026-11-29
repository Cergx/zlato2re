# RE-C403 r1 review — close PARTIAL; drive P333 through bound controls and one L3_3 input binding

**CLOSED PARTIAL (PORT_ONLY).** Cycle baseline/review baseline2431; r1 N=3. Three canonical partial starts/reports2432–2434 count (3/10), final interval3/3. No failed, interrupted or unfinished starts. The seven unused ceiling starts do not transfer.

## What plays now

The retained production Tk test under mocked mainloop earns p344 `podstrekatel_povtor=3.0`, returns to L3_1 and reaches the movable L3_3 Player at `L3_3_e_L3_1 (157,38,5)`. After one observed entry step, its production approach callback records a positive P333 path and walks within reach. The same callback route opens `L3_1.P333_Shantagist1` page1283, chooses reply10721 to page544, closes with committed `shantazhist_povtor=3.0`, reopens page4648 and chooses reply4649. The close carries exactly one `set-tribes-relation`; committed p344 `3.0` remains (`tests/test_c395_destination_context.py:176–236`; `replay/input_play.py:4833–4867,5043–5053,5145–5246`). This is a useful calculated-port interaction, not native world/save mutation or graphical/native parity.

## First unmet predicate

**The P333 reply does not consume the same area-selected save/session inputs as the open.** `open_placed_here` selects `area_key='L3_1'` for L3_3 (`replay/input_play.py:5043–5105`), but `choose_placed_reply_by_number` selects `L3_1` only for L3_2 and otherwise uses `RL_5` (`replay/input_play.py:5182–5193`). Thus the tested L3_3 reply reopens from RL_5 rows/counts/session inputs. `configured_area_save_inputs` and `configured_session_inputs` independently select the unique save for the supplied area (`replay/dialogue_entry.py:659–717`). Expected pages happen to result, but the required same-session owner/ledger/request continuity is neither implemented nor asserted.

## Remaining acceptance gaps

- The test calls observer-supplied `approach`, `placed` and `reply` callbacks directly; it does not invoke the bound approach widget or Tk P/digit handlers (`tests/test_c395_destination_context.py:210–229`). This is production code, but not bound-control acceptance.
- It asserts only positive path status/count and endpoint distance. It does not join every step to the same Player/one-lattice delta, assert the exact live-entry start, or force a mid-path blocked step and verify full rollback/retry (`tests/test_c395_destination_context.py:202–215`; `replay/input_play.py:4849–4857`).
- No assertion joins root/title/status, onward-action retirement, declared owner/ledger/request fields, callback exceptions or destroyed-root teardown. No fresh C403 action/path/page/reply/state artifact was retained; `evidence/product-iteration-2434.json` contains prose and the single C395 result.

Close at the earned playable milestone rather than promote callback-only evidence to COMPLETED. C404 changes the method: bind one L3_1 input snapshot per P333 open and drive the actual production controls with complete consumer joins. It must not repeat the C400 matrix or C402 provenance tail. Iteration2434 records C395 1 OK/33.036s and commit `503424b886`; no checks rerun in review. Optimization UNMEASURED. Native T38/provider, native parity and prior proof tails remain parked.

## Successor and default handoff

RE-C404 r1/G2/N2 completes the bounded P333 consumer route. Baseline/review baseline2434; next2435; review by2436. First bind the L3_3 open/reply to one L3_1 rows/counts/session snapshot. Then invoke the real bound approach control and P/digit path in the same earned viewer, observe legal per-step movement plus a forced blocked-step rollback/retry, and retain a fresh artifact joining source identity, path, pages, replies, relation/state deltas, declared preserved fields, title/status, callback errors and teardown. No physical input, native launch, new pathfinder, schema expansion or broad fault matrix.

Default verifies the specialist bridge receipt/result and binds the run ID; verifies `reviews/transitions/RE-C403-to-RE-C404.json`, aligns STATE/NEXT and activates. Dispatch and acknowledge one C403 reporter using `reviews/archive/RE-C403/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before begin2435. Keep `Iteration: 2434`, mode/STOP/owner/roles, searchable STATE and all three immutable partial finish bodies. Record RE-C403 final r1 CLOSED PARTIAL at3/10, `acceptance_met:false`, `project_complete:false`. Sole Current NEXT after reporting: **RE-C404 r1/G2/N2 (baseline/review baseline2434; next2435, review by2436): bind one L3_1 P333 input snapshot and drive the earned L3_3 route through actual production controls with full movement/state/teardown joins. PORT_ONLY.**
