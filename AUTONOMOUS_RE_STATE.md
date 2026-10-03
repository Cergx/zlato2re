## Loop control

Iteration: 0
Last completed: charter + state files created and reviewed; advisor corrections applied.
Current NEXT: run the bounded unmonitored capture (`python -m automation.render_capture --allow-unmonitored-capture`) with the foreground free, then read the newest `runs/*/manifest.json` and frame metrics.
Why this is highest-value: every later visual/state claim and the whole input/event workstream depends on the new DxWnd Alt-F12 capture pipeline, which has yet to produce a frame validated as authentic runtime output.

# Autonomous RE state

Mutable working state. Rewritten freely as research advances. Companion to `AUTONOMOUS_RE_LOOP.md` (stable charter — do not put plan detail there).

Last updated: 2026-10-03, at the start of the user-away autonomous window.

## Current objective

Close the automation harness gap so that whole-game behavioral slices can be validated natively and unattended. Concretely: obtain the first frame from the new DxWnd Alt-F12 render-capture pipeline that is validated as authentic GoldenLand runtime output (image + provenance). Earlier native frames exist — `runtime/current-goldenland-34464.png` backed the validated `Client.dll` hit in `evidence/native-client-2e1fc-validated-20260923.json` — so the gap is this pipeline specifically, not the project's runtime evidence in general.

Secondary objective once capture works: recover contracts that unblock multiple subsystems at once (input/event dispatch, scene/world structure, save format), rather than deepening one isolated corner.

## Current best understanding

- Project root `G:\ws\zlato2re` is a git repo; branch `master`. Uncommitted work is substantial and predates this window (see Blockers).
- Authoritative installs `E:\Games\zlato2`, `E:\Games\zlato22`, `E:\Games\dxwnd` are read-only inputs. `runtime/dxwnd-game` and `runtime/original-game` are Windows junctions to them; never write through them.
- A project-local disposable runtime exists and works: `python -m automation.disposable prepare|reset`, hash-verified against `runtime/disposable/baseline.json` (69 game files, 2612 DXWnd files).
- The bounded unmonitored capture path exists (`python -m automation.render_capture --allow-unmonitored-capture`) and correctly: resets the disposable tree, snapshots selected HKCU values, launches DXWnd from the work copy with redirected TEMP/AppData, discovers the GoldenLand child via parent chain, validates `Client.dll` path + SHA-256, captures a stable `GX-Class` HWND, validates foreground ownership, restores registry, terminates owned processes, resets again, and verifies external source trees unchanged.
- The Procmon-backed path exists and is stronger on provenance: `python -m automation.goldenctl monitored-run prepare` then run the printed elevated launcher, then `... monitored-run continue <run-id>`. It validates the canary, exports CSV, and classifies writes into DISPOSABLE_TREE / PROJECT_LOCAL / TEMP / APPDATA_* / PROGRAMDATA / HKCU / HKLM / OTHER.
- All six `20260928T*Z-render-*` attempts in `runs/` failed before capture: five at the foreground gate against a foreign foreground process, one (`20260928T200026`) at transient WOW64 module enumeration (WinError 299) during startup discovery. The five foreground-gate runs cleaned up fully (`cleanup_errors: []`, HKCU restored, disposable reset verified, external source unchanged). `20260928T200026` needed manual recovery: it left `cleanup_errors: ["disposable reset: refusing reset while owned runtime is running: [22808]"]`, and the orphan PID was terminated only after verifying its disposable image path — see that run's `recovery.json`. The foreground condition is gone for this window, so a retry is eligible now.
- Screenshots do exist in three older runs (`20260925T100511.914274Z-0e3c3961`, `20260925T100757.898266Z-7ae7373d`, `20260926T045257.227108Z-177a52f2`), but their manifests record `completed_focus_unconfirmed` / `partial_render_unverified`. Their provenance is insufficient to confirm any capture pipeline, including this one.
- DxWnd config/runtime facts already proven from a real run log: `ENABLEHOTKEYS` present in the target flag list, `keymapping[10](printscreen)=0x7b`, renderer "primary surface", DirectX7, game size 1024x768. This config/runtime evidence is valid regardless of the failed capture outcome.
- Evidence base is large (1457 files in `evidence/`), dominated by parser, server, client, runtime, door, and UI artifacts. Broad inventory is not the gap.

