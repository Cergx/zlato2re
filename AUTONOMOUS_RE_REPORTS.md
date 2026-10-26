<!-- re-reports {"cycle_id":"RE-C060","revision":3,"review_baseline":1258,"N":3} -->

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

<!-- re-start {"iteration": 1256, "iteration_id": "Iteration1256", "cycle_id": "RE-C060", "started_utc": "2026-10-26T16:53:20.945649+00:00"} -->

<!-- re-report {"iteration": 1256, "iteration_id": "Iteration1256", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "4a9a756a7c0afa64b47a20defb7e9baff16f9496813f9984bdc53aab15407c0d"} -->
# Iteration1256 — RE-C060 r2/G1 — PARTIAL

Iteration1256 resumed its existing begin from `2026-10-26T16:53:20.945649+00:00`. Read-only Client/Ghidra evidence shows that `GetClientAPI` copies context fields `+0x90/+0x94` into the Client input-service and command-service globals. Client `FUN_1204CB68` queries input-service vtable `+0x14` with event number `0x2b` in UI state branches 2 and 8. Host API setup assigns consecutive context fields to `DAT_00454808` (input service) and `DAT_00454800` (command service), consistent with those Client offsets; the exact cross-module argument identity is not yet joined.

The host input-service constructor installs vtable `0x0047fce0`; its `+0x14` slot at `0x0047fcf4` points to `0x0040a604`. The method gates on `FUN_0040ac60`; when that returns nonzero it returns zero, otherwise it reads a byte from `[input+0xe08+event_id]` and returns the dword at `[input+0x208+byte_index*4]`. The initializer clears 256 dwords in the `+0x208`, `+0x608` and `+0xa08` tables. Their producers and semantics, including the separate `+0xe08` map, remain unresolved. The authoritative PE cross-check verifies the exact vtable pointer and completely decodes all 43 target bytes; a preceding `ret 4` and padding NOP support the entry boundary. The prologue-based `fn_bounds.py` helper reports `UNVALIDATED`, so no conventional function-bound validation is claimed.

The host DIK name map has `DIK_BACKSLASH=>0x2b`, but no evidence shows that Client event number `0x2b` maps to that DIK code or to configured `vk_menu_toggle`. The separate Client GUI event path dispatches `gv_pause 1` on menu open and `gv_pause 0` on close; no recovered dataflow joins the `0x2b` query to those commands or to Server pause-state mutation. No visible pause/resume response or same-instance L1_3 calendar effect was measured. C060 acceptance remains unmet.

No game or runtime was launched, no input was sent, and no product code or plan was changed. All three new disposable Ghidra queries passed positive-control/query verification and cleanup; the authoritative host method PE cross-check passed. This is start 1/3 since review baseline1255; review is due by1258. Five of ten cycle starts remain.

Evidence: `evidence/product-iteration-1256.json`.

Artifacts: `runs/iteration1256-c060-host-input-query-slot/run-manifest.json`; `runs/iteration1256-c060-host-input-query-slot/query-ghidra.log`; `runs/iteration1256-c060-host-input-query-slot/authoritative-vtable-method-capstone.txt`; `runs/iteration1256-c060-host-input-state-init/run-manifest.json`; `runs/iteration1256-c060-host-input-state-init/query-ghidra.log`; `runs/iteration1256-c060-host-input-api-builder/run-manifest.json`; `runs/iteration1256-c060-host-input-api-builder/query-ghidra.log`; `runs/iteration1256-c060-host-input-service-refs/query-ghidra.log`; `runs/iteration1256-c060-host-input-service-methods/query-ghidra.log`; `runs/iteration1256-c060-client-menu-event/authoritative-span-capstone.txt`.
<!-- /re-report -->

<!-- re-start {"iteration": 1257, "iteration_id": "Iteration1257", "cycle_id": "RE-C060", "started_utc": "2026-10-26T17:30:44.088637+00:00"} -->

<!-- re-report {"iteration": 1257, "iteration_id": "Iteration1257", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "59a9b0e321f65730230f056e3bb4c74f2ed3e3d266268303f7212890de2a2a50"} -->
# Iteration1257 — RE-C060 r2/G1 — PARTIAL

Iteration1257 began once at `2026-10-26T17:30:44.088637+00:00`. A positive-control-backed Capstone candidate scan of the configured authoritative GoldenLand.exe covered the file-backed `.text` and `.text1` sections and found 27 candidate field operands; these are discovery leads only, not a complete or validated reference census.

Ghidra identifies `FUN_0040a570` as the host input binding-map writer. It resolves a supplied key-name string through the map at `this+0xf08`; on a result other than `0xff`, it writes the resolved byte to `this+0xe08+param_1`. The host initializer populates that name map with `DIK_*` entries, including `DIK_BACKSLASH=>0x2b` and `DIK_ESCAPE=>1`. Host command initialization `FUN_0041de24` registers the exact label `bind` at `0x0048349c` with callback pointer `0x0041dcf4`. The callback code obtains a string-like value and a value through a service vtable+0x24, then calls the map writer with the host input service at `DAT_00454808`. Actual bind invocations and argument values were not observed; Ghidra assigns no function to the callback block and `fn_bounds.py` reports UNVALIDATED there.

The Client `FUN_1204CB68` path queried event `0x2b` through host input-service vtable+0x14. The prior iteration mapped that query to the `+0xe08` event map and `+0x208` state table; the binding writer now shows a route capable of populating the map from a DIK name. The Client helper path changes bounded local UI state (`DAT_12110bf4+0x133f8`) under state gates, but does not directly dispatch `gv_pause`. The host `DIK_BACKSLASH` code, Server `vk_menu_toggle` default, event index `0x2b`, and separate GUI `gv_pause 1/0` handlers remain unjoined. No actual key binding, user pause action, visible result, or same-instance L1_3 calendar effect is established. C060 acceptance remains unmet.

All selected Ghidra queries passed disposable-copy verification and cleanup. The authoritative PE trace completely decoded the host map-writer and registered callback blocks and verified the `bind` string. No game/runtime launch or input occurred; no implementation or plan changed. This is start 2/3 since review baseline1255; mandatory independent review is due by1258. Four of ten cycle starts remain.

Evidence: `evidence/product-iteration-1257.json`.

Artifacts: `runs/iteration1257-c060-host-field-candidates/host-input-field-candidates.txt`; `runs/iteration1257-c060-host-field-candidates/authoritative-binding-trace-capstone.txt`; `runs/iteration1257-c060-host-field-candidates/bind-label.txt`; `runs/iteration1257-c060-event-map-writer/run-manifest.json`; `runs/iteration1257-c060-event-map-writer/query-ghidra.log`; `runs/iteration1257-c060-map-update-callback-reg/run-manifest.json`; `runs/iteration1257-c060-map-update-callback-reg/query-ghidra.log`; `runs/iteration1257-c060-map-writer-callsite/run-manifest.json`; `runs/iteration1257-c060-map-writer-callsite/query-ghidra.log`; `runs/iteration1257-c060-client-event-refresh/query-ghidra.log`; `runs/iteration1257-c060-client-state-transition/query-ghidra.log`.
<!-- /re-report -->

<!-- re-start {"iteration": 1258, "iteration_id": "Iteration1258", "cycle_id": "RE-C060", "started_utc": "2026-10-26T17:45:33.433140+00:00"} -->

<!-- re-report {"iteration": 1258, "iteration_id": "Iteration1258", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "7ba165701789c378cd05135ec236bb92a9b1bb69a82f73926a7126c2ba2b8152"} -->
# Iteration1258 — RE-C060 r2/G1 — PARTIAL

Iteration1258 began once at `2026-10-26T17:45:33.433140+00:00`. The current project disposable work-copy `runtime/disposable/work/game/GoldenLand.ini` contains the ASCII binding directive `bind DIK_ESCAPE, vk_menu_toggle`; the baseline and configured authoritative installation files also showed that directive in read-only inspection. This adds the actual supplied configuration text to the previously recovered host `bind` command, its +0xe08 key-map writer, and Server `vk_menu_toggle` default0x2b. It is consistent with the Client polling event index0x2b for the menu action, but does not prove that the parser maps the directive's action token to index0x2b, that the command executed in a native session, or that the menu action pauses/resumes the L1_3 calendar.

A read-only Ghidra `GlobalDataRefs` query for host `DAT_00454814` passed in a disposable project copy and found 11 direct references, including the registered callback's read at 0x0041dd05 with owner UNKNOWN and writes/reads in host initialization. `DispatchDump` at initializer `FUN_0042ca7c` passed copy-integrity and cleanup checks but emitted no decompiled C; this does not identify the service's semantics. No absence inference was made. The work-copy key-binding file was not changed. A read-only process query found no running `GoldenLand.exe`; no game was launched, no input was sent, and no runtime memory or screenshot sample was taken.

C060's native acceptance remains unmet. This completes the third start in the review interval (review baseline1255); the independent mandatory review is due now/by1258. Seven cycle starts are accounted, three of ten remain, and no pending reporting exists.

Evidence: `evidence/product-iteration-1258.json`.

Artifacts: `runs/iteration1258-c060-bind-action-service/run-manifest.json`; `runs/iteration1258-c060-bind-action-service/query-script.log`; `runs/iteration1258-c060-bind-action-service-init/run-manifest.json`; `runs/iteration1258-c060-bind-action-service-init/query-script.log`.
<!-- /re-report -->

<!-- re-start {"iteration": 1259, "iteration_id": "Iteration1259", "cycle_id": "RE-C060", "started_utc": "2026-10-26T18:01:48.390246+00:00"} -->

<!-- re-report {"iteration": 1259, "iteration_id": "Iteration1259", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "7f799f2ae1496894fcf03339e3400d9055b6e7902e36dee8599a449b47d53f68"} -->
# Iteration1259 — RE-C060 r3/G1 — PARTIAL

Iteration1259 resumed its existing durable start from `2026-10-26T18:01:48.390246+00:00`; no second begin was created. The retained Iteration1252 focus failure was addressed with the existing foreground-grant/focus sequence. For the sole disposable `GoldenLand.exe` PID19504 / HWND6818202, `AllowSetForegroundWindow` returned false with Win32 error5, but the target HWND/PID was already the actual foreground, the existing focus helper returned true, and final foreground verification matched the same target. This proves actual focus for this run, not that the foreground grant succeeded or that the historical failure cause is fully recovered.

The screenshot-gated route loaded the populated slot0 fixture pinned as L1_3 (`slot0_sha256=6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438`; base `GoldenLand.ini` SHA256 `d4d17004e21334c14d9766cef126ef291728c405648b13122fd8c9459164d04b`). Row0 preview showed the Temple of the Great Heroes save at `06:52 11.05.1124`; the row highlight/negative-row gate passed and the load confirmation was clicked. The known delivery control was one scan-code J down/up (`0x24`, two SendInput events, 0.15s hold); it visibly opened the Journal whose entry date was `11.05.1124`, then the run closed the visible Journal X. No movement, drag, save operation, or persistent configuration change was made.

The hash-pinned Server.dll in the disposable work process had SHA256 `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`, image base `0x14000000`, and loaded size638976. The read-only GameClock sample used the existing exact `ReadProcessMemory` helper, queried global `0x14088e14`, and repeatedly read the same object `0x0401d740` with vtable `0x14092b98`. Before the candidate, the eight calendar words advanced at measured approximately2s intervals on the same date `1124/5/11`: `15:41:11.340` → `15:43:11.400` → `15:45:14.400`; `active_word=1`, multiplier1.0. A fresh foreground check and screenshot still showed the same gameplay scene before candidate input.

One screenshot-approved Escape scan-code down/up (`0x01`, two events, 0.15s hold, `2026-10-26T18:25:12.977315Z`) visibly opened the Save/Load/Settings/Menu/Exit/Back panel. Three read-only samples while that panel remained open retained the exact PID, module, GameClock pointer and vtable; the same date and live fields advanced `18:16:44.520` → `18:18:46.440` → `18:20:47.460` across measured approximately2s intervals, with `active_word=1`. Therefore this observed Escape/menu action did **not** hold the sampled native calendar in this context; it does not establish native pause/resume. It is not evidence that every menu or pause path behaves identically.

The second released/repressed Escape was separately gated against the visible `Назад` panel and used only as an ordinary close action. Its screenshot returned to the same gameplay scene. A post-close memory-sampling attempt occurred after the capture runner had exited and reset the disposable runtime; PID19504 was absent. The saved `clock-samples-after.json` records this blocked read, not a zero clock value. No post-close advancement or resume claim is made. The runner manifest records 12 steps, successful completion, window alive through its last screenshot, HKCU restored, disposable reset, no game artifacts and no cleanup errors; its execution receipt also reported `external_writes=false`.

The initial run contract said no memory attach. A supplementary run-local amendment records the later bounded read-only `OpenProcess(QUERY_INFORMATION|VM_READ)`/`ReadProcessMemory` observation: no debugger, INT3, process write, or code/configuration change. This clarification preserves the original run contract and accurately describes the completed capture.

C060's native-backed pause/resume and intended-consumer acceptance remain unmet. This observed advancing baseline plus delivered menu action demonstrates no calendar hold, meeting the active plan's explicit early-review condition. Request one independent `re-strategist` review through OMP `@slow` before any new RE start; do not guess another key or claim a resume. The current run used one of ten C060 starts (eight total accounted after finish; two remain) and one start since review baseline1258.

Evidence: `evidence/product-iteration-1259.json`.

Artifacts: `runs/iteration1259-c060-calendar-pause/run-contract-amendment.json`; `runs/iteration1259-c060-calendar-pause/clock-samples-before.json`; `runs/iteration1259-c060-calendar-pause/clock-samples-candidate.json`; `runs/iteration1259-c060-calendar-pause/clock-samples-after.json`; `runs/iteration1259-c060-calendar-pause/foreground-attempt.json`; `runs/iteration1259-c060-calendar-pause/revalidated-key-pulse/scan-events.jsonl`; `runs/iteration1259-c060-calendar-pause/revalidated-key-pulse/gameplay-before-esc1.png`; `runs/iteration1259-c060-calendar-pause/revalidated-key-pulse/menu-before-esc2.png`; `runs/20261026T181227.072094Z-input-605dacc1/manifest.json`; `runs/20261026T181227.072094Z-input-605dacc1/screenshots/step-009-SCAN_ESC.png`; `runs/20261026T181227.072094Z-input-605dacc1/screenshots/step-011-SCAN_ESC.png`.
<!-- /re-report -->

