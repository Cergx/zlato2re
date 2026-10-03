## Loop control

Mode: `USER_ACTIVE_BACKGROUND_ONLY` — the user has returned and is using the computer. No GoldenLand/DXWnd launch, no foreground acquisition, no input, no cursor or window changes. See AUTONOMOUS_RE_LOOP.md §3.

Iteration: 6
Last completed: Client.dll input architecture recovered — it imports NO DirectInput; all input is Win32. WASD are proven unbound only in the Win32 VK path. Evidence: `evidence/client-input-architecture-20261003.json`, `evidence/client-arrow-field-semantics-20261003.json`.
Current NEXT: find the per-frame engine function that consumes cursor state, since keyboard is exhausted and no DirectInput path exists.
Why this is highest-value: the VK table and the device-polling hypothesis are both now closed; the mouse cursor path is the only remaining candidate for movement.

# Autonomous RE state

Mutable working state. Rewritten freely as research advances. Companion to `AUTONOMOUS_RE_LOOP.md` (stable charter — do not put plan detail there).

Last updated: 2026-10-03, on the user's return.

## Current objective

Build on playable access: capture a scene sequence that advances through the tutorial, and determine the gameplay input contract (movement, NPC interaction, combat) using the same move-then-hold harness. Then look at what the game wrote to the save tree.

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
- `PROVEN_STATIC` (scoped): **W/A/S/D route to the shared no-op in the Win32 WM_KEYDOWN / VK dispatch table** rooted at `0x120C99D8` with table `0x1212555C`. This says nothing about any other path.
- `PROVEN_STATIC`: **Client.dll imports no DirectInput at all** — 180 imports checked, zero dinput, and no `dinput`/`DirectInput8Create`/`GetDeviceState`/`DIK_` string anywhere in the image (ASCII and UTF-16LE). There is therefore no DirectInput-polled keyboard path, and no per-frame key-state read of any kind.
- `CORRECTION`: the DxWnd log lines `IDirectInput:GetDeviceState` are DxWnd's own hook-layer logging, not a game-side poll. Reading them as evidence about the client's input stack was wrong.
- `PROVEN_STATIC`: the arrow-key fields are described neutrally in `evidence/client-arrow-field-semantics-20261003.json` by access pattern only. Earlier "camera index" / "text buffer" role labels were inference and have been withdrawn. VK_UP/VK_DOWN move `field_420E8` (clamped by `field_210D8 - field_210D4`); VK_LEFT/VK_RIGHT edit a NUL-terminated string at `field_520F8` with `field_5220C` as its length. These are two separate groups on one `this` object, not one camera control.
- `INFERENCE` (labelled): since an injected VK_UP produced a visible camera pan, `field_420E8` is *likely* a view/scroll cursor. No renderer or mouse handler that reads it was found, and its only 5 accessors are all in this key cluster plus one reset block — equally consistent with a list cursor. Linking the runtime pan to this field is not proven.
- `UNKNOWN`: mouse/pathfinding movement path. With keyboard and device polling both closed, movement must come from the cursor path — the click sink at `0x120C9A62`, the custom-cursor subsystem around `LoadCursorFromFileA` (`0x12029382`), or a per-frame engine function not yet located.
- `PRELIMINARY_NEGATIVE` (runtime): instantaneous taps of W, S, DOWN and RIGHT produced 0.019–0.029 changed_ratio, an uncalibrated band with no idle control. It was previously possible that a tap fell between DirectInput polls — **that explanation is now closed**: Client.dll has no DirectInput and no per-frame key polling, so there was no second path for a tap to have missed. WASD being unbound in the Win32 VK table fully explains their null result. DOWN and RIGHT remain genuinely open: statically they own distinct handlers (`0x12035865`, `0x120358D7`), so their inactivity may be a clamp or a state condition rather than a missing binding. Held-key and idle-control experiments remain OPEN and require `USER_AWAY_RUNTIME_ALLOWED`.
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
- `evidence/client-vk-dispatch-table-20261003.json` — VK jump table at `0x1212555C`, WndProc dispatcher, per-key handler map, breakpoint candidates.
- `evidence/client-input-architecture-20261003.json` — Client.dll imports no DirectInput; all input is Win32; GetKeyState used only as a Ctrl/LButton modifier test.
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

Iteration 7 reconciled the iteration-6 evidence and answered the DirectInput question. Parsed all 180 PE imports of the validated Client.dll: zero DirectInput, and no dinput/GetDeviceState/DIK_ string anywhere in the image. So the DxWnd IDirectInput log lines are hook-layer output, not a game poll, and the 'held tap was missed' explanation for the key sweep is closed. Replaced the inferred camera/text-buffer labels with a neutral xref record over the five arrow fields, and marked the old (vk-9)*4 jump-table slot superseded with its correction. Next iteration starts at **Current NEXT**: the cursor subsystem.