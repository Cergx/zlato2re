# Iteration1246 — completed

Resumed the existing C059 start recorded once at `2026-10-26T03:34:13.677761+00:00`; no duplicate begin. Milestone: bounded native top-row digit selection on current Kotar dialogue pages.

The configured base `GoldenLand.ini` binds `DIK_1` to `vk_dlghot_1` and `DIK_2` to `vk_dlghot_2`. The observer sent scan codes `0x02` and `0x03` through `SendInput` with one press/release each, gated on the live foreground game HWND, current page, same-session Kotar identity and read-only named values.

- Before `DIK_1`, the screenshot showed only `1. Я слушаю.`; `LastPhrase` and `LastAnswer` were stable at `0.0`. The exact row pixel region matched the retained positive screenshot (MAD `0.0`) and differed from the setup negative (MAD `82.6644`). After `DIK_1`, the visible current page showed two replies; stable `LastPhrase`/`LastAnswer` changed to `16546`/`13649` in the same PID. Client entity ID2 `Верховный Жрец Котар` remained uniquely joined to Server actor key2 `L1_3.P1_Kotar`.
- The two-choice page was visually rechecked before `DIK_2`; the screenshot SHA-256 `a187ad3c8be2665f45148284f80ad974404a26637d9df3d9ae29e279e2b8955c` was bound to the explicit approval containing both visible choice texts. The observer revalidated screenshot, named values, identity and foreground before sending one `DIK_2` press/release. Kotar's visible reply advanced to `Перемены эти прошли не сразу...`; stable `LastPhrase`/`LastAnswer` changed to `12711`/`12717` in the same PID. The post-input read-only sample still joined Client ID2 to Server actor key2.

The successful run completed all four planned setup/input steps. HKCU was restored, the disposable work tree reset with baseline hashes matching, no external writes or cleanup errors were recorded, and no game/DXWnd process remained. An earlier generic attempt failed before input on invalid HWND; a first derived-observer attempt failed during path setup before launch. The observer was derived from the retained Iteration934 source, corrected, and the bounded run then completed; no repeated blind input was sent.

Evidence: `evidence/product-iteration-1246.json`, `runs/iteration1246-c059-kotar-digit/observation.json`, the four directly inspected screenshots, and `runs/20261026T040108.209323Z-input-1142ca68/manifest.json`.

This completes only the native input milestone. No production/viewer code changed. Numpad input, serialized CScript node IDs, player-facing Tk integration, pointer-choice control and the remainder of C059 acceptance remain open; C059 and the whole project are not complete. Next planned work is integration of only the evidenced mapping under the active task plan.
