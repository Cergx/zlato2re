# RE-C414 r1 final review — CLOSED PARTIAL; select production schema28 Journey integration

**Decision: `close_partial` → RE-C415 r1/G5/N3.** C414 baseline/review baseline2454; starts2455–2456 count (2/10; final interval2/3). Both canonical reports are `partial`; no failed, interrupted or unfinished start remains. `acceptance_met:false`; G5 and `project_complete:false`. The eight unused ceiling starts do not transfer. One C414 reporter is required after verified C415 activation.

## Actual behavior and retained proof

- `replay/placed_checkpoint.py:4499–4659` adds schema28 profile `calculated-placed-closed-l3-3-p333-v1`: exact `l3_3`/`(173,152)`/`L3_1`/seed12345 identity and `L3_3_e_L3_1(157,38,5)`, walker `(2010,1318)` from `(1890,346)`, original `l3_1/(194,64)` origin `(2208,576)`, committed `result=0.0/shantazhist_povtor=3.0`, empty owner/script/request populations, session/evaluation/resource pins, atomic write and strict document keys.
- The recorded producer travels, walks 91 steps, plays page1283→544→close, then ordinary `save` writes 2008-byte schema28. The retained checkpoint SHA-256 is `a542002569916e6dfc3c6240bc88bddc9387e62777b8ff7f22a6f5c899efb220`; current bytes match.
- Two distinct startup-resume children restore page-free at `(2010,1318)` with `checkpoint_identity.area_key=L3_1`, exact entry, committed map, empty owner/requests/script owners and unchanged checkpoint bytes. The fresh child deliberately opens page4648, selects emitted ordinal1/reply4649 and its retained stream contains one `set-tribes-relation` record.
- Recorded checks, not rerun: `tests.test_c414_l33_p333_checkpoint` 1 OK0.029s; `tests.test_c414_l33_p333_consumer` 1 OK8.491s. Assignment records commits `2c11771cda` and `cc84c3382a`. This review ran no test, build, game, debugger, input or capture.

This is calculated ordinary-terminal PORT_ONLY behavior. No native admission/movement/timing/audio/RNG, physical input, captured/graphical parity or measured optimization was observed. No user action.

## First unmet predicate

**The required held in-session Load never executes.** `tests/test_c414_l33_p333_consumer.py:38–41` starts a resumed child and sends `inspect/load/inspect`, but `replay/placed_terminal.py:4222–4229` omits `L33_P333_PROFILE` from the pre-dispatch allowlist and calls `walk_require_commander('load')`. The retained held stream contains `Refused: load requires the l10_1 commander within reach; nearest is L3_1.P333_Shantagist1; state unchanged.` and zero `Resumed committed:` records. The test does not assert success, does not alter live state before Load, and its `"page": null`/entry substring checks pass on the unchanged startup-resumed state. Therefore “held Load” is not proven; only two startup resumes are proven.

## Remaining acceptance gaps and corrections

- Restart is not exercised. The document stores an original origin, but no retained child proves page-free Restart at `(2208,576)` or file-byte preservation.
- Wrong identity/entry/source/owner/position documents, malformed JSON/schema/type cases, complete before/after live-state equality and valid retry are absent. Codec unit checks cover only wrong committed map, walker x and seed at encode time.
- “No duplicate progression” is not established. The consumer test uses substring checks (`:48–50`), not parsed emitted `Choices`, exact effect cardinality or a post-reply declared-state comparison. The retained fresh stream supports one relation for that single reply only; no repeated reply/reopen control exists.
- The manifest retains three PIDs, argv only for the producer, commands, stdout streams and checkpoint SHA-256. It omits return codes, stderr, held/fresh argv, complete structured state pairs, stream/resource hashes and product/test hashes. The `held` command label `inspect/load/inspect` conceals the recorded refusal.
- Evidence2455/2456 and both immutable finish bodies remain unchanged. Their “held/fresh restore” and “no-duplicate” wording is narrowed here. `present_identity.area_key=RL_5` is an existing presentation constant; the authoritative restored `checkpoint_identity.area_key` is `L3_1`.

## Operational finding and distinct successor

C414 produced useful new persistence behavior in two starts. Close at that behavior and park its broader refusal/provenance matrix; do not rename the matrix as another fixture-only cycle.

**RE-C415 r1/G5/N3** adds a new intended consumer: production Journey Save/Load/resume for the earned closed L3_3/P333 schema28 state.

1. **2457 — terminal prerequisite repair.** Add schema28 to the actual held-load dispatch, retain the stored origin for fresh Restart, and prove a held Load after deliberate live-state change plus page-free original-origin Restart. Keep only directly required wrong-document/valid-retry controls; C414's broader artifact tail stays parked.
2. **2458 — production Journey wiring.** Add the L3_3 profile/context to `replay/input_play.py` resume classification, startup restore, visible Save/Load dispatch and default checkpoint path. Reuse C385/C386 widget/rollback patterns; do not generalize the save model.
3. **2459 — actual graphical consumer.** Through real Tk controls, Save the earned closed state, mutate then held-Load, resume the same bytes in a distinct fresh process page-free at exact XY, and deliberately choose4649 once. Parse emitted choice/effect output and compare committed/owner/request/party/Diary/walker/origin state; retain argv/PID/return codes/streams/document/product/resource hashes.

Acceptance remains PORT_ONLY. No native/captured parity, OS pointer, generalized world save, persistent tribe-state model, open-page Save, new route planner, P55/Vega/Konal, quest/Diary installation, commerce, combat or optimization claim. No user action.

## Default handoff and reporting

Keep `Iteration:2456`, mode, STOP, owner, roles, searchable STATE, both immutable finish bodies and all C414 archives. Record **RE-C414 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY)**: strict schema28 codec, ordinary closed-boundary Save and two page-free startup resumes are retained; fresh deliberate4649 continuation is observed. First missing predicate: held in-session Load is refused before schema28 dispatch. Restart, malformed/wrong-document preservation/retry, exact no-duplicate state proof and complete provenance remain unmet.

Independently verify the specialist bridge receipt/result and bind its run ID. Run `python tools/re_workflow.py verify-transition --receipt reviews/transitions/RE-C414-to-RE-C415.json`, align factual STATE/NEXT without rewriting owner files, then `activate`. Dispatch and acknowledge one C414 reporter from `reviews/archive/RE-C414/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2457. Preserve starts/reports2455–2456; the eight unused C414 ceiling starts do not transfer. Sole Current NEXT after verified transition and acknowledged reporting: **RE-C415 r1/G5/N3 — next2457, review by2459: repair schema28 held-load dispatch, wire production Journey Save/Load/resume, and verify real held/fresh graphical continuation without duplicate publication. PORT_ONLY.**
