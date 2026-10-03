## Loop control

Mode: `USER_ACTIVE_BACKGROUND_ONLY` — the user has returned and is using the computer. No GoldenLand/DXWnd launch, no foreground acquisition, no input, no cursor or window changes. See AUTONOMOUS_RE_LOOP.md §3.

Iteration: 8
Last completed: evidence reconciled — hook key mapping corrected (0x5B/0x5C are VK_LWIN/VK_RWIN, not arrows), Ctrl+X/V/C identified as clipboard bindings, and the DirectInput claim narrowed to what the validated image actually shows.
Current NEXT: the custom-cursor subsystem around `LoadCursorFromFileA` (`0x12029382`) and the `GetCursor` cluster (`0x12029609`) — the highest-value remaining Client.dll candidate for movement.
Why this is highest-value: within Client.dll the keyboard surface is exhausted and no DirectInput is present in this image; cursor handling is the only input surface left here. Movement ownership outside this module stays open.

# Autonomous RE state

Mutable working state. Rewritten freely as research advances. Companion to `AUTONOMOUS_RE_LOOP.md` (stable charter — do not put plan detail there).

Last updated: 2026-10-03, on the user's return.

## Current objective

Recover the gameplay input contract statically while the mode is `USER_ACTIVE_BACKGROUND_ONLY`: establish what Client.dll's input surfaces actually are, and identify candidate breakpoints for a later runtime pass. Runtime confirmation (held keys, movement driving) is deferred and mode-gated.

Secondary objective once capture works: recover contracts that unblock multiple subsystems at once (input/event dispatch, scene/world structure, save format), rather than deepening one isolated corner.

## Current best understanding

