<!-- re-reports {"cycle_id":"RE-C059","revision":3,"review_baseline":1250,"N":3} -->

# Active autonomous RE iteration reports

RE-C059r1/G1,N4,baseline/review1245,zero starts/reports; first unused1246,
review by1249 or a standing early criterion. Selected successor awaits default
transition activation and ONE verified closed-C058 reporter before substantive RE.
Native-backed numbered-reply keyboard input -> existing generated Kotar choice/
owner/Journal consumer. Native key mapping UNKNOWN; numbered labels are not proof.
This is not C058 restart/refusal/visibility acceptance repair or a new driver.

C058 CLOSED PARTIAL finalr3/G1,acceptance_met:false,project_complete:false.
ALL ten canonical starts1236–1245 preserved: nine PARTIAL and COMPLETED1245,
no unfinished IDs; intervals4+3+3,original baseline1235,final review1242/N3.
Final restored scale1 detail and replacement control/restoration are supported;
required packaged-input refusal image absent at both scales. No extension.
Final plan/reports archived VERBATIM BEFORE reset under reviews/archive/RE-C058/;
closure.json reconciles stale planning snapshots and preserves canonical bodies.
Review:reviews/review-RE-C058-r3.md.
Ready receipt:reviews/transitions/RE-C058-to-RE-C059.json.
Required closed-cycle reporter input:reviews/archive/RE-C058/reporter-inputs.json.
Default verifies actual bridge/agent_id and transition, aligns STATE/sole NEXT
at1245, activates, verifies ONE fresh @task C058 result, acknowledges reporting,
and rechecks live STOP/mode/single-primary/accounting gates before1246.
C056 remains PARTIAL;other parked verdicts unchanged;project incomplete.

<!-- re-start {"iteration": 1246, "iteration_id": "Iteration1246", "cycle_id": "RE-C059", "started_utc": "2026-10-26T03:34:13.677761+00:00"} -->

<!-- re-report {"iteration": 1246, "iteration_id": "Iteration1246", "cycle_id": "RE-C059", "outcome": "completed", "body_sha256": "c84114acb2632de954c5cb20f53efe3a70493370f9f3690178660fa71eee9230"} -->
# Iteration1246 — completed

Resumed the existing C059 start recorded once at `2026-10-26T03:34:13.677761+00:00`; no duplicate begin. Milestone: bounded native top-row digit selection on current Kotar dialogue pages.

The configured base `GoldenLand.ini` binds `DIK_1` to `vk_dlghot_1` and `DIK_2` to `vk_dlghot_2`. The observer sent scan codes `0x02` and `0x03` through `SendInput` with one press/release each, gated on the live foreground game HWND, current page, same-session Kotar identity and read-only named values.

- Before `DIK_1`, the screenshot showed only `1. Я слушаю.`; `LastPhrase` and `LastAnswer` were stable at `0.0`. The exact row pixel region matched the retained positive screenshot (MAD `0.0`) and differed from the setup negative (MAD `82.6644`). After `DIK_1`, the visible current page showed two replies; stable `LastPhrase`/`LastAnswer` changed to `16546`/`13649` in the same PID. Client entity ID2 `Верховный Жрец Котар` remained uniquely joined to Server actor key2 `L1_3.P1_Kotar`.
- The two-choice page was visually rechecked before `DIK_2`; the screenshot SHA-256 `a187ad3c8be2665f45148284f80ad974404a26637d9df3d9ae29e279e2b8955c` was bound to the explicit approval containing both visible choice texts. The observer revalidated screenshot, named values, identity and foreground before sending one `DIK_2` press/release. Kotar's visible reply advanced to `Перемены эти прошли не сразу...`; stable `LastPhrase`/`LastAnswer` changed to `12711`/`12717` in the same PID. The post-input read-only sample still joined Client ID2 to Server actor key2.

The successful run completed all four planned setup/input steps. HKCU was restored, the disposable work tree reset with baseline hashes matching, no external writes or cleanup errors were recorded, and no game/DXWnd process remained. An earlier generic attempt failed before input on invalid HWND; a first derived-observer attempt failed during path setup before launch. The observer was derived from the retained Iteration934 source, corrected, and the bounded run then completed; no repeated blind input was sent.

Evidence: `evidence/product-iteration-1246.json`, `runs/iteration1246-c059-kotar-digit/observation.json`, the four directly inspected screenshots, and `runs/20261026T040108.209323Z-input-1142ca68/manifest.json`.

