<!-- re-reports {"cycle_id":"RE-C060","revision":1,"review_baseline":1251,"N":4} -->

# Active autonomous RE iteration reports

RE-C060r1/G1,N4,baseline/review1251,zero starts/reports;first unused1252,
review by1255 or a standing early criterion. Native ordinary pause/resume
action and measured calendar contract FIRST,then existing calculated clock/
dialogue/owner/Journal consumer. Native key/context/scheduling UNKNOWN;
no assumed Space/Escape/Pause or PORT_ONLY-only acceptance substitute.

C059 CLOSED COMPLETED finalr3/G1,acceptance_met:true,project_complete:false.
ALL six starts1246–1251 preserved: five COMPLETED and PARTIAL1249,no unfinished
IDs;intervals3/4+2/3+1/3,four cycle starts intentionally unused. Exact finalr3
plan and canonical reports archived VERBATIM BEFORE reset under
reviews/archive/RE-C059/;closure.json reconciles stale planning snapshots.
Native1246 plus final1251 attempt4 support the original bounded keyboard
consumer,not native callback/wire,admission or general keyboard parity.
1250's qualified freeze assertion and every failed attempt/correction remain.

Review:reviews/review-RE-C059-r3.md.
Ready transition:reviews/transitions/RE-C059-to-RE-C060.json.
Required closed-cycle reporter input:reviews/archive/RE-C059/reporter-inputs.json.
Default verifies fresh bridge role/identity/success/usage/result and transition,
aligns STATE/sole NEXT at1251,activates C060,verifies ONE fresh @task C059 result
and acknowledges reporting BEFORE first C060 RE. Recheck live STOP/mode/
single-primary/accounting gates before begin1252. No new user approval.
C053/C056/C058 stay PARTIAL;all other parked verdicts unchanged;project incomplete.

<!-- re-start {"iteration": 1252, "iteration_id": "Iteration1252", "cycle_id": "RE-C060", "started_utc": "2026-10-26T14:11:34.051093+00:00"} -->

<!-- re-report {"iteration": 1252, "iteration_id": "Iteration1252", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "37817346d22bf90b6a6b28dd1be099b2d1dc5d129d75a66f2ff4183e5ca68f46"} -->
# Iteration 1252 — PARTIAL

C060 began once at `2026-10-26T14:11:34.051093+00:00`. Static analysis recovered useful pause-related structure, but not the native user action or its calendar effect. A section-mapping defect in `tools/pe_map.py` had mapped a virtual-only `.data` address as file-backed and invalidated the initial `vk_menu_toggle` zero-xref result. The corrected mapper rejects virtual tails and cross-section reads; six focused tests pass. On the full Server.dll, `vk_menu_toggle` maps to raw offset `0x8114c` and has a registration reference at `0x140046b8`; `vk_diary_show` at `0x140048dd` is the positive control. Server `gv_pause` is registered and gates timing/update/movement paths, but no link from the configured menu-toggle action to that flag or an L1_3 calendar sample was established.

Two bounded disposable runs failed to focus the validated GX-Class window before any planned input. Both restored HKCU and reset disposable work without cleanup errors or game artifacts. The native action/calendar contract remains unresolved; no pause, calendar-freeze, or project-acceptance claim is made. Full suite: 550 tests passed. See `evidence/product-iteration-1252.json` and retained run/query manifests.
<!-- /re-report -->

<!-- re-start {"iteration": 1253, "iteration_id": "Iteration1253", "cycle_id": "RE-C060", "started_utc": "2026-10-26T15:47:05.881977+00:00"} -->

<!-- re-report {"iteration": 1253, "iteration_id": "Iteration1253", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "e99e87350136b4a37516b3091da1193092f1a0aa33988c84ed526e7617034607"} -->
# Iteration1253 — RE-C060 r1/G1 — PARTIAL

A bounded read-only Server.dll trace recovered how the pause-related and key-binding variables enter the engine registry, not the native pause action. `GetServerAPI` (`0x1405cbf0`) passes its `param_1+0x10` pointer to `FUN_14003884`; the caller query found this as the sole direct Server.dll caller. `FUN_14003884` registers `vk_menu_toggle` (default `0x2b`, flags `10`) and stores the returned pointer at `0x1407fa48`; it registers `gv_pause` (default `0`, flags `0x24`) separately. A direct-reference query for `0x1407fa48` returned only its registration write. This does not rule out computed or indirect registry reads, or consumers outside Server.dll.

