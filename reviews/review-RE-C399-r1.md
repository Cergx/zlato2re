# RE-C399 r1 final review — CLOSE PARTIAL; consume the committed p344 write through ordinary re-entry

**Decision: `close_partial` → RE-C400 r1/G2/N3.** Keep C399 baseline2416 and final review baseline2418. Both canonical partial starts/reports2417–2418 remain preserved (final interval2417–2418,2/2; cycle2/10). No failed, interrupted or unfinished start remains. The eight unused ceiling starts do not transfer. `gameplay_target_met:true`; `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- `replay/input_play.py:4712-4755` now routes the exact installed `L3_2_e_L3_1 (24,154,7)` context through `l32_target_path_from_current`, starting at the live Player position. It follows `path[1:]` with `Player.step`, rechecks `player.blocked`, restores the original position on failure and refuses stale L3_2 context before the generic placement fallback. The same function is bound to the Run button and Return/R (`:5178`, `:8750`).
- The production open/reply path reaches p344 `L3_2.P344_Marvian_Podstrekatel`, publishes page16871, selects reply2803 and publishes `placed_close`. At `:5032-5045` it accepts only the exact write set `{'podstrekatel_povtor': 3.0}` and copies it into `state['committed_overrides']` before the close view/status publication. Initial `item=1.0` remains evaluator metadata, not an inventory delta.
- The ordinary re-open caller at `:4946-4953` still supplies freshly configured slot3 rows/session inputs without `state_overrides`. Search finds no reader of `committed_overrides` outside the reply commit and terminal serialization. The committed value is therefore stored but not yet consumed by the next current-area dialogue evaluation.
- Supplied focused results: current-position/unknown-target/blocked-start controls3 OK1.223s; distinct-child acceptance1 OK17.965s. The child manifest retains PID23184, argv, stdout/stderr and matching pre/post hashes for four product files, three tests and `levels.pak`; its inner suite reports5 tests OK17.091s. These results were not rerun in this review.
- The child launcher merely runs the three retained test modules. Its `actions` list is declared, not an event stream, and `tests/test_c398_fault_provenance.py` writes its event manifest to the old `runs/iteration2416-c398/` path. The final2418 manifest contains no before/refusal/retry/arrival snapshots or explicit parent→child relationship beyond the launcher's `Popen` call.

## Why acceptance remains partial

The named full fault/preservation matrix is absent. Only stale context-scene and missing area-input open are exercised. Wrong entry, wrong current Player position at the widget, wrong target, seed, text and session identity are not injected; helper-level current-position/unknown-target controls do not substitute for production refusal/retry evidence. Missing-input handling sets `placed_view=None`, so preservation of an already published page is not proven. Exact unrelated-population preservation is limited to the declared C398 snapshot keys.

The first absent consumer predicate after the successful bounded interaction is therefore complete refusal/retry/provenance acceptance. A second, newly exposed integration gap is that ordinary re-entry ignores the committed close write. C399 must not be described as completed dialogue-effect continuity or native T38 parity.

## Operational assessment

C392–C399 repeatedly fragmented exact-edge wiring, installation, producer, movement and proof. C399 finally joins a real production action, ordinary current-Player steps, authored page/reply and a committed close value; retain that result. Do not authorize another helper-only, gate-only or snapshot-only cycle. The next useful outcome must make the committed value affect an ordinary subsequent authored interaction, not merely add more assertions around the same close.

Native T38 provider `+0x08` invocation, controlled-Client identity, native receiver/hit-test/load/arrival/actor landing and native/captured/graphical parity remain unproven and parked. Optimization is UNMEASURED.

## RE-C400 executable outcome — committed p344 state consumed by ordinary re-entry

Use the retained C395/C396/C398/C399 exact context, current-area producer, movement and close commit. Do not reopen native static analysis, create a second dialogue driver or synthesize a successor page.

1. **2419 — bind the authored re-entry consumer.** Evaluate the exact packaged p344 member from its real slot3 inputs, then with only the source-written `podstrekatel_povtor=3.0`. Identify the exact resulting page/reply/close and prove the variable is a valid current-area input. If the authored graph has no post-write consumer distinction, record that refutation and request early review; never invent a branch.
2. **2420 — consume committed state in the production caller.** Feed only validated current-scene/current-actor committed overrides into the existing current-area evaluator on ordinary re-open and subsequent reply selection. Preserve RL_5 isolation and unrelated state. Reject unknown, non-finite or wrong-context values before page/committed-state mutation. Repair the C399 missing-input page-preservation gap and add consumer-observing wrong-context/retry controls.
3. **2421 — actual continuous production-child acceptance.** In one distinct background-safe mocked-mainloop OS child, invoke exact T38, use the real Run/Return/R control, walk the current Player to p344, publish16871, select2803, observe the exact commit, then re-open through the ordinary production action and observe the source-derived post-write page/reply. Inject wrong scene/entry/current position/target/seed/text/session identity and missing-input faults; prove declared pre-mutation preservation and same-action valid retry. Retain actual PID/argv/action events/stdout/stderr and pre/post source/test/resource hashes. No foreground activation or physical pointer.
4. **Review by2421.** Close COMPLETED only when the committed write demonstrably drives the ordinary authored re-entry and the required refusal/retry/provenance acceptance is complete. Otherwise close PARTIAL at the first absent predicate. N is a maximum, not a quota.

No native launch/debugger/UAC wait, new save schema, generalized travel, second dialogue driver, native parity claim, P55/Vega/Konal, quest/Diary installation, commerce, combat, protected-root change or speculative optimization. User assistance is not required.

## Default handoff and reporting

Keep `Iteration: 2418`, mode, STOP, ownership, role mappings, canonical starts/reports2417–2418 and searchable STATE history. Record **RE-C399 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY)**: real Run/Return/R current-Player movement, page16871/reply2803 and exact close-value commit are retained; full fault/provenance acceptance, committed-value consumption on re-entry and native T38 parity remain absent.

Verify `reviews/transitions/RE-C399-to-RE-C400.json`, align factual STATE/NEXT, then `activate`. Dispatch and acknowledge one C399 reporter using `reviews/archive/RE-C399/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before begin2419. Sole NEXT after verified transition and acknowledged reporting: **RE-C400 r1/G2/N3 — next2419, review by2421: bind and consume `podstrekatel_povtor=3.0` through ordinary p344 re-entry, observe the source-derived follow-on page/reply, and complete refusal/retry/child provenance (PORT_ONLY; native gap parked).**

Assignment context: HEAD `cfdb46559297`; evidence through2418 validator0 failures over2747 files as supplied, not rerun. Evidence2417/2418, immutable finish bodies, final manifest, current production caller/movement/reply code and retained tests were inspected. This review ran no test, build, formatter, game, debugger, input or capture.