This completes only the native input milestone. No production/viewer code changed. Numpad input, serialized CScript node IDs, player-facing Tk integration, pointer-choice control and the remainder of C059 acceptance remain open; C059 and the whole project are not complete. Next planned work is integration of only the evidenced mapping under the active task plan.
<!-- /re-report -->

<!-- re-start {"iteration": 1247, "iteration_id": "Iteration1247", "cycle_id": "RE-C059", "started_utc": "2026-10-26T04:15:43.306770+00:00"} -->

<!-- re-report {"iteration": 1247, "iteration_id": "Iteration1247", "cycle_id": "RE-C059", "outcome": "completed", "body_sha256": "741518acd71463fbff05d07a9018ffd05598b77f95bbc653f2bd5192fee3b3e3"} -->
# Iteration1247 — completed

Recovered the unique C059 begin at `2026-10-26T04:15:43.306770+00:00`; no duplicate begin. Completed the bounded integration milestone: fitted L1_3 calculated Kotar choices accept unmodified top-row Tk keysyms `1` and `2`, labelled `PORT_ONLY`, mapped to the current displayed selectable row. Dispatch uses the existing choice callback and current callback epoch. Existing pointer buttons remain available; no private state seeding, hidden fallback, second choice engine, numpad mapping, or native callback claim.

The keyboard path is gated to the current visible calculated Kotar page with an admitted index, synchronized active presentation/delivery, and no walking, inventory, scene change, completion state, or secondary window. Modifier, editable-focus, secondary-window, unavailable-row, held-repeat, and stale-callback cases fail closed. The README documents these exact contexts and the limits.

**Checks.** `py_compile` succeeded; `tests/test_dialogue_keyboard_choices.py` passed 4/4, `tests/test_dialogue_viewer_pages.py` passed 2/2, and `tests/test_journal_hud.py` passed 10/10. The retained real-Tk scale1 PORT_ONLY smoke in `runs/iteration1247-c059-numbered-dialogue/attempt2/` passed. It exercised refusal of an unavailable digit, editable and secondary-window focus, held repeat and stale callback epoch; key 1 selected current row 13649 and key 2, after release, selected current row 12717 through the existing callback. The pointer control's existing callback was exercised with `Button.invoke()` only, not physical pointer input. `summary.json` reports `PASS` and `native_game_launched:false`; retained screenshots were directly inspected.

The first smoke attempt failed with `NameError` after the choice handler lost its local page binding. The binding was restored and a separate attempt2 run passed without overwriting the earlier artifacts. Iteration1246's native `DIK_1`/`DIK_2` observations remain in `evidence/product-iteration-1246.json`; this iteration tested Tk-generated keysyms only.

Evidence: `evidence/product-iteration-1247.json`. Scale2 and actual Win32 keyboard input, physical/scan-code/layout parity, the longer owner/quest/diary/Journal route, keyboard-edge ablation/restoration and the full consumer acceptance matrix remain open. No native callback/wire semantics or native actor admission are claimed. This completes only the integration milestone: RE-C059 remains open and the whole project remains incomplete.
<!-- /re-report -->

<!-- re-start {"iteration": 1248, "iteration_id": "Iteration1248", "cycle_id": "RE-C059", "started_utc": "2026-10-26T04:45:11.788945+00:00"} -->

<!-- re-report {"iteration": 1248, "iteration_id": "Iteration1248", "cycle_id": "RE-C059", "outcome": "completed", "body_sha256": "308f363682a47776c137e7514d92dda96f27014e5fb238fd2d2ee2b870e64ab3"} -->
# Iteration1248 — completed

Recovered the unique begin at `2026-10-26T04:45:11.788945+00:00`; no duplicate begin. Completed the planned bounded real-Tk consumer milestone on frozen C059 revision `54c61e9`. No GoldenLand or DXWnd process was launched.

**Acceptance.** `runs/iteration1248-c059-input-consumer/attempt7/manifest.json` reports `pass` for serial requested scales1/2. Actual Win32 `SendInput` top-row scan code `0x02` selected current generated Kotar row `0x3551` through the ordinary Tk choice consumer at both scales and displayed the independently supported next page. The remaining route used existing pointer choices as a positive control; after a single `<Key>` binding ablation, key1 had no effect while pointer selection of the same current row `0x31B4` still worked. The exact original Tcl binding and `on_key` callable were restored; a released/repressed key selected the current farewell row `0x3583`.

No-current-page key1, out-of-range key3, editable-Entry key1, secondary-Toplevel key1, and a stale old-page callback were refused without a dialogue-state change. The route settled with one current-owner item reference1019, no pending quest registration, and diary root482 dated 11.05.1124 with child483. Actual J opened and reopened the visible matching Journal entry. Both roots exited via visible Quit; the original foreground identity and cursor were restored, with no callback errors.

The attempt7 receipt pins the six production modules and the harness before/after, plus whole-file hashes for `levels.pak`, `scripts.pak`, `persons.pak`, `sdb.pak`, `items.pak`, `sounds.pak`, and `engineres.pak` before/after each scale; all hashes match. The route is calculated PORT_ONLY Tk behavior. Native DIK_1/DIK_2 mapping remains separately evidenced by Iteration1246; Iteration1248 directly exercised key1 only. No native callback/wire semantics, actor admission, native diary behavior, or general keyboard parity is claimed.

Attempts1–5 failed for retained harness assertion/focus defects; attempt6 passed behavior but lacked full archive hashes. All remain preserved; attempt7 is the pinned pass. Evidence: `evidence/product-iteration-1248.json`, the attempt7 manifest and directly inspected scale1 next-page and scale1/scale2 Journal/refusal screenshots.

This completes Iteration1248's consumer milestone, not cycle closure. C059 remains open for the scheduled independent review; accounting is3/4 starts since review baseline1245, review due by1249. The whole project remains incomplete.
<!-- /re-report -->

<!-- re-start {"iteration": 1249, "iteration_id": "Iteration1249", "cycle_id": "RE-C059", "started_utc": "2026-10-26T11:56:29.941648+00:00"} -->


<!-- re-report {"iteration": 1249, "iteration_id": "Iteration1249", "cycle_id": "RE-C059", "outcome": "partial", "body_sha256": "3e1eb0846214630c70ee9b0b17d5d1fad47a168b873dfdca94d0435d09539968"} -->
# Iteration1249 — partial

Recovered the existing begin at `2026-10-26T11:56:29.941648+00:00`; no duplicate begin. The scale1 real-Tk route recorded actual Win32 top-row scan code `0x03` selecting current generated row `0x31AD` (digit2) and advancing to the visible second dialogue page. It then exercised the existing stale-callback refusal, key-edge ablation and exact restoration, physical pointer positive control, route continuation, farewell/key1, and settled calculated owner/quest/diary state.

The route failed the expected visible Journal check: after actual `J`, no Journal window appeared. The retained screenshot `attempt1/scale1-win32-digit-consumer/closed-after-settlement.png` shows the settled gameplay viewer, not the Journal. The harness exited failed and did not run scale2. Therefore this does not establish the full consumer acceptance or key2 at both scales. No blind repeat was sent.

The current harness still records selected-module pins and whole-file PAK hashes but not the full actual loaded source/input population. It also lacks observations for the existing clock polling/cancellation and attributable PORT_ONLY audio cleanup. These plan gates remain open. No GoldenLand or DXWnd process was launched; no production semantics or game-interaction presets changed.

Evidence: `evidence/product-iteration-1249.json`, `attempt1/manifest.json`, `attempt1/scale1-win32-digit-consumer-manifest.json`, and the directly inspected settled-state screenshot. C059 remains open; the whole project remains incomplete.
<!-- /re-report -->

<!-- re-start {"iteration": 1250, "iteration_id": "Iteration1250", "cycle_id": "RE-C059", "started_utc": "2026-10-26T12:16:51.496639+00:00"} -->

<!-- re-report {"iteration": 1250, "iteration_id": "Iteration1250", "cycle_id": "RE-C059", "outcome": "completed", "body_sha256": "bd0e175cb8d3e63aeb9c74278c2ab89f3bcb272ac920a8d77801bd67d3d38610"} -->
# Iteration1250 — completed

Recovered the unique begin at `2026-10-26T12:16:51.496639+00:00`; no duplicate begin. No GoldenLand game, DXWnd, or autonomous continuation was launched.

**Joined consumer acceptance.** The retained real-Tk run `attempt6/manifest.json` reports `pass` at serial requested scales1/2. Actual Win32 top-row key2 selected current generated row `0x31AD` on the evidenced two-row page and advanced to the visible next page at both scales. This is PORT_ONLY calculated viewer behavior; the separately retained Iteration1246 observation remains the native DIK_1/DIK_2 input contract. No native callback/wire or actor-admission claim is added.

Both routes exercised the ordinary pointer positive control, no-current-page/unavailable-digit/editable-focus/secondary-window/stale-callback refusals, and one root `<Key>` binding ablation. With that binding disconnected, key1 had no effect while the same pointer choice still worked. The exact original callback/binding was restored, and the released/repressed route continued. Each route reached the calculated current-owner item1019, drained quest registration, and diary root482 dated 11.05.1124 with child483; actual screenshots show the matching Journal opened and reopened by J.

**Inputs and teardown.** Dynamic project-module identities, host configuration, harness and configured archives remained unchanged before/after. Each scale captured 1,250 actual PAK read receipts; this is a read-event count, not 1,250 distinct resources or a whole-host census. Mainloop returned, root teardown, callback checks, cursor restoration and original foreground identity passed. The existing clock chain recorded scale1 106 scheduled/105 executed/`after#126` cancelled and scale2 108/107/`after#255` cancelled. The PORT_ONLY audio backend initialized and closed once per scale. All workers were collected and their run directories removed; five workers returned0 and the final explicitly closed worker returned1 on each scale. This is not a native audio-cancellation claim.

Attempts1–5 remain preserved: attempt1 failed before Tk on undefined `buttons`; attempt2 failed before route input on clock-observer recursion and also exposed missing `native_visible_text`; attempt3 ran scale1 but emitted no captured J event and did not open Journal; attempt4 failed before Tk because `_appearance_paks` was omitted; attempt5's Unicode SendInput yielded `??` keysyms and no Journal. Attempt6 is the successful retained run; earlier artifacts were not overwritten. Its Tk thread reported HKL `0x04090409` before/during/after J, so no layout change occurred in the successful route. The separate earlier Russian-layout diagnostic belongs to another probe and is not evidence that this run changed the layout.

Updated `replay/README.md` with the scale1/2 result and retained PORT_ONLY/native-layout/numpad limits. No product-code, test, game-preset, native runtime or role/model configuration changed.

Evidence: `evidence/product-iteration-1250.json`; `runs/iteration1250-c059-joined-observer/attempt6/` and its directly inspected key2 and Journal screenshots. The joined consumer acceptance outcome is achieved; C059 remains open pending the independent `@slow` review and its executable decision. The whole project remains incomplete.
<!-- /re-report -->

<!-- re-start {"iteration": 1251, "iteration_id": "Iteration1251", "cycle_id": "RE-C059", "started_utc": "2026-10-26T13:05:54.250303+00:00"} -->

<!-- re-report {"iteration": 1251, "iteration_id": "Iteration1251", "cycle_id": "RE-C059", "outcome": "completed", "body_sha256": "43ab79aaff7760873058767872c10c6f17f3df8cd529d231f729010c2980856e"} -->
Iteration1251 completed the bounded finite-input freeze plus the same serial actual-Tk fitted-scale1/2 consumer route. Resumed the single begin recorded at 2026-10-26T13:05:54.250303+00:00; no duplicate begin. No GoldenLand game, DXWnd, or autonomous loop ran.

Attempts1–3 remain preserved: attempt1 failed before observer/Tk on a copied prior-manifest path; attempt2 failed closed before Tk because the setup audit exposed an omitted source and directory inventories; attempt3 ran scale1 but stopped before scale2 because its audit exposed the unlisted replay-directory read. Attempt4 is the passing attempt.

Attempt4 pinned 119 host-resolved file identities before consumption and inventoried Save, automation, replay, and run-output directory membership. The audit started during Python startup/imports, then bracketed each route independently. Setup: 59 audit events, 38 unique expected read paths, 2 expected directory reads. Scale1: 277 events, 85 unique expected read paths, 21 generated-output reads, 30 generated-output writes. Scale2: 254 events, 63 unique expected read paths, 21 generated-output reads, 30 generated-output writes. Every before/after state matched preflight; no unexpected reads/writes/listings or unexpected/mismatched loaded project modules. Both configured archive maps, source identities and harness identity remained stable.

The real Win32 Tk route passed at both scales with visible numbered-reply page transition, pointer control, focus/page refusals, key-binding ablation and exact restoration, owner/diary/Journal progression, visible Quit, restored foreground/cursor, returned mainloops, destroyed roots, and no callback/harness errors. Actual next-page and Journal captures were inspected at both scales. DARE backend workers were collected and their run directories removed; one explicitly closed worker per scale returned code1, so no native audio-stop/completion semantics are claimed. This is PORT_ONLY Tk evidence, not native-game callback/wire or actor-admission evidence.

Primary evidence: `evidence/product-iteration-1251.json`; final run: `runs/iteration1251-c059-input-freeze/attempt4/manifest.json`. C059 remains open and its cycle acceptance remains false pending independent review; project completion is not claimed.
<!-- /re-report -->