The base Escape binding is not proof that Escape sets `gv_pause`. No user action was connected to the flag, no native input or calendar sample was taken, and the L1_3 pause/resume contract remains unresolved. All three read-only Ghidra queries passed their query and disposable-project integrity/cleanup checks. No game was launched, no product behavior or plan changed, and no continuation driver was started. C060 remains open; next work must use a distinct source/consumer route or resolve the real foreground prerequisite before any native input attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1254, "iteration_id": "Iteration1254", "cycle_id": "RE-C060", "started_utc": "2026-10-26T15:55:22.239269+00:00"} -->

<!-- re-report {"iteration": 1254, "iteration_id": "Iteration1254", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "ed3c74507c65ae5434627859a70fbd5aff302d2c3b2927745e7aaf6434cdc6ed"} -->
# Iteration1254 — RE-C060 r1/G1 — PARTIAL

Iteration1254 began once at `2026-10-26T15:55:22.239269+00:00`. Read-only Ghidra `DispatchDump` labels `0x0040ac60` as `FUN_0040ac60` with body `0x0040ac60–0x0040ad01`: nine direct `GetAsyncKeyState` calls through IAT `0x00443184`; it returns 1 for VK combinations `9+0x12`, `0x1b+0x11`, `0x1b+0x12`, or `0x11+0x12+0x2e`, and 0 otherwise. The key-combination predicate is not linked to `gv_pause` or the calendar. IAT slot `0x0044318c` has one direct reference at `0x0040ae04` with unknown function owner; older evidence maps it to `GetCursorPos`, but that mapping was not reverified against this executable.

Do not use the historical `0x40AD7C–0x40AFB3` range as a validated function boundary: Ghidra reports no function at/containing `0x0040ad7c`; `tools/fn_bounds.py` returns `UNVALIDATED` there (candidate prologue `0x0040a47c`, snap `0x900`). The same tool cannot independently validate Ghidra's `0x0040ac60` body (candidate prologue `0x0040a47c`, snap 2020 bytes). Neither failure proves absence of code or indirect consumers. No native pause action or same-instance L1_3 running→paused→running calendar samples were recovered. No game/input/runtime run, code change or continuation driver. Read-only Ghidra copies were cleaned with source-project hashes unchanged; the one Client callsite query that returned `NO FUNCTION` failed verification and is not evidence. Product usage/time unavailable. Next: continue a distinct registry-to-action dispatch trace; interval review is due by1255. Evidence: `evidence/product-iteration-1254.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1255, "iteration_id": "Iteration1255", "cycle_id": "RE-C060", "started_utc": "2026-10-26T16:29:22.087666+00:00"} -->

<!-- re-report {"iteration": 1255, "iteration_id": "Iteration1255", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "fb05b7e678b8dc76e84b14d118aaaf9d08028361fc6109feac9ec1285dc5a35c"} -->
# Iteration1255 — RE-C060 r1/G1 — PARTIAL

Iteration1255 began once at `2026-10-26T16:29:22.087666+00:00`. Read-only Ghidra decompilation labels `FUN_0040a630` at `0x0040a630–0x0040a67a`: it gates on `FUN_0040ac60`, then scans 64 sixteen-byte records from `param_1+0x208` to `param_1+0x608`, returning true if any of four dwords in any record is nonzero. Record semantics are unknown. A Capstone decode of the exact 75-byte span from the configured authoritative `GoldenLand.exe` (SHA256 `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff`, image base `0x400000`) decoded all 32 instructions and matched the Ghidra listing. `FuncAt` reports no direct callers and one DATA reference at `0x0047fcf8` with unknown owner; indirect dispatch is not excluded.

This is an input-availability candidate, not a recovered pause action. It does not link to `vk_menu_toggle`, `gv_pause`, visible response or L1_3 calendar behavior. No game/input/runtime run, product-code or plan change. Both disposable Ghidra queries passed verification, source-project hash checks and cleanup. C060 remains unmet. This is start 4/4 since review baseline1251; mandatory independent review is due before any next RE start.

Artifacts: `evidence/product-iteration-1255.json`; `runs/iteration1255-c060-native-hotkey-consumer/run-manifest.json`; `runs/iteration1255-c060-native-hotkey-consumer/query-ghidra.log`; `runs/iteration1255-c060-host-key-caller-listing/run-manifest.json`; `runs/iteration1255-c060-host-key-caller-listing/query-script.log`; `runs/iteration1255-c060-native-hotkey-consumer/authoritative-span-capstone.txt`.
<!-- /re-report -->
