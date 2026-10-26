<!-- re-reports {"cycle_id":"RE-C059","revision":1,"review_baseline":1245,"N":4} -->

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