- Project root `G:\ws\zlato2re` is a git repo; branch `master`. Uncommitted work is substantial and predates this window (see Blockers).
- Authoritative installs `E:\Games\zlato2`, `E:\Games\zlato22`, `E:\Games\dxwnd` are read-only inputs. `runtime/dxwnd-game` and `runtime/original-game` are Windows junctions to them; never write through them.
- A project-local disposable runtime exists and works: `python -m automation.disposable prepare|reset`, hash-verified against `runtime/disposable/baseline.json` (69 game files, 2612 DXWnd files).
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — the bounded unmonitored capture path (`python -m automation.render_capture --allow-unmonitored-capture`) launches DXWnd, steals foreground, and captures. It works and is described here for reference only; do not run it in `USER_ACTIVE_BACKGROUND_ONLY`.
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — the Procmon-backed path (`python -m automation.goldenctl monitored-run prepare` then `... continue <run-id>`) likewise launches the game and the monitor. Reference only.
- `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — `tools/_native_menu_input.py` sends input to a foregrounded game window. Never invoke it in `USER_ACTIVE_BACKGROUND_ONLY`.
- `PROVEN_RUNTIME`: the pipeline captured a validated frame on 2026-10-03 — `runs/20261003T154454.455033Z-render-ca6e5017`, status PARTIAL, backend `desktop`, 1024x768, sha256 `74af2891...`, `hkcu_restored`, `disposable_reset_after`, `external_source_unchanged`, no cleanup errors. Content is the RussoBit-M splash.
- `PROVEN_RUNTIME`: the foreground gate passes when the user is not using the desktop. All five earlier foreground failures were that condition alone; no code defect was involved.
- `PROVEN_RUNTIME`: the window is foreground but blank for roughly 12 seconds. Sampling before that produced a 99.95% black "frame" — the earlier PARTIAL result was a blank window, not a rendering failure. `_await_renderable()` now gates capture.
- `PROVEN_RUNTIME`: from `runs/20261003T152725.679940Z-readiness-821f9127`, blank until ~12.6s, splash logo ~15.7s, main menu ~34.3s, stable afterwards. The game reaches its main menu unattended with no input.
- `OPEN`: DxWnd received `keymapping GOT=0x7B idx=10(printscreen)` yet wrote no image to any monitored directory, so the native backend still yields nothing; the client-rect fallback supplies frames.
- `PROVEN_RUNTIME` (cleanup methods): the DxWnd log is ~122 MB, accumulates across sessions, and is truncated per session. Evidence must be read from the pre-launch file offset, after the launcher exits.
- Evidence base is large (1457 files in `evidence/`), dominated by parser, server, client, runtime, door, and UI artifacts. Broad inventory is not the gap.

## Completed this autonomous run

- Created the operating charter `AUTONOMOUS_RE_LOOP.md` and this state file.
- Verified git state, project docs, run inventory, evidence inventory, and tooling inventory before writing them.
- Confirmed against the live filesystem: six `20260928T*Z-render-*` runs, all FAILED with `capture_backend: null`; five show empty `cleanup_errors`, `20260928T200026` required manual orphan recovery. Three older runs carry PNGs but are labelled `completed_focus_unconfirmed` / `partial_render_unverified`. Prior native runtime frames exist separately (`runtime/current-goldenland-34464.png` and other PNGs in `evidence/`) — those are not the output of this pipeline.

## Active hypotheses

- `REJECTED`: "the game renders immediately after window discovery". Measured readiness is ~12s; the first non-blank sample only then exceeds 2 distinct colors.
- `PROVEN_RUNTIME`: `Вертас` is a PRE-EXISTING baseline character, not created by these runs. `runtime/disposable/base/game/Saves/Вертас.hero` (284 B, sha256 `6dfdfa82…`) ships in the disposable baseline alongside `slot0.sav`..`slot9.sav`. The creation screen is pre-filled, so the tutorial scene is a restored state.
- `CORRELATION`: `game/Screenshots/Shot0000.bmp`..`Shot0005.bmp` are 1024x768 24-bit BMPs sitting in the baseline game tree — exactly the size and naming convention of a native DxWnd screenshot, and DxWnd did receive Alt-F12 (`keymapping GOT=0x7B idx=10(printscreen)`). This is the strongest lead yet for the open native-screenshot question, but the files predate these runs and their mtimes fall outside every run window, so nothing was written by us. Still open.
- `PROVEN_RUNTIME`: keyboard input acts on the game. `SCAN:UP` (scancode 0x48, `KEYEVENTF_SCANCODE`, no EXTENDEDKEY) panned the camera one step north and the second press clamped at the map edge. **This overturns the iteration-4 reading that the game "ignores" keyboard: ENTER was simply unhandled at the main menu.**
- `PROVEN_RUNTIME`: no save is written during menu -> character creation -> tutorial. The exact work-tree diff shows only `dxwnd.log` changing. `Saves/slot0-9.sav` and `Saves/Вертас.hero` already exist in the source install.
- `PROVEN_RUNTIME`: mouse input works as move-then-hold — walk the cursor in relative steps, `SetCursorPos` to the target, press and hold ~0.35s. This reaches character creation and then gameplay. A bare click at the same coordinate does nothing. The two arms differ in more than one variable, so the precise cause is still `HYPOTHESIS`.
- `REJECTED`: "clicking the floor walks the character". Clicking the floor at client (376, 266) panned the camera — every scene element translated while the player stayed anchored.
- `PROVEN_RUNTIME`: camera control has two proven inputs — a mouse floor click, and VK_UP specifically. No other key is proven. Character movement has no proven input.
- `PROVEN_STATIC` (scoped): **W/A/S/D route to the shared no-op in the Win32 WM_KEYDOWN / VK dispatch table** rooted at `0x120C99D8` with table `0x1212555C`. This says nothing about any path outside that table.
- `PROVEN_STATIC` (scoped to the image): the validated Client.dll has **no normal PE import** from DirectInput (180 imports checked), and no `dinput` / `DirectInput8Create` / `GetDeviceState` / `DIK_` name anywhere in its bytes (ASCII and UTF-16LE).
- `UNKNOWN` and explicitly not excluded: indirect or dynamically delivered interface use; input owned by `GoldenLand.exe`, `dare.dll` or another loaded module (not examined); events or state pushed into Client.dll from another subsystem. The four-way split is recorded in `evidence/client-input-architecture-20261003.json` under `scope_four_way`.
- `PROVEN_STATIC`: `GetKeyState` has 6 sites, all event/modifier predicates — no per-frame poll inside this module. Three are Ctrl shortcuts: VK_X→`0x12035B96`, VK_V→`0x12035BB0`, VK_C→`0x12035C94`. The Ctrl+V target calls `OpenClipboard`/`GetClipboardData(CF_TEXT)`/`CloseClipboard`; X and C call `0x12035310` on the string at `this+0x52178`, with X additionally clearing it. These are **clipboard bindings, not movement candidates**.
- `PROVEN_STATIC`: the low-level hook at `0x120C22D8` is registered as `SetWindowsHookExA(0x0D = WH_KEYBOARD_LL, 0x120C22D8, ...)`. Its suppression set is **VK_TAB 0x09, VK_ESC 0x1B, VK_LWIN 0x5B, VK_RWIN 0x5C**, plus `GetKeyState(0x2E = VK_INSERT)`. An earlier draft wrongly called 0x5B/0x5C VK_LEFT/VK_RIGHT; corrected. No arrow-key immediate appears in that function.
- `PROVEN_STATIC` (access pattern) / `UNKNOWN` (role): the arrow fields are recorded neutrally in `evidence/client-arrow-field-semantics-20261003.json`. VK_UP/VK_DOWN move `field_420E8` (bounded by `field_210D8 - field_210D4`); VK_LEFT/VK_RIGHT edit the byte buffer at `this+0x520F8` with `this+0x5220C` as its count. **That buffer is NOT the one the clipboard bindings touch** — Ctrl+X/V/C operate on a different region, `this+0x52178`. The only proven link between them is a *length* flow: `0x120352D0` stores `strlen(this+0x52178)` into `this+0x5220C` at `0x120352F9`, and LEFT/RIGHT then use that count on `0x520F8`. No content copy between the two was found, and their semantics are not merged.
- `INFERENCE` (labelled): VK_UP's observed camera pan makes `field_420E8` *likely* a view cursor, but no renderer reads it and its 5 accessors sit in this key cluster. The clipboard bindings belong to `+0x52178`, not to the `+0x520F8` buffer LEFT/RIGHT edit, so no evidence links LEFT/RIGHT to text entry either — that earlier reading is withdrawn.
- `UNKNOWN`: movement ownership. The cursor/click path is the top Client.dll candidate — click sink `0x120C9A62`, `LoadCursorFromFileA` `0x12029382`, `GetCursor` cluster `0x12029609`. Movement by another module or an unreached engine update is not excluded.
- `PRELIMINARY_NEGATIVE` (runtime, observed while the user was away): instantaneous taps of W, S, DOWN and RIGHT produced 0.019–0.029 changed_ratio, an uncalibrated band with no idle control. The "a tap fell between DirectInput polls" explanation is closed *for Client.dll*, since this image has no DirectInput and no per-frame key polling. WASD being unbound in that module's VK table explains their null result. DOWN and RIGHT remain open: statically they own distinct handlers (`0x12035865`, `0x120358D7`), so their inactivity may be a clamp or a state condition. Held-key and idle-control work needs `USER_AWAY_RUNTIME_ALLOWED`.
- `HYPOTHESIS`: DxWnd's screenshot output, if any, is configured by a profile key rather than a fixed directory. Unverified — no bundled DxWnd documentation exists in the repo or the runtime copy.

## Open questions

- Which key advances GoldenLand from the main menu, and what does each menu item require?
- What does the save/load flow need to reach a specific scene deterministically?
- Where does DxWnd put its screenshot, if it produces one at all for this profile?
- What is the save format, and can a copied save be loaded deterministically?
- Where does the port target live, and what is its current state relative to recovered contracts?

## Candidate next tasks

Ranked by expected information gain for the whole-game reimplementation:

1. Identify the per-frame engine update function and how it consumes cursor state. The custom-cursor cluster around `LoadCursorFromFileA` (`0x12029382`), `SetCursor` and `ShowCursor` is the anchor; it drives `Data/Cursors/*.ani` and is the most likely holder of the world cursor.
2. Trace the click sink `0x120C9A62` → global `0x121112F0` vtable `+0x90` slot `+0x08` and identify the receiving object.
3. Trace `0x1202FEBC`, called by the arrow helper with the string at `[ebp+0x52178]`.
4. Save-format reconnaissance on the baseline `Saves/*.sav` and `Вертас.hero` fixtures.
5. `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED` — held-key sweep, idle-control calibration, Alt-F12 `Shot*.bmp` test, explicit-save trigger.

## Current NEXT

Background-safe: sweep the cursor subsystem around `0x12029382` for xrefs, then locate the function that reads cursor position per frame.

## Failed approaches / do not repeat

- Five of the six `20260928T*Z-render-*` runs failed at the foreground gate; the sixth (`20260928T200026`) failed at WinError 299 during discovery and needed manual orphan recovery. All are superseded by the 2026-10-03 successes; do not re-derive them.
- `20260928T200026`'s WinError 299 came from eager `_modules()` inside the discovery poll. Discovery uses `process_rows()`; module validation runs after stabilization. Do not reintroduce the eager pattern.
- Keyboard-only input against the menu: four ENTER presses and one DOWN produced no state change. Do not spend more runs on keyboard-only menu navigation.
- A bare `SetCursorPos` + click at the correct client coordinate does nothing. The working pattern is move-in-steps then press-and-hold; always use `_move_and_click`.
- `path.save(image)` / `image.save(path)` mistakes raise `AttributeError` and burn runs; the image object owns `save`.
- Reading the DxWnd log by a fixed tail window or by mtime fails: the log is ~122 MB, accumulates, and is truncated per session. Read from the pre-launch offset after the launcher exits.
- Background-window capture remains refused by policy: a desktop crop while another app is foreground captures that app.
- PowerShell `Get-Process` with `$_.Name` interpolation floods output. Use the repo's Toolhelp helpers.
- Killing processes by remembered PID without an ownership check. Always verify the image path first.

## Runtime fixtures available

- Disposable tree: `runtime/disposable/{base,work}` with `baseline.json`; `reset` restores and re-verifies hashes.
- Private DXWnd profile: `runtime/disposable/work/dxwnd/dxwnd.ini`, retargeted to the work game tree, with `printscreen=0x7B` under `[keymapping]` and `ENABLEHOTKEYS` in the target flags. `_profile_mapping()` rewrites this after every reset.
- Original save fixtures: `E:\Games\zlato2\Saves` and `E:\Games\zlato22\Saves` — read-only; copy before use.
- Optional scene fixture: `fixtures/l1_3-door-254-110.md` (door/render workstream only, not a gate).
- Procmon: `.vendor/sysinternals-procmon/Procmon64.exe`.
- Ghidra headless: `C:\Users\serfe\AppData\Local\ghidra_12.1.2_PUBLIC\support\analyzeHeadless.bat`; Java 21 in PATH.
- Address manifests: `tools/address-manifest.json` (use for targeted disassembly reads only).

## Evidence created

This window:

- `AUTONOMOUS_RE_LOOP.md` — created.
- `AUTONOMOUS_RE_STATE.md` — created.
- `evidence/native-render-capture-pipeline-20261003.json` — capture pipeline proven, readiness timing, DxWnd hotkey provenance, native-screenshot gap.
- `evidence/native-character-creation-20261003.json` — input contract (mouse-driven UI), character creation screen contents. Its "DirectInput stack" wording was later CORRECTED: the client imports no DirectInput.
- `evidence/native-gameplay-reached-20261003.json` — full path to playable gameplay, reproduction command, scene and HUD inventory, keyboard-delivery trace.
- `evidence/native-tutorial-dialogue-20261003.json` — tutorial branch progression, option coordinates, and the negative result that no save is written.
- `tools/_native_render_readiness.py` — render timeline probe that produced the readiness timings.
- `tools/_native_menu_input.py` — `BLOCKED: needs USER_AWAY_RUNTIME_ALLOWED`. Input-sequence runner that produced the character-creation, gameplay and tutorial evidence files.
- `evidence/client-vk-dispatch-table-20261003.json` — VK jump table at `0x1212555C`, WndProc dispatcher, per-key handler map, breakpoint candidates.
- `evidence/client-input-architecture-20261003.json` — scoped absence of DirectInput in the validated image; `GetKeyState`/hook/Ctrl-shortcut mapping with exact addresses.
- `evidence/client-arrow-field-semantics-20261003.json` — neutral xref record for the five arrow-handler fields, replacing inferred "camera index" / "text buffer" labels.

Already existing and authoritative for the render question (do not regenerate):

- `runs/20260928T201203.211439Z-render-4e540386/manifest.json` — last clean render attempt; foreground gate failure; HKCU restored, disposable reset verified, external source unchanged.
- `runs/20260928T201203.211439Z-render-4e540386/diagnostics/game-dxwnd.log.tail.txt` — proves `ENABLEHOTKEYS` and `keymapping[10](printscreen)=0x7b` for the launched copy.
- `runs/20260928T201203.211439Z-render-4e540386/foreground-owner.json` — the competing foreground process identity.
- `runs/20260928T200026.747696Z-render-a8aa1632/recovery.json` — orphan termination and post-recovery reset.
- `evidence/native-client-2e1fc-validated-20260923.json` and sibling 20260923 door artifacts — validated Client.dll runtime hit; correlation only, no door polarity.

## Commits made

- `cf2f09e` docs: add autonomous RE loop charter and mutable state — the charter and this file only.
- Harness work this iteration (`automation/render_capture.py` readiness gate, log-offset evidence, post-cleanup check; new `tools/_native_render_readiness.py`) is still uncommitted pending the ownership question below.

Pre-existing uncommitted working tree (not mine, not committed — preserve and stage deliberately, never blanket-commit):

- modified: `automation/lifecycle.py`, `automation/monitored_run.py`, `automation/test_monitored_run.py`, `docs/RUNTIME_HARNESS_GAP.md`
- untracked: `automation/disposable.py` (126 lines), `automation/render_capture.py` (568 lines)

## Blockers

- **Runtime experiments are MODE-BLOCKED, not globally unblocked.** The user is present and active, so mode is `USER_ACTIVE_BACKGROUND_ONLY`: no GoldenLand/DXWnd launch, no foreground acquisition, no input. Runtime work resumes only when the mode flips back to `USER_AWAY_RUNTIME_ALLOWED`.
- **Unresolved ownership question:** the four modified files and two untracked files predate this window. Inspect diffs before reshaping them; if they are the project's in-progress harness, they may be committed as one coherent milestone after the capture path proves out. If any were user edits, leave them unstaged.
- `docs/AUTONOMOUS_RE_HANDOFF.md` is historical, not current authority. It states there is no git repository at the project root (git works here), that no disposable runtime exists (`automation/disposable.py` implements one), and that game launch and scene loading require the user (`automation/render_capture.py` and `automation/monitored_run.py` launch autonomously). Its §2 runtime-provenance results and §11 do-not-redo list remain useful. Prefer live `git` output and the harness code over its environment claims.

## Last iteration

Iteration 8 final evidence-quality reconciliation. Re-verified the low-level hook block instruction by instruction: it compares 0x09/0x1B/0x5B/0x5C, so 0x5B/0x5C are VK_LWIN/VK_RWIN and no arrow key is suppressed there — the earlier VK_LEFT/VK_RIGHT label was wrong and is corrected with per-address citations. Confirmed the hook is SetWindowsHookExA(WH_KEYBOARD_LL). Proved the three GetKeyState(VK_LCONTROL) handlers are Ctrl+X/V/C: the V target calls OpenClipboard/GetClipboardData(CF_TEXT)/CloseClipboard, and X and C call a helper that copies the string at this+0x52178, with X clearing it. Narrowed the DirectInput conclusion to the validated image's imports and bytes, listing what remains unexcluded. Restored the dropped tool entry. All 894 evidence files parse. Next iteration starts at **Current NEXT**: the cursor subsystem.