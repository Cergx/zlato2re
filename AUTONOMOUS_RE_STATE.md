## Loop control

Iteration: 4
Last completed: tutorial dialogue advanced two stages under unattended input, and the exact artifact diff proves no save is written during this sequence. Evidence: `evidence/native-tutorial-dialogue-20261003.json`.
Current NEXT: finish the tutorial (`1. Прощайте.` at client ~(270, 656)), then test gameplay movement — whether relative motion alone moves the character.
Why this is highest-value: the tutorial is the last scripted gate before free movement, and the movement contract decides how every later scene fixture is driven.

# Autonomous RE state

Mutable working state. Rewritten freely as research advances. Companion to `AUTONOMOUS_RE_LOOP.md` (stable charter — do not put plan detail there).

Last updated: 2026-10-03, at the start of the user-away autonomous window.

## Current objective

Build on playable access: capture a scene sequence that advances through the tutorial, and determine the gameplay input contract (movement, NPC interaction, combat) using the same move-then-hold harness. Then look at what the game wrote to the save tree.

Secondary objective once capture works: recover contracts that unblock multiple subsystems at once (input/event dispatch, scene/world structure, save format), rather than deepening one isolated corner.

## Current best understanding

- Project root `G:\ws\zlato2re` is a git repo; branch `master`. Uncommitted work is substantial and predates this window (see Blockers).
- Authoritative installs `E:\Games\zlato2`, `E:\Games\zlato22`, `E:\Games\dxwnd` are read-only inputs. `runtime/dxwnd-game` and `runtime/original-game` are Windows junctions to them; never write through them.
- A project-local disposable runtime exists and works: `python -m automation.disposable prepare|reset`, hash-verified against `runtime/disposable/baseline.json` (69 game files, 2612 DXWnd files).
- The bounded unmonitored capture path exists (`python -m automation.render_capture --allow-unmonitored-capture`) and correctly: resets the disposable tree, snapshots selected HKCU values, launches DXWnd from the work copy with redirected TEMP/AppData, discovers the GoldenLand child via parent chain, validates `Client.dll` path + SHA-256, captures a stable `GX-Class` HWND, validates foreground ownership, restores registry, terminates owned processes, resets again, and verifies external source trees unchanged.
- The Procmon-backed path exists and is stronger on provenance: `python -m automation.goldenctl monitored-run prepare` then run the printed elevated launcher, then `... monitored-run continue <run-id>`. It validates the canary, exports CSV, and classifies writes into DISPOSABLE_TREE / PROJECT_LOCAL / TEMP / APPDATA_* / PROGRAMDATA / HKCU / HKLM / OTHER.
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
- `REJECTED`: "DxWnd Alt-F12 writes a screenshot file". The hotkey is received but no image appears in any monitored directory. Keep this open rather than assuming an output path.
- `PROVEN_RUNTIME`: injected keyboard DOES reach the game as window messages, and the game ignores them. The DxWnd log shows, at the game's own HWND `0x920d5c`: `keymapping GOT=0x73 idx=9(altf4)` -> `dxwnd.WindowProc[0x920d5c]: WinMsg=[0x104]WM_SYSKEYDOWN(0x73,0x20000001)` -> `DefWindowProcA`. ENTER arrives as `WM_KEYDOWN(0xd)` plus `WM_CHAR(0xd)`. Alt+F4 still left the window alive, so the failure is the game's response, not delivery. **Corrected from iteration 3, which wrongly called keyboard undelivered.**
- `PROVEN_RUNTIME`: no save is written during menu -> character creation -> tutorial. The exact work-tree diff shows only `dxwnd.log` changing. `Saves/slot0-9.sav` and `Saves/Вертас.hero` already exist in the source install.
- `PROVEN_RUNTIME`: mouse input works as move-then-hold — walk the cursor in relative steps, `SetCursorPos` to the target, press and hold ~0.35s. This reaches character creation and then gameplay. A bare click at the same coordinate does nothing. The two arms differ in more than one variable, so the precise cause is still `HYPOTHESIS`.
- `HYPOTHESIS`: the game reads movement via DirectInput device state rather than window messages, so mouse-move may drive walking directly. Untested.
- `HYPOTHESIS`: DxWnd's screenshot output, if any, is configured by a profile key rather than a fixed directory. Unverified — no bundled DxWnd documentation exists in the repo or the runtime copy.

## Open questions

- Which key advances GoldenLand from the main menu, and what does each menu item require?
- What does the save/load flow need to reach a specific scene deterministically?
- Where does DxWnd put its screenshot, if it produces one at all for this profile?
- What is the save format, and can a copied save be loaded deterministically?
- Where does the port target live, and what is its current state relative to recovered contracts?

## Candidate next tasks

Ranked by expected information gain for the whole-game reimplementation:

1. Finish the tutorial with `1. Прощайте.` at client (270, 656) and capture the scene that follows.
2. Determine the gameplay movement contract: does relative mouse motion alone walk the character, or is click-to-move in use? This decides how every later scene fixture is driven.
3. Trigger an explicit save to obtain a real save fixture — character creation and the tutorial write nothing, so save-format recovery needs a deliberate save action.
4. Use Ghidra headless on the DirectInput handler: keyboard messages now provably arrive and are ignored, so the interesting question is which input path the game actually acts on.
5. Revisit the DxWnd native screenshot path only if a profile key or bundled doc reveals where output goes; otherwise treat client-rect fallback as the pipeline's backend.

## Current NEXT

Execute candidate task 1 and 2 in one run: `python tools/_native_menu_input.py --steps "DRAG@768:147,DRAG@847:724,DRAG@255:573,DRAG@376:665,DRAG@270:656,DRAG@376:266" --settle-seconds 4`. The last step is a test of click-to-move on the floor near the player's standing position, so its frame shows whether the character relocated.

Preconditions already verified: no owned disposable process alive; foreground free; capture pipeline proven.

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
- `evidence/native-character-creation-20261003.json` — input contract, DirectInput stack, character creation screen contents.
- `evidence/native-gameplay-reached-20261003.json` — full path to playable gameplay, reproduction command, scene and HUD inventory, keyboard-delivery trace.
- `evidence/native-tutorial-dialogue-20261003.json` — tutorial branch progression, option coordinates, and the negative result that no save is written.
- `tools/_native_render_readiness.py` — render timeline probe that produced the readiness timings.
- `tools/_native_menu_input.py` — input-sequence runner with the proven move-then-hold pattern.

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

- **None blocking this window.** The previous blocker (foreign foreground ownership) is removed by the user's absence.
- **Unresolved ownership question:** the four modified files and two untracked files predate this window. Inspect diffs before reshaping them; if they are the project's in-progress harness, they may be committed as one coherent milestone after the capture path proves out. If any were user edits, leave them unstaged.
- `docs/AUTONOMOUS_RE_HANDOFF.md` is historical, not current authority. It states there is no git repository at the project root (git works here), that no disposable runtime exists (`automation/disposable.py` implements one), and that game launch and scene loading require the user (`automation/render_capture.py` and `automation/monitored_run.py` launch autonomously). Its §2 runtime-provenance results and §11 do-not-redo list remain useful. Prefer live `git` output and the harness code over its environment claims.

## Last iteration

Iteration 4 advanced the tutorial two stages and fixed two harness defects. Method: checked the advisor's objection against the preserved DxWnd log and found my iteration-3 keyboard claim was wrong (Alt+F4 was mapped and dispatched as WM_SYSKEYDOWN to the game's own HWND), so the evidence file was corrected. Added game-artifact preservation before reset() destroys the work tree; the first version diffed against baseline.json install paths and reported all 69 files as new, so it was changed to a launch-time work-tree snapshot, which correctly reports only dxwnd.log as modified and shows no save is written. Next iteration starts at **Current NEXT**.