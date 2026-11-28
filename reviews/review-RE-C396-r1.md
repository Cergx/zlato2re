# RE-C396 r1 final review — CLOSE PARTIAL; select native-bound T38 admission integration

**Decision: `close_partial` → RE-C397 r1/G2/N3.** Keep C396 baseline2408 and review baseline2411. Canonical partial starts/reports2409–2411 remain preserved (final interval2409–2411,3/3; cycle3/10). No failed, interrupted or unfinished start remains. The seven unused ceiling starts do not transfer. `gameplay_target_met:true`, `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- `tests/test_c396_l3_2_producer.py` pins configured slot3/BT_INFO L3_1 as the current actor's input source: 919 variable rows and 79 item counts, with no configured L3_2 save. The packaged person is `L3_2.P344_Marvian_Podstrekatel` at `(110,85)`, member `scripts\dialogs\l3_1\l3_2.p344_marvian_podstrekatel.d344.age.cs` SHA `eae7ae7621b2...`, initial page16871, reply2803 and evaluated write `item=1.0`. This is a source-backed producer, not an L3_2 save or native actor observation.
- `open_placed_here` now accepts L3_1 slot inputs only for the exact installed T38 context `L3_2_e_L3_1 (24,154,7)`; RL_5 keeps its own reader and other areas refuse. The reply handler selects the same current-area bundle. No RL_5 variables/items or synthesized page state were used.
- C395's installed Player movement/pan and stale-T38 refusal/retry remain retained. C396 did not regress those controls; its recorded focused checks were producer1 OK1.259s and widget/handoff tests individually OK. This review did not rerun them.
- The real production widget did not reach p344 within the six-cell placed-dialogue radius. The outside-to-placement approach reached a different seed, and blocked-walk stepping did not reach p344. Therefore page16871/reply2803 and the `item=1.0` effect were not published or executed by the intended consumer.
- Stale/missing-input exact-equality snapshots, full PID/argv/action/stream provenance and pre/post source/resource pairs remain incomplete. No native T38 receiver, hit-test, `WD_LoadArea`, arrival or actor landing was observed.

## Why acceptance remains partial

The producer and caller are useful retained behavior, but the plan's named consumer predicate is unmet: production movement/approach must resolve the pinned current-area person and publish its authored page/reply. A direct evaluator call at p344 is not that predicate. `person_count > 0`, a different approach seed, or helper-level success cannot replace it.

C392–C396 repeatedly split exact-edge wiring, installation, input binding and consumer proof. Another generic placement-helper or snapshot-only tail has low expected value. The next cycle must bind the native destination-admission contract to the existing port consumer, then finish one actual current-area interaction; it must not reopen the already-bound producer/caller or manufacture a route.

## RE-C397 executable outcome — native-bound T38 admission and production interaction

Use the retained exact domain `l3_1/tg_exit_l3_2.scr → L3_1_T38_transfer → TDSC (5,38,2343,490,17)`, destination `L3_2_e_L3_1`, configured slot3 and p344/page16871/reply2803.

1. **2412 — bind the native admission chain.** Trace the exact trigger receiver/hit-test and destination load request through Client/host/Server to `L3_2_e_L3_1`, then bind the destination actor creation/entry-adjustment consumer. Use an adjacent exit/control to reject ordinal or rectangle-only attribution. This is targeted static RE; no native launch, debugger, UAC wait or broad module scan is required.
2. **2413 — implement only the proven admission/interaction contract.** Reuse `replay/travel.py`, `replay/input_play.py`, `replay/dialogue_entry.py`, `replay/placed_dialogue.py` and the C396 current-area caller. Publish the supported Player and p344 interaction target only as the source contract permits; preserve exact T38 stale guards and RL_5 isolation. If the source cannot support the position/route, stop at that fact and review early—no synthetic teleport, seed or save.
3. **2414 — actual production-widget acceptance.** In a distinct background-safe mocked-mainloop child, invoke exact T38, move the same installed Player along the supported route to p344, publish page16871 and execute reply2803's authored effect. Inject stale/wrong scene, seed/text/session identity and missing-input faults; prove pre-mutation refusal, exact declared preservation and same-action valid retry. Retain before/refusal/retry/arrival snapshots, PID/argv/actions/streams and pre/post product/test/resource hashes. Gate before root/Toplevel creation and every pump/wait.
4. **Review by2414.** Close COMPLETED only for the source-bound admission contract plus the production page/reply and no-mutation controls. Otherwise close PARTIAL at the first absent predicate. Dynamic native confirmation is optional only through a supported route and an actually confirmed trusted-tool UAC prompt; its absence does not block static/port work and no native parity is inferred.

No new save schema, generalized travel, second dialogue driver, P55/Vega/Konal, quest/Diary installation, commerce, combat, protected-root change or speculative optimization. User assistance is not currently required. Optimization is UNMEASURED.

## Default handoff and reporting

Keep `Iteration: 2411`, mode, STOP, ownership, role mappings, canonical starts/reports2409–2411 and searchable STATE history. Record **RE-C396 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY)**: source-backed L3_2 producer/current-area caller retained; production widget did not reach p344, so page16871/reply2803 and effect remain unobserved; stale/missing-input provenance and native T38 predicates remain incomplete.

Verify `reviews/transitions/RE-C396-to-RE-C397.json`, align STATE/NEXT, then `activate`. Dispatch and acknowledge one C396 reporter using `reviews/archive/RE-C396/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2412. Sole NEXT after verified transition and acknowledged reporting: **RE-C397 r1/G2/N3 — next2412, review by2414: bind the exact native T38 destination-admission/actor contract, implement only its supported port admission/interaction mapping, and observe p344 page16871/reply2803 through the production widget with exact refusal/preservation/retry evidence (PORT_ONLY unless native execution is actually observed).**

Assignment context: HEAD `4507d03fd8`; evidence through2411 validator0 failures over2740 files as supplied, not rerun. Evidence2409–2411, current producer/caller/tests, active plan/reports and immutable finish body were inspected. This review ran no test, build, formatter, game, debugger, input or capture.
