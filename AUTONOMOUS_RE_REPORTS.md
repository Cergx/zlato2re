<!-- re-reports {"cycle_id":"RE-C634","revision":2,"review_baseline":2873,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2870, "iteration_id": "Iteration2870", "cycle_id": "RE-C634", "started_utc": "2026-12-21T13:47:13.149634+00:00"} -->

<!-- re-report {"iteration": 2870, "iteration_id": "Iteration2870", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "acb87887c2d21ad423b065f701e55b3165c1a7a280a7c3d20471462482046f78"} -->
Rejoin table of the retained level points (offline, start recorded late - disclosed): worn ref 6 applies from a low level (bracket [5,10]), worn ref 76 (header 15, con words 13/3) only from level 19, backpack refs 297/381 only from level 20. Rival verdicts: the level-scaled word is REFUTED at the level-4 point; a single per-record word threshold is REFUTED (word+5 fits the backpack points, not 76); the worn-vs-backpack split SURVIVES; the clock/phase operand reading is UNTESTED (the retained saves' clocks were not joined yet). Limits: only retained titles/facts were joined, not every record field; no formula fit attempted. No port change. evidence/rl5-c634-rejoin-table-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2871, "iteration_id": "Iteration2871", "cycle_id": "RE-C634", "started_utc": "2026-12-21T13:48:38.422844+00:00"} -->

<!-- re-report {"iteration": 2871, "iteration_id": "Iteration2871", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "64bfd43393c2a9324822342f12e5035bba1c8670973b83e584a249cb23ba7cbd"} -->
Clock rival refuted for the level points: all seven retained level saves carry the identical BT_INFO clock 1125-09-11 21:14 (save_reader.load_world + load_info_clock), so the phase operands cannot explain the level-dependent application of refs 76 (from 19) and 297/381 (from 20). The worn-vs-backpack split survives; the level remains the only variable. Limits: refutes the clock reading for the sheet-effect gate only (the modifier-manager predicate still reads clock operands for runtime records), and does not identify the gate function. No port change. evidence/rl5-c634-clock-constant-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2872, "iteration_id": "Iteration2872", "cycle_id": "RE-C634", "started_utc": "2026-12-21T13:50:02.933011+00:00"} -->

<!-- re-report {"iteration": 2872, "iteration_id": "Iteration2872", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "528affbee89ae649346485ae90ff9b156a0c874bd6157680ba7d58b013e4e65f"} -->
Port-vs-native at the level-4 point (shown divergence): hero_card on runs/re-2801-crafted-level4.sav returns base stats (8, 8, 20, 13, 9, 7, 11) - exactly the native sheet tuple - while effective_stats applies worn rows (8, 10, 22, 14, 11, 9, 11). The port's sheet-effect gate (effect_source_mods: word + level // 4) is the level-scaled rival the retained points refuted. The conditional-fix leg is triggered, but the replacement rule is not bound yet - the static leg must identify the native gate first. Limits: divergence only, no per-record re-attribution, no port change. evidence/rl5-c634-port-vs-native-l4-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2873, "iteration_id": "Iteration2873", "cycle_id": "RE-C634", "started_utc": "2026-12-21T13:51:37.392297+00:00"} -->

<!-- re-report {"iteration": 2873, "iteration_id": "Iteration2873", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "a40b40529a7fe042b3acf68bfc8c2a06ceac8414db789e220acd0a136b22772b"} -->
Static leg on the modifier manager FUN_14007fb0 (srv_p3 headless decompile; the Ghidra invocation needed the project path runs/pctdec-20261214/disposable-srv_p3-project and project name srv_p3): the function iterates a container (fields [0x11] base, [0x12] count, [0x13] byte table) and calls FUN_1400dec0(manager, record) once per record as the gate (nonzero = processed). The predicate receives NO level argument, so a level-dependent exclusion must read level from manager/record fields, not from a parameter. The whole function makes only four calls (FUN_1404c048 x2, FUN_1406aa40, FUN_1400dec0), so the requirement-word comparison is not inside it - the sheet-effect gate remains unidentified, and the 30->20 population question stays open. Limits: one decompile, no asm cross-check. No port change. evidence/rl5-c634-manager-static-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2874, "iteration_id": "Iteration2874", "cycle_id": "RE-C634", "started_utc": "2026-12-21T13:58:39.439237+00:00"} -->

<!-- re-report {"iteration": 2874, "iteration_id": "Iteration2874", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "bb693f862f0365bd87e8e74048b8d5bedb3f5659a09590287f6ec9db53f2c671"} -->
Bounded appender bind (r2 leg 1): the modifier manager FUN_14007fb0 only READS its container ([0x11]/[0x12]/[0x13], no writes). The first named candidate FUN_140017e0 (body [140017e0, 14001fd2]) does not write the manager container - its 0x44/0x48 mentions are stack-buffer terminators. The +0x48 displacement census gives 679 references / 135 stores, too noisy to bind without the sheet object's identity, so the appender remains UNLOCATED and the 30->20 population drop unexplained. Limits: only candidate 1 inspected; the second candidate class needs the sheet anchor. Disclosed: runs/re-2874-ghidra.log (FUN_1400dec0 body) predates this start. No port change. evidence/rl5-c634-appender-bind-bounded-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2875, "iteration_id": "Iteration2875", "cycle_id": "RE-C634", "started_utc": "2026-12-21T14:00:25.982414+00:00"} -->

<!-- re-report {"iteration": 2875, "iteration_id": "Iteration2875", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "3aad843f7752cde4f442846ad8042611aa9c171100963ce213acb6a09fb4e081"} -->
Container-writer shortlist: intersecting the store-filtered +0x48 census with functions referencing +0x44 and +0x4c (the manager's base/count/table triple) narrows 135 raw stores to 43 store-functions and then 35 triple-field functions, including the item-generation family FUN_14047284/FUN_14047784. Correction: FUN_140017e0 does store to [EDX + 0x48] three times, but the decompilation shows stack-buffer targets (local_13c), so the 2874 exclusion stands qualified. Limits: no sheet anchor applied, the generation family is a hypothesis, the 30->20 drop is unexplained. No port change. evidence/rl5-c634-container-writer-shortlist-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2876, "iteration_id": "Iteration2876", "cycle_id": "RE-C634", "started_utc": "2026-12-21T14:01:53.425730+00:00"} -->

<!-- re-report {"iteration": 2876, "iteration_id": "Iteration2876", "cycle_id": "RE-C634", "outcome": "partial", "body_sha256": "5e70f856282019a491459e14da1062109ef9138823d47b0465450936928abaf6"} -->
Sheet anchor attempt: FUN_14007fb0 has 51 callers, so the caller set alone cannot anchor the sheet object - the appender bind needs a discriminator (a caller that also reads the hero stat array), and none was identified in this bounded step. Limits: no anchor derived; the intersection of the 51 callers with the 35-function writer shortlist was not run (context budget) and is the named next step; the 30->20 record-count drop remains unexplained. No port change. evidence/rl5-c634-sheet-anchor-attempt-20261221.json.
<!-- /re-report -->
