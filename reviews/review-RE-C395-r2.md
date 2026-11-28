# RE-C395 r2 final review — CLOSE PARTIAL; select current-area L3_2 dialogue integration

**Decision: `close_partial` → RE-C396 r1/G2/N3.** Keep C395 baseline2406 and final review baseline2408. Canonical partial starts/reports2407–2408 remain preserved (final interval2408,1/1; cycle2/10). No failed, interrupted or unfinished start remains. The eight unused ceiling starts do not transfer. `gameplay_target_met:true`, `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- `run_port_only_scene_switch` validates the exact T38 handoff before assigning the destination scene/Player, resolves current L3_2 heuristic approach context or clears it, and publishes the installed scene, Player, entry, callbacks and viewport through `PORT_INSTALL_OBSERVER` (`replay/input_play.py:4537-4599`).
- `tests/test_c395_destination_context.py` invokes the real production button under a mocked mainloop, observes L3_2 and `L3_2_e_L3_1 (24,154,7)`, steps the same installed Player, pans the current viewport without moving that Player, and calls the production placed-dialogue action. The action refuses because current L3_2 has no supported placed-session reader; `placed_view` stays `None` and the diagnostic names RL_5 (`replay/input_play.py:4834-4841`).
- `tests/test_c393_viewer_handoff.py` retains stale-T38-trigger refusal before installation and same-button valid retry. The recorded affected result is14 tests OK10.154s. This is PORT_ONLY consumer behavior, not native T38 parity.

## Why acceptance remains partial

- The required stale L3_1 seed/text/session-input injection was not exercised with exact pre/post scene, Player, page and committed-state equality. Stale T38 trigger refusal is a different predicate.
- The retained evidence does not contain the declared before/refusal/retry/arrival key sets, actual PID/argv/actions/streams or pre/post product/test/resource hash manifest required by the r2 plan. The consumer assertions are useful but do not replace that provenance.
- `person_count > 0` is not exact unrelated-population preservation. No native receiver, hit-test, `WD_LoadArea`, arrival or actor landing was observed.
- The current-area L3_2 page was not opened. The RL_5 pre-mutation refusal satisfies the allowed fallback for C395, but leaves the producer→caller→consumer dialogue integration open.
- Canonical report body hashes for2407/2408 are `20cdad5f...`/`67ced2b4...`; current finish-body files hash `7368045f...`/`ff1af885...`. Preserve canonical markers verbatim and record current file hashes separately.

## Operational assessment

C392–C395 repeatedly split exact-edge wiring, install observation and consumer proof across small tails. Do not authorize another helper-only, gate-only or snapshot-only cycle. The next outcome must join an actual current-area input producer to the production dialogue consumer and observe a page/reply, while retaining C395's installed movement/pan/refusal behavior. Optimization is UNMEASURED.

## RE-C396 executable outcome — current-area L3_2 placed dialogue

Use the installed L3_2 Player and packaged placement/dialogue already reached by C395. Bind one source-backed current-area session-input bundle; never borrow RL_5 variables/items or invent a save. Then drive the actual production widget from movement/approach to one authored page and reply/effect.

1. **2409 — bind the actual L3_2 input producer.** Pin the placed person, dialogue member, initial page and every required Hero/session input to an existing admitted save or supported project payload. Prove the bundle belongs to L3_2/current actor identity. If no supported producer exists, record the decisive refutation and request early review; do not synthesize state or fall back to RL_5.
2. **2410 — implement the current-area caller and atomic publication.** Parameterize the existing placed-session path by validated current scene/input bundle while preserving the RL_5 path. Reject stale scene/seed/text/session identity before teleport, page publication or committed mutation. Reuse `PlacedSession`, `placed_view_at_player_pixels`, `configured_area_save_inputs`/session patterns and the existing production widget; no second travel or dialogue driver.
3. **2411 — actual production-widget acceptance.** In a distinct background-safe mocked-mainloop child, invoke exact T38, retain stale refusal/valid retry, move/pan the installed Player, approach the pinned person, open the authored L3_2 page and execute one reply/effect. Inject stale and missing-input faults; prove pre-mutation refusal, exact preservation and same-action valid retry. Retain declared before/refusal/retry/arrival snapshots, PID/argv/actions/streams and pre/post source/resource hashes. Gate before root/Toplevel creation and every pump/wait.
4. **Review by2411.** Close COMPLETED only for the source-backed current-area page/reply through the production widget and stale/missing-input no-mutation proof. Otherwise close PARTIAL at the first missing predicate.

No native game/DXWnd/Procmon launch, UAC wait, foreground activation, physical pointer, new save schema, generalized travel, native parity, P55/Vega/Konal, quest/Diary installation, commerce, combat or speculative optimization. User assistance is not required. A future native T38 attempt remains separate and needs explicit operator confirmation of any actual trusted-tool UAC prompt.

## Default handoff and reporting

Keep `Iteration: 2408`, mode, STOP, ownership, role mappings, canonical starts/reports2407–2408 and searchable STATE history. Record **RE-C395 final r2 CLOSED PARTIAL at2/10 (PORT_ONLY)**: installed L3_2 Player movement/pan and RL_5-pinned dialogue refusal are accepted; stale-context injection, complete declared provenance, exact population preservation, an actual L3_2 page and every native T38 predicate remain incomplete.

Verify `reviews/transitions/RE-C395-to-RE-C396.json`, align STATE/NEXT, then `activate`. Dispatch and acknowledge one C395 reporter using `reviews/archive/RE-C395/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2409. Sole NEXT after verified transition and acknowledged reporting: **RE-C396 r1/G2/N3 — next2409, review by2411: bind a source-backed current-area L3_2 session-input producer and carry the installed Player through production movement/approach to one authored page/reply, with stale/missing-input pre-mutation refusal and complete consumer provenance (PORT_ONLY).**

Assignment context: HEAD `aba0f4a89c`; evidence validator0 failures over2737 files as supplied, not rerun. Evidence2407/2408, current source/tests, active plan/reports and immutable finish bodies were inspected. This review ran no test, build, game, debugger, input or capture.