## Completed this autonomous run

- Created the operating charter `AUTONOMOUS_RE_LOOP.md` and this state file.
- Verified git state, project docs, run inventory, evidence inventory, and tooling inventory before writing them.
- Confirmed against the live filesystem: six `20260928T*Z-render-*` runs, all FAILED with `capture_backend: null`; five show empty `cleanup_errors`, `20260928T200026` required manual orphan recovery. Three older runs carry PNGs but are labelled `completed_focus_unconfirmed` / `partial_render_unverified`. Prior native runtime frames exist separately (`runtime/current-goldenland-34464.png` and other PNGs in `evidence/`) — those are not the output of this pipeline.

## Active hypotheses

- `HYPOTHESIS`: with the foreground free, `render_capture.run()` will pass the `AllowSetForegroundWindow`/`SetForegroundWindow` gate and either produce a DxWnd native Alt-F12 screenshot or fall through to the desktop/window fallback. Basis: the same call chain returned false only because a foreign foreground process owned input; nothing in the manifest suggests a code defect at that gate.
- `HYPOTHESIS`: the goldenLand window arrives as `GX-Class` with title prefix `GoldenLand v1.3 (Apr 19 2004 10:44:02)` within a few seconds of DxWnd launch, so window discovery is not the limiting factor.
- `HYPOTHESIS`: the game's `Screenshots/Shot000*.bmp` files under the work game tree are stale generated output, not DxWnd output. Any DxWnd output path must be established from the run's own diff against the pre-run baseline, not inferred from that directory.
- `HYPOTHESIS`: the uncommitted harness code (disposable + render_capture + modified lifecycle/monitored_run) is coherent and was authored in this project, not inherited noise. Basis: module names, docstrings, and style match the committed harness commit `5a38be0 feat: add user-assisted monitored runtime harness`.

## Open questions

- What is DxWnd's documented screenshot output path for this profile, and does Alt-F12 actually write there in this build?
- Does the game reach a rendered gameplay frame unattended, or does it need a scene/save selection that must be driven by input automation?
- Which input contract advances the game deterministically (key codes, timing) so slices can be replayed without a human?
- What is the save format, and can a copied save be loaded deterministically?
- Where does the port target live, and what is its current state relative to recovered contracts?
- Do the uncommitted harness changes belong to this project's work in progress, or were they user edits that must not be reshaped?

## Candidate next tasks

Ranked by expected information gain for the whole-game reimplementation:

1. Run `python -m automation.render_capture --allow-unmonitored-capture` now that the foreground is free. Inspect the manifest for foreground verdict, capture backend, and frame metrics. This is the single highest-value unblock.
2. If the native hotkey path fails, exercise the fallback sequence explicitly — desktop crop, client-rect capture, then PrintWindow/window-DC — recording each attempt and which one produced the frame. Verify what Pillow's `window=` grab actually does before labeling it PrintWindow.
3. Determine the real DxWnd screenshot output directory from DxWnd documentation bundled with the runtime, and record its pre-run absence as a baseline distinct from the game's own `Screenshots/` directory.
4. Once a frame exists: attach the existing validated WOW64 probe and correlate a rendered frame with an input event, producing the first `PROVEN_RUNTIME` input→response pair.
5. Recover the save format statically from `Client.dll`/`Server.dll` save strings and validate against a copied save fixture.
6. Use Ghidra headless to recover the vtable/call structure behind one high-traffic subsystem (input dispatch or scene load) instead of another broad pass.

## Current NEXT

Execute candidate task 1: run the bounded unmonitored capture with the foreground free, then read `runs/<newest-render>/manifest.json` and the produced frame metrics before deciding anything further.

Precondition: verify no owned disposable GoldenLand/DXWnd process is alive, using `automation.goldenctl`/`process_rows()` rather than PowerShell enumeration.

