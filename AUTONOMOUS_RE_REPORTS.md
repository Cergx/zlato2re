<!-- re-reports {"cycle_id":"RE-C046","revision":3,"review_baseline":1153,"N":3} -->

# Active autonomous RE iteration reports

RE-C046r1/G2,N4,baseline/review1146,new0/4,cycle0/10,firstunused1147,
reviewby1150 or standing early criteria. One native-backed ordinary active
DIRECT-route destination replacement and rejected-second-command continuity.
No route-domain widening,C044 crossing repair or C045 trigger continuation.
Zero substantive C046 starts;transition/reporter operations consume no start.

C045 CLOSED PARTIAL finalr4/G3,acceptance_met:false,1137–1146=10/10;
all ten PARTIAL canonical reports,no unfinished/failed/interrupted IDs;
original baseline1136,final review1143/N3,final interval1144–1146=3/3.
No executable removal/live-owner/UI/causal continuation. Ordinary P387 trigger/
lifecycle remains UNKNOWN,not impossible. Original outcome parked,no r5.

Final C045r4 plan and ALL ten starts/reports archived VERBATIM,byte equality,
canonical body hashes,closure and successor verified BEFORE this reset:
reviews/archive/RE-C045/task-plan-r4.md
reviews/archive/RE-C045/iteration-reports.md
reviews/archive/RE-C045/closure.json
reviews/archive/RE-C045/pre-reset-verification.json
The archived stale7/10/firstunused1144 prose is reconciled by actual markers
and closure,not overwritten. Prior revision closures remain cycle_closed:false.
Review:reviews/review-RE-C045-r4.md.
Recovery:reviews/transitions/RE-C045-to-RE-C046.pre-transition.json.
Ready transition LAST:reviews/transitions/RE-C045-to-RE-C046.json.
Reporter inputs:reviews/archive/RE-C045/reporter-inputs.json.

Default verifies bridge role/definition identity/success/actual usage/result,
verify-transition,aligns factual STATE/sole NEXT,then activate/status. Dispatch
ONE fresh existing OMP @task re-results-reporter for C045;wait/verify unique
complete result before reported --cycle RE-C045 and any1147 substantive begin.
No reporter for earlier in-cycle revisions or repeated C044 reporting.
Reviewer does not activate,acknowledge,begin,run RE/runtime/tests/builds,
delegate,stage or commit. Factual STATE high-water1146 stays unchanged.
Historical C0421122 stays interrupted;C043 completed;older closures unchanged.
UA-C023-ATTACH optional/dormant;UA-OMO-VERSION fulfilled. No user-only blocker.
Shared STOP,sole-primary ownership,standing authorization and role routes stand.

<!-- re-start {"iteration": 1147, "iteration_id": "Iteration1147", "cycle_id": "RE-C046", "started_utc": "2026-10-23T15:42:38.842909+00:00"} -->

<!-- re-report {"iteration": 1147, "iteration_id": "Iteration1147", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "d23a359f75489a8e943b3f4e2e382e5e72aa5cd0d0f9879def622cca74ffcf9e"} -->
# Iteration1147 — RE-C046 r1/G2 — PARTIAL

Start recorded once at `2026-10-23T15:42:38.842909+00:00`. This is a retained-evidence contract audit; no native game was launched and no production/runtime input was changed.

## Finding: retained ordinary active replacement is a complete direct-route native case

`runs/movement756-ground-only/observe.py:32-73` implements the captured input gate: `require_moving` checks native server `action == 4` before mouse-down; the cursor-world gate confirms the selected target; one mouse-down and mouse-up are sent with a 0.35-second hold; the post-capture requires the requested destination and exactly one direct path cell.

For the retained `mid-retarget` target `[73,81]`:

- The selected client entity is ID1. Camera fields are `[176,265,44,66]`; target world pixel `[882,733]` maps to client `[706,468]`. The client pending-command packet changes from `[0,0,0,0]` to `[1,882,733,0]` during the down phase. This is positive input-delivery evidence, not merely a destination setter call.
- The native pre-down state is active (`action=4`), with old destination `[57,69]`, current cell `[70,78]`, one path cell `[[57,69]]`, `path_count=1`, `path_remaining=0`, tick/global clocks `88614/88643`, tick interval 53 ms, heading 13, `turn_sign=0`, `turn_target=13`, `turn_complete=1`, and captured previous/next floats. The old route is still in flight, far from its target.
- In `evidence/scenarios/slot1-rl5-repeated-movement.json`, the pre-command sample at tick/global clocks `88667/88676` still has action 4, destination `[57,69]`, world `[837,708]`, and float `[837.8135375976562,708.1450805664062]`. The replacement target is `[73,81]`; the first post-command sample at `88701/88709` retains the same published world/float while the ongoing clock advances through the 34-ms turn interval, changes the destination/path to `[73,81]`, reverses velocity to `[4.927443504333496,2.7374684810638428]`, and starts the turn (`heading=12`, `animation=255`, tick interval 34 ms). This distinguishes a pre-arrival replacement from a later command after the old route settled.
- The captured direct trajectory ends at tick/global clocks `89503/89527`, world `[882,732]`, float `[882.160400390625,732.782470703125]`, zero velocity, idle action 0, and destination `[73,81]`. The retained port comparison reports all 19/19 position, velocity, heading, clock, phase, and arrival states exact.
- The retained real RL_5 viewer run records a moving retarget holding the current float while turning, then arrival. Its `retarget-arrived` observation identifies entity1, destination `[73,81]`, and `moving=false`.

The production path is `replay/input_play.py::on_ground_click` → `GroundMovement.command_screen`; `movement_tick` advances the same model and refreshes the viewer. The existing exact test `test_native_retarget_and_post_arrival_return_match_complete_direct_windows` replays the captured direct windows from one sampled checkpoint, and `test_rejected_retarget_preserves_active_destination_and_motion` covers a bounded rejected command. Both were run against current code: **2 tests passed**.

## Boundaries and remaining C046 acceptance

The native record exposes `current_cell`, `path_count`, `path_remaining`, `path_cells`, previous/next floats, heading/turn fields, and processed clocks. It does not expose a separate native `route_index` or the port-only `_cell_pending` flag; do not equate `path_remaining` with `route_index` or invent a mapping. The existing `Iteration1013` rejection harness compares all 20 mover fields at scales 1 and 2 through the actual Tk ground-click binding, but that rejection is PORT_ONLY and is not followed by a same-session valid active retry. Neither that result nor the retained accepted native case closes the C046 consumer matrix.

Still required on one pinned final revision: actual Tk acceptance at both realized scales for active replacement and arrival, active unsupported-target refusal with full-state preservation and a valid same-session retry, a replacement-connection ablation/restoration, required-input-file loader refusal and byte-exact restoration/retry, and subsequent current-camera input with attributable captures. No route-domain expansion.

## Verification and accounting

- `python tests/test_ground_movement.py TestGroundMovement.test_native_retarget_and_post_arrival_return_match_complete_direct_windows TestGroundMovement.test_rejected_retarget_preserves_active_destination_and_motion` — **2 tests passed**.
- Reused native and Tk evidence: `runs/movement756-ground-only/`, `evidence/scenarios/slot1-rl5-repeated-movement.json`, `runs/movement756-viewer/`, and `runs/iteration1013-return-recovery/`. This iteration did not recapture or rerun those historical sessions.
- No production/test code or game runtime changed. C046 remains open; acceptance is unmet. Iteration1147 is start 1/4 since review1146 and 1/10 in C046. Continue with the existing next iteration only after this start is durably finished; review remains due by1150.
<!-- /re-report -->

<!-- re-start {"iteration": 1148, "iteration_id": "Iteration1148", "cycle_id": "RE-C046", "started_utc": "2026-10-23T16:08:57.527318+00:00"} -->

<!-- re-report {"iteration": 1148, "iteration_id": "Iteration1148", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "755dc0c792e06e0360a118a5ab2b69b87699e9b3fe099677385a77fd194ef160"} -->
# Iteration1148 — RE-C046 r1/G2 — PARTIAL

The existing Iteration1148 begin was resumed; no duplicate begin was created. Start recorded once at `2026-10-23T16:08:57.527318+00:00`.

## Bounded real-Tk attempt

Built a scale-selectable harness from `runs/iteration1126-scale1-visible-refusal/viewer_verify.py`, pinned the configured modules, scenario/occupancy files, pak inputs, native retarget observation and harness hashes, and compile-checked it with `ast.parse`. The actual `replay.input_play --play rl_5` Tk consumer ran at realized scale 1, viewport `1024×768`, using `Tk Label.event_generate` through the viewer's ordinary ground-click binding. The initial desktop capture shows the RL_5 scene and controls. No native game was launched; no production or test code changed.

The first ordinary click to `[57,69]` was accepted. The consumer chose route `[[63,77],[57,69],[57,69]]`, not the native-backed direct route needed for this milestone. The harness waited 8 seconds for the expected in-flight cell `[70,78]`; the actor instead reached `[57,69]` and settled (`moving=false`, `turning=false`, `route_index=2`, no route error). No second click was sent, so no active replacement was observed. Scale 2 was not run against this mismatched input. The failure is scoped to this viewer snapshot/input; it does not refute the retained native direct-route case or C046 behavior generally.

The run recorded `clean_exit=false` with one harness assertion and captured the final state in `viewer-scale1/viewer-result.json`. The callback-hook self-check passed, per-phase callback tracebacks were empty, and source/harness identities remained unchanged. The harness destroyed Tk on the assertion path; ordinary Quit was not reached. C046 acceptance remains unmet.

## Verification and accounting

- Scale 1 result: `runs/iteration1148-c046-active-replacement/viewer-scale1/viewer-result.json`; initial desktop capture and renderer outputs are retained in the same directory.
- Harness lineage/build: `runs/iteration1148-c046-active-replacement/build_harness.py`, `viewer_verify.py`, and `build-manifest.json`.
- Before finish: C046 starts `2/4` since review1146 and `2/10` in-cycle; Iteration1148 was the sole unfinished start. Reporting/review are not pending.
- Outcome PARTIAL; cycle remains open, acceptance remains false. Next start is1149; first task is to identify the exact existing viewer input/snapshot that reproduces the native-backed direct route, without expanding route scope. Review remains due by1150.
<!-- /re-report -->

<!-- re-start {"iteration": 1149, "iteration_id": "Iteration1149", "cycle_id": "RE-C046", "started_utc": "2026-10-23T16:39:11.066126+00:00"} -->

<!-- re-report {"iteration": 1149, "iteration_id": "Iteration1149", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "4d22072372da1e1900056890a9a09995b093d7862c0ee3e74677971c95284de5"} -->
# Iteration1149 — RE-C046 r1/G2 — PARTIAL

Start recorded exactly once at `2026-10-23T16:39:11.066126+00:00`; Iteration1149 was recovered from its existing begin. No native game was launched and no production or test code changed.

## Corrected real-Tk active-replacement attempt

The first real-Tk scale-1 run used the explicit complete occupancy snapshot `movement759-original-raw-command` and accepted the ordinary click to `[57,69]`; its old route was direct `[[57,69],[57,69]]`. It timed out at the 8-second pre-replacement gate and settled at `[57,69]` without sending a replacement click. The failure was the gate's requirement that the **port** `current_cell` equal the native-reported `[70,78]`, not a route mismatch: the first run ended `clean_exit=false` with one harness assertion and is retained at `runs/iteration1149-c046-direct-snapshot/viewer-scale1/viewer-result.json`.

A deterministic step-through of the same movement code/snapshot reached the retained native float `[837.8135375976562,708.1450805664062]`, velocity `[-4.909616947174072,-2.761659622192383]`, heading `13`, tick `53`, active old destination `[57,69]`, and the direct old route, while the port reported `current_cell=[69,78]`. The native `mid-retarget` record reports `[70,78]`. The cause/equivalence of this current-cell difference remains unresolved; neither value was coerced. The selected occupancy snapshot is from `runs/movement759-original-raw-route`, not the same captured raw frame as the retained native mid-retarget observation. Its direct route from port cell `[69,78]` to replacement `[73,81]` was independently checked.

A separate corrected harness was built in `runs/iteration1149-c046-direct-snapshot-v2/`; its gate preserves both cell values and requires the exact published float/velocity/heading/tick, active old destination and direct old route. The corrected harness drove the actual RL_5 Tk consumer at scales 1 and 2 through the ordinary ground-click binding. Both runs exited cleanly with zero errors and unchanged source/harness identities. Each accepted the first click to `[57,69]`, then sent the replacement click to `[73,81]` while moving. The replacement changed destination/route and reversed velocity to `[4.927443504333496,2.7374684810638428]` while published world and float remained unchanged; the actor turned, resumed movement and arrived at world `[882,732]`, float `[882.160400390625,732.782470703125]`, destination/current cell `[73,81]`, `moving=false`. Scale 1 recorded 3 turn-hold samples, 8 distinct moving-world samples and 20 pixel-reconstruction samples with 0 mismatches. Scale 2 recorded 5, 10 and 26 respectively, also with 0 mismatches. Result JSON and screenshots are retained under each `viewer-scale*-attempt02/` directory.

## Limits and accounting

This proves the port consumer's direct active-replacement-and-arrival behavior for the selected snapshot at both scales. It does **not** establish equivalence of native and port `current_cell`, identity of the separate occupancy snapshot with the native retarget frame, or native runtime behavior. C046 acceptance remains unmet: active refusal/continuity/retry, replacement ablation/restoration, required-input refusal/restoration/retry and subsequent current-camera input remain open.

Before finish, workflow status showed RE-C046 r1/G2, baseline1146, N=4, three unique starts (`3/4` since review; `3/10` cycle), Iteration1149 unfinished and next1150, with no pending review/reporting. Finish Iteration1149 PARTIAL; keep the cycle open, acceptance false, and review due by1150. No cycle transition or reporting dispatch is warranted.
<!-- /re-report -->

<!-- re-start {"iteration": 1150, "iteration_id": "Iteration1150", "cycle_id": "RE-C046", "started_utc": "2026-10-23T17:12:06.244826+00:00"} -->

<!-- re-report {"iteration": 1150, "iteration_id": "Iteration1150", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "f79b92fa554d96d8fce75a19394f4505ae8401c2a658fa1ccb44ed8cd956c698"} -->
# Iteration1150 — RE-C046 r1/G2 — PARTIAL

The existing begin was recovered; no duplicate start was recorded. Start timestamp: `2026-10-23T17:12:06.244826+00:00`. The iteration is the fourth start after review1146 and the fourth unique start in C046. No native game was launched; production movement code was unchanged.

## Active refusal, continuity, and valid retry in the real Tk consumer

Built the scale-selectable consumer harness from `runs/iteration1149-c046-direct-snapshot-v2/viewer_verify.py`, pinned its inputs and output root in `build-manifest.json`, and ran the actual `replay.input_play --play rl_5` Tk consumer at realized scales 1 and 2. Commands used `Tk Label.event_generate` through the ordinary RL_5 ground-click binding. Both runs completed with `errors=[]`, no callback tracebacks, clean Quit, unchanged source identity, and unchanged harness identity.

At both scales, the initial direct command to `[57,69]` was accepted. At the retained exact native mid-retarget float/velocity/heading/tick, native `current_cell=[70,78]` and port `current_cell=[69,78]`; this discrepancy is preserved and not explained. The port remained actively moving on destination `[57,69]` and route `[[57,69],[57,69]]`.

The refusal target was `[76,76]`: the pinned `movement759-original-raw-command` occupancy snapshot assigns that cell to entity2, and `direct_route` returns `None`. The ordinary click was refused at both scales. All recorded mover state remained unchanged at the command boundary, including destination, route/index/retry, float, velocity, tick clock, heading, movement/turn state, cell fields, camera, and world position; `tick_calls` also remained unchanged at the click. Only the refusal error changed. The actual Tk surface showed the unsupported-target status. After the refusal, the old route continued: the actor's float/world and processed clock advanced while destination and route remained `[57,69]`.

A same-session direct retry to `[73,81]` was accepted while the old route was still active at both scales. At input, published world/float and tick clock remained unchanged; the route/destination changed, turning and movement continued, and the actor arrived at `[73,81]`. Pixel reconstruction reported 24 checked samples and 0 mismatches at scale1, and 27 checked samples and 0 mismatches at scale2. Arrival floats were `[881.902587890625,733.131591796875]` and `[881.574462890625,733.566162109375]`, respectively.

Target choice is evidence-based: the tempting `[58,68]` entry in `slot1-rl5-terrain-detours.json` is explicitly an `accepted_native_command=true` from start cell `[73,81]`; it is not an unsupported-target refusal. The selected `[76,76]` target is an occupied-cell refusal in the exact pinned occupancy snapshot. The harness and manifest therefore retain `[76,76]` rather than relabeling an accepted native route as unsupported.

## Verification, limits, and accounting

- `python tests/test_ground_movement.py TestGroundMovement.test_native_occupied_retarget_refusal_preserves_active_route_and_allows_direct_retry` — **1 test passed**. The regression verifies active occupied-target refusal preserves mover state, old motion continues, and a valid direct retry arrives.
- Scale1 result: `runs/iteration1150-c046-active-refusal-retry/viewer-scale1-attempt01/viewer-result.json`; screenshots include `02-c046-refusal-command.png`, `03-c046-refusal-continuity.png`, `04-c046-valid-retry-command.png`, and `05-c046-valid-retry-arrival.png`.
- Scale2 result and corresponding screenshots: `runs/iteration1150-c046-active-refusal-retry/viewer-scale2-attempt01/`.
- Harness/build identity and pinned inputs: `runs/iteration1150-c046-active-refusal-retry/build-manifest.json`, `build_harness.py`, and `viewer_verify.py`.
- Related evidence: `evidence/scenarios/slot1-rl5-repeated-movement.json#mid-retarget` and `evidence/scenarios/slot1-rl5-terrain-detours.json` (the admitted raw occupancy snapshot and accepted `[58,68]` native command).

This closes the selected real-Tk active-refusal/continuity/retry case at two scales only. It does not establish native/port `current_cell` equivalence or that the occupancy snapshot is the exact raw frame of the native mid-retarget observation. Replacement-connection ablation/restoration, required-input refusal/restoration/retry, and subsequent current-camera input remain open. C046 acceptance remains unmet; the cycle is not closed and no reporting is due. Outcome PARTIAL; review is due at the four-start interval boundary after this iteration is finished.
<!-- /re-report -->

<!-- re-start {"iteration": 1151, "iteration_id": "Iteration1151", "cycle_id": "RE-C046", "started_utc": "2026-10-23T17:43:50.370122+00:00"} -->

<!-- re-report {"iteration": 1151, "iteration_id": "Iteration1151", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "057b1295ffa3be8e3ca1c3a3693cff070797c9189b223854904dc16fd66cd837"} -->
Started exactly once at `2026-10-23T17:43:50.370122+00:00`; outcome PARTIAL. Reused the retained native `mid-retarget` command-time capture: entity1 was selected and moving on direct destination `[57,69]`; the ordinary target was `[73,81]`. Native `current_cell=[70,78]` while the port sample at the same float had `[69,78]`. Both native samples align `current_cell` with the grid of `previous_float`. The bounded Server.dll step sequence at `0x14020313–0x140203C1` conditionally commits candidate cells `+0x4f4/+0x4f8` to `+0x604/+0x608` under flag `+0x560`, then derives a later candidate from movement floats. This explains the sampled sequencing difference; it does not establish global cell equivalence.

A reproducible offline `NativeRouteWorld` check used the exact native-frame actor cells plus the recovered 3x3 footprint and static terrain. Both start cells `[70,78]` and `[69,78]` returned the same direct route to `[73,81]`; the native post-command sample also records destination `[73,81]`. Raw native occupancy, pending fields, and route-index mapping remain uncaptured; no obstacle-adjacent equivalence is claimed. The probe passed from `C:\Windows\Temp` and wrote only under `runs/` after correcting an initial list/tuple assertion mismatch. No production/test change or native game runtime. C046 acceptance remains false. Next: original single-pin two-scale Tk matrix, beginning with readable scale-1 refusal, then replacement ablation/restoration, required-file refusal/restore/retry, and current-camera input. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1152, "iteration_id": "Iteration1152", "cycle_id": "RE-C046", "started_utc": "2026-10-23T18:08:15.145186+00:00"} -->

<!-- re-report {"iteration": 1152, "iteration_id": "Iteration1152", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "ed332fefc4184f54606af42be598b6691da759bd2db47cdfd6a43e08d1008f2e"} -->
Started exactly once at `2026-10-23T18:08:15.145186+00:00`; outcome PARTIAL.

The pinned real-Tk RL_5 harness (`47ac61c1…958f4`) used `movement759-original-raw-command` at scales 1 (`1024×768`) and 2 (`512×384`). Both runs had `clean_exit=true`, `errors=[]`, unchanged source identity and empty temporary working directories. At both scales, the active occupied-target refusal `[76,76]` showed the refusal status in a paired scene/status capture; refusal-boundary mover state was unchanged and the original route `[57,69]` continued. A same-session retry `[73,81]` was accepted while moving, replaced the route without a published-world/float jump, and arrived. Pixel reconstruction checked 30/33 samples with zero mismatches. The window was restored before route continuation.

The first scale-1 harness stopped at an unrelated Quit-visibility assertion (`[0,0,1,1]`); the corrected harness records visibility separately. Scale-1 Quit visibility remains unproven in the status frame; scale 2 showed it, and both ordinary Quit callbacks completed without traceback. Camera stayed `[176,294]`; no post-camera-change input, replacement ablation, or required-file refusal/restoration was tested. No production/test code or native game runtime changed. C046 acceptance remains false. See `evidence/product-iteration-1152.json` and `runs/iteration1152-c046-refusal-visibility-r2/`.

C046 starts: 6/10; starts since review1150: 2/3; review due by1153; next iteration1153. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1153, "iteration_id": "Iteration1153", "cycle_id": "RE-C046", "started_utc": "2026-10-23T18:42:53.295249+00:00"} -->

<!-- re-report {"iteration": 1153, "iteration_id": "Iteration1153", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "c61ddfc3cdc322d9a304801a86c1caa6d1757689a711218c83686972967180ea"} -->
Started exactly once at `2026-10-23T18:42:53.295249+00:00`; outcome PARTIAL. The retained real-Tk RL_5 harness used `movement759-original-raw-command` at 1024×768 and 512×384. Both runs reproduced occupied-target refusal `[76,76]`, continuation of the original `[57,69]` route, and valid retry/arrival at `[73,81]`.

The real `Pan view down` control changed the PORT_ONLY camera `[176,294]`→`[176,310]`. An actual ground-bind click at full-resolution point `[730,450]` resolved to `[75,84]` with the changed camera; the pre-pan camera would map it to `[75,82]`. Both scales accepted and arrived at `[75,84]`; display-pixel reconstruction had zero mismatches (6/10 post-pan samples). Clean exits, unchanged source/harness identities, and empty temporary working directories were recorded.

The first scale-2 harness attempt failed only because it assumed world position could not advance during Tk idle processing; the actual scheduled tick advanced after the accepted click. The corrected harness removed that invalid no-op assumption and passed both scales. No production movement code or native game changed; no native camera parity is claimed. Replacement-connection ablation/restoration and required-file refusal/byte-exact restoration/ordinary retry remain open; C046 acceptance remains false. Next: obtain the due `@slow` review decision before starting 1154. Tool wall time 7.27s/7.15s; model usage unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1154, "iteration_id": "Iteration1154", "cycle_id": "RE-C046", "started_utc": "2026-10-23T19:12:57.402569+00:00"} -->

<!-- re-report {"iteration": 1154, "iteration_id": "Iteration1154", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "6d93311970953af601782b750c09647a503ad1f68154b3458695e0b32473606e"} -->
Iteration1154 (RE-C046 r3/G2) PARTIAL. The actual Tk ground bind exercised a connection-only active-command ablation at scales1/2. While the original [57,69] route was moving, the ablated second input did not publish replacement [73,81] and the old route remained active. After restoration, scale1's ordinary same-session retry replaced the destination with [73,81]; its run then failed before arrival verification because the harness read `tick_calls` from `active_state`, where it is not stored. On scale2, the restored generated click left destination [57,69]; cause unknown and no retry success is claimed. Initial corrected-wait runs also exposed a tuple/list comparison error. A corrected harness records both defects and was not rerun; no production behavior changed. No native game, required-file refusal/restoration, or final full two-scale matrix. C046 acceptance remains false. See `evidence/product-iteration-1154.json`, `runs/iteration1154-c046-replacement-ablation/`, and commit evidence after close. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1155, "iteration_id": "Iteration1155", "cycle_id": "RE-C046", "started_utc": "2026-10-23T19:25:37.034005+00:00"} -->

<!-- re-report {"iteration": 1155, "iteration_id": "Iteration1155", "cycle_id": "RE-C046", "outcome": "partial", "body_sha256": "c8b94c78336a959ae0fd0f36d75beeba3332fdd51774a8a8cba0ba518a8e16c6"} -->
Iteration1155 (RE-C046 r3/G2) was PARTIAL. The repaired retained real-Tk harness completed active-command replacement-only ablation and same-session restoration/retry at 1024x768 and 512x384. During movement to [57,69], ablated click [73,81] left the old route/destination active. Restoring the command seam let the actual ground bind invoke `command_screen`, accept replacement [73,81], and arrive there at both scales. Both Tk runs exited cleanly with no callback errors and zero sampled pixel-reconstruction mismatches. This closes only the connection-only retry/arrival arm; actual required-file refusal, byte-exact same-path restoration/ordinary retry, and the final one-pin two-scale matrix remain open. No executable production behavior or native-game finding changed; C046 acceptance remains false. Evidence: `evidence/product-iteration-1155.json`; run: `runs/iteration1155-c046-retry-observer/`; harness SHA256 `64997ea0ea20fdf3676c5a8fde063bb738fdcdc828552f356a4bb10540df2384`. Usage unavailable; no specialist dispatch.
<!-- /re-report -->

<!-- re-start {"iteration": 1156, "iteration_id": "Iteration1156", "cycle_id": "RE-C046", "started_utc": "2026-10-23T19:31:53.175361+00:00"} -->

<!-- re-report {"iteration": 1156, "iteration_id": "Iteration1156", "cycle_id": "RE-C046", "outcome": "interrupted", "body_sha256": "a5cacaad8d52ca7bb166d2ae72c75c8a89b67b4420834e9747c93270bb5203c6"} -->
Iteration1156 (RE-C046 r3/G2) was INTERRUPTED at the N=3 review boundary after the 10th and final allowed cycle start. On one scale-1 project-local scenario copy, the ordinary `replay.input_play.main --play rl_5` path with `slot1-rl5-terrain-detours.json` absent raised `FileNotFoundError` in `NativeRouteWorld.load_native_occupancy` called from `GroundMovement.__init__`, before Tk construction. The probe verified the exception filename; the same path was restored byte-exact to the source SHA-256. The parent runner then failed its own escaped-path string assertion before saving the refusal record; no scale-2 probe or real-Tk phases ran. The mandatory review is now due at 10/10 starts, so no further C046 work is permitted before the reviewer’s honest close/reselection decision. No production or native-game change. C046 acceptance remains unmet. See `evidence/product-iteration-1156.json` and `runs/iteration1156-c046-final-matrix/`. Usage unavailable.
<!-- /re-report -->
