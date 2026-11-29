# RE-C405 r2 review — CLOSED PARTIAL; select shared configured-source admission

**CLOSED PARTIAL (PORT_ONLY).** Baseline2436; r1 N=3 covered2437–2439 and r2 N=2 covered2440–2441. Five canonical partial starts/reports count (5/10), final interval2/2. No failed, interrupted or unfinished starts. The five unused ceiling starts do not transfer. `acceptance_met:false`; `project_complete:false`.

## What plays now

`configured_source_snapshot` resolves the unique L3_1 save, reads its bytes once and returns rows, counts, session inputs, `file_name` and payload SHA-256 (`replay/dialogue_entry.py:685–718`). Production L3_3 first open caches that object and every reply reuses its rows/counts/session (`replay/input_play.py:5100–5112,5203–5208`). In the earned mocked-mainloop Tk caller, the bound approach control and initial bound P/digit events reach page1283, reply10721→544 and the close committing `shantazhist_povtor=3.0`; a direct observer callback then reopens page4648 and the bound digit event chooses reply4649. The close records exactly one `set-tribes-relation`; p344 `podstrekatel_povtor=3.0` remains. Title/status and destroyed-root checks pass, and `runs/iteration2441-c405/manifest.json` is fresh (`tests/test_c395_destination_context.py:237–358`).

Recorded checks, not rerun: C395 1 OK29.989s/29.826s for2440/2441; assignment records commits `4a21318737`, `a113815916`. This remains calculated PORT_ONLY behavior under mocked mainloop, not physical input, native/captured/admitted or graphical parity. Optimization UNMEASURED; no user action.

## First unmet predicate

**A post-mutation blocked step restoring its immediate pre-step position is neither implemented nor proven.** Production still assigns the whole route `start` on failure (`replay/input_play.py:4851–4859`). The test's `failing_step` returns `False` before calling the real step on the first path step (`tests/test_c395_destination_context.py:239–249`). No mutation occurs, the live blocked predicate is short-circuited, and first-step pre-position equals route start. The assertion therefore cannot distinguish correct pre-step rollback from the existing route-start rollback. Finish2441/evidence2441 overstate this predicate.

## Remaining acceptance gaps and corrections

- P333 re-open calls observer-supplied `controls['placed']()` directly (`tests/test_c395_destination_context.py:282–284`), not the bound P event. Bound controls alone do not execute the full accepted chain.
- The continuity assertion is vacuous. `current_owner`, `script_owners`, `quest_requests`, `calculated_diary`, `calculated_diary_rows` and `hero_item_counts` are absent from this state; `.get(key)` returns `None`, serialized as the string `"null"` (`tests/test_c395_destination_context.py:259–265,295–298`). The manifest's six continuity values are all `"null"`. No owner/ledger/request/Diary/item continuity is established.
- Missing/ambiguous L3_1 admission, RL_5 substitution and post-open source-change behavior are not exercised. The test checks the payload digest once after first open and object identity only after the final reply; it retains no separate derived snapshot identity or per-page identity joins.
- The manifest lacks live Player identity, per-step deltas/blocked results, page/reply keys, meaningful fault/retry records, onward-action retirement, callback-exception census, destroyed-root record, resource hashes and the new `dialogue_entry.py` hash. Its `actions` are labels, not observed action IDs. No explicit Tk callback-exception capture exists.
- Only the single C395 caller result is recorded; the directly affected movement/dialogue checks requested by the plan are not evidenced. A full suite was not required and its absence is not itself a gap.

## Decision and distinct successor

Close at the earned one-source L3_3 cache and bound first-open/digit milestone. The P333 movement/control/artifact tail remains parked; do not rename it as a successor cycle.

RE-C406 r1/G2/N3 targets a different consumer: ordinary `PlacedSession` still calls `configured_area_save_inputs` and `placed_session_inputs` separately (`replay/placed_session.py:129–131`). Reuse the C405 producer to admit one configured payload per ordinary placed session, retain payload/derived identity, refuse missing/ambiguous input before publication, keep the admitted snapshot stable across open/reply/re-open, and verify through the real foreground-free placed terminal. Join actual existing state fields, distinguishing absent/`None` from source-backed empty values. No P333 rollback/control revival, native arm, graphical parity, schema expansion or general VM work.

## Default handoff

Verify the specialist bridge receipt/result, then `reviews/transitions/RE-C405-to-RE-C406.json` with `verify-transition`. Align factual STATE/NEXT, activate C406, and dispatch/acknowledge one C405 reporter from `reviews/archive/RE-C405/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2442. Keep `Iteration:2441`, mode/STOP/owner/roles, searchable STATE and all five immutable partial finish bodies. Record C405 final r2 CLOSED PARTIAL at5/10. Sole Current NEXT after reporting: **RE-C406 r1/G2/N3 (baseline/review baseline2441; next2442, review by2444): admit one configured source snapshot through ordinary PlacedSession and prove stable open/reply/re-open plus fail-closed source admission in the placed terminal. PORT_ONLY.**