<!-- re-start {"iteration": 1260, "iteration_id": "Iteration1260", "cycle_id": "RE-C060", "started_utc": "2026-10-26T18:57:45.410562+00:00"} -->

<!-- re-report {"iteration": 1260, "iteration_id": "Iteration1260", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "903397d020fde1b376e9b5c532a09860962cbfa6bc4a08e6faee63738997af4d"} -->
# Iteration1260 — RE-C060 r4/G1 — PARTIAL

Resumed the existing begin at `2026-10-26T18:57:45.410562+00:00`; no duplicate start. Read-only Client tracing found the `FUN_1204cb68` branch that queries input-service argument `0x2b`. Exact bytes from the hash-pinned authoritative `Client.dll` show its false arm branches to a return epilogue, while the true arm calls `FUN_12059dac` and `FUN_120501b4` before returning. The separate direct call to GUI event handler `FUN_1205625c` is at `0x1204cf85`, beyond that return. This branch does not directly invoke the handler; its relationship to the delivered scan-code Escape and any deferred/indirect effects remains unjoined. No ordinary control identity for event `[3,0x27]` was recovered.

Server queries confirm the `gv_pause` read in `FUN_1402a2a4` gates `FUN_1402542c`, while the exact GameClock update caller/gate remains unresolved. `CallersOf(0x1405bc84)` found the vtable data reference at `0x14092bb8`, not a code caller; indirect dispatch is not excluded. No calendar-pause independence is claimed.

Authoritative Capstone decoded the pinned Client spans and verified the branch/return; disposable Ghidra queries passed positive controls, source-content checks and cleanup. No game launch, input, runtime sample, process write or product change. No new candidate is justified. Continue source tracing in Iteration1261, then complete the mandatory C060 review; acceptance remains unmet.

Evidence: `evidence/product-iteration-1260.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1261, "iteration_id": "Iteration1261", "cycle_id": "RE-C060", "started_utc": "2026-10-26T19:38:39.704229+00:00"} -->

<!-- re-report {"iteration": 1261, "iteration_id": "Iteration1261", "cycle_id": "RE-C060", "outcome": "partial", "body_sha256": "ed7ad263edcc9d134c484f62a9f2c4dc7a91242c7c9125fe73be11f342ecdccd"} -->
# Iteration1261 — RE-C060 r4/G1 — PARTIAL

Recovered the existing Iteration1261 begin at `2026-10-26T19:38:39.704229+00:00`; no duplicate start was created. Read-only Client.dll Ghidra tracing followed the helpers reached from the input-service `0x2b` branch. `FUN_120525bc` enqueues several UI event classes through `FUN_1203f6c8`; its decompilation contains no literal `0x27` and does not establish the ordinary producer for event `[3,0x27]`. The adjacent direct helpers `FUN_1204c7ac` and `FUN_120506e0` likewise did not establish that event: the latter's visible queue calls use event class `1` and values `0x32`/`0x34`. These are bounded inspected paths, not a complete producer census; computed/deferred behavior and other sources remain possible.

The 0x2b input branch's helper chain therefore does not recover the pause event identity or connect the delivered Escape scan code to it. The Server.dll GameClock update caller/gate remains unresolved. No new source-backed ordinary candidate justifies a native runtime attempt. No game launch, input, runtime sample, product/test/configuration change or process write occurred.

All three read-only Ghidra project-copy queries passed their positive-control, source-content integrity and disposable cleanup checks. This is the second and final start in the active N=2 interval (baseline1259); mandatory independent review is due before any next RE start. Native pause/resume and intended-consumer acceptance remain unmet.

Evidence: `evidence/product-iteration-1261.json`.

Artifacts: `runs/iteration1261-c060-client-2b-helper/run-manifest.json`; `runs/iteration1261-c060-client-2b-helper/query-ghidra.log`; `runs/iteration1261-c060-client-2b-helper/query-script.log`; `runs/iteration1261-c060-client-2b-helper/query-console.log`; `runs/iteration1261-c060-client-2b-helper-a/run-manifest.json`; `runs/iteration1261-c060-client-2b-helper-a/query-ghidra.log`; `runs/iteration1261-c060-client-2b-helper-b/run-manifest.json`; `runs/iteration1261-c060-client-2b-helper-b/query-ghidra.log`.
<!-- /re-report -->