## Failed approaches / do not repeat

- Native capture attempts `20260928T194353`, `20260928T195002`, `20260928T195555`, `20260928T200712`, `20260928T201203` — all FAILED at foreground validation against foreign foreground PIDs. Cleanup, HKCU restore, and source checks passed each time; no frame was captured. Do not re-derive their analysis.
- `20260928T200026` failed with WinError 299 (transient WOW64 module enumeration) because `inspect()` eagerly called `_modules()` inside the startup discovery poll. Fixed by discovering via `process_rows()` and validating modules after stabilization. The orphan PID `22808` was terminated only after verifying its exact disposable image path; recovery is recorded in that run's `recovery.json`. Do not repeat the eager-`inspect()` discovery pattern.
- Background-window capture is refused by project policy: a desktop crop while another app is foreground captures that app, and a background HWND grab cannot be classified as GoldenLand runtime evidence. Do not work around this by capturing anyway. This is why the earlier attempts failed — and it is why the retry must confirm foreground ownership in the same run before any capture.
- PowerShell `Get-Process` with `$_.Name` interpolation flooded output with errors. Use the repo's Toolhelp helpers.
- Killing processes by remembered PID without an ownership check. Always verify image path first.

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

Already existing and authoritative for the render question (do not regenerate):

- `runs/20260928T201203.211439Z-render-4e540386/manifest.json` — last clean render attempt; foreground gate failure; HKCU restored, disposable reset verified, external source unchanged.
- `runs/20260928T201203.211439Z-render-4e540386/diagnostics/game-dxwnd.log.tail.txt` — proves `ENABLEHOTKEYS` and `keymapping[10](printscreen)=0x7b` for the launched copy.
- `runs/20260928T201203.211439Z-render-4e540386/foreground-owner.json` — the competing foreground process identity.
- `runs/20260928T200026.747696Z-render-a8aa1632/recovery.json` — orphan termination and post-recovery reset.
- `evidence/native-client-2e1fc-validated-20260923.json` and sibling 20260923 door artifacts — validated Client.dll runtime hit; correlation only, no door polarity.

## Commits made

- This window's documentation work lands as one commit containing only `AUTONOMOUS_RE_LOOP.md` and `AUTONOMOUS_RE_STATE.md`. Record its hash here after committing.
- Pre-existing history ends at `2fe7dfb fix: make Procmon ambiguity handoff explicit`; `5a38be0` introduced the harness.

Pre-existing uncommitted working tree (not mine, not committed — preserve and stage deliberately, never blanket-commit):

- modified: `automation/lifecycle.py`, `automation/monitored_run.py`, `automation/test_monitored_run.py`, `docs/RUNTIME_HARNESS_GAP.md`
- untracked: `automation/disposable.py` (126 lines), `automation/render_capture.py` (568 lines)

## Blockers

- **None blocking this window.** The previous blocker (foreign foreground ownership) is removed by the user's absence.
- **Unresolved ownership question:** the four modified files and two untracked files predate this window. Inspect diffs before reshaping them; if they are the project's in-progress harness, they may be committed as one coherent milestone after the capture path proves out. If any were user edits, leave them unstaged.
- `docs/AUTONOMOUS_RE_HANDOFF.md` is historical, not current authority. It states there is no git repository at the project root (git works here), that no disposable runtime exists (`automation/disposable.py` implements one), and that game launch and scene loading require the user (`automation/render_capture.py` and `automation/monitored_run.py` launch autonomously). Its §2 runtime-provenance results and §11 do-not-redo list remain useful. Prefer live `git` output and the harness code over its environment claims.

## Last iteration

Wrote the two operating documents after verifying git status, `START_HERE.md`, `START_FULL_GAME.md`, `EVIDENCE_CONTRACT.md`, `docs/AUTONOMOUS_RE_HANDOFF.md`, `docs/RUNTIME_HARNESS_GAP.md`, the run-directory inventory, and the evidence inventory. Next iteration starts at **Current NEXT**.