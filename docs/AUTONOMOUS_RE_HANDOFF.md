# Autonomous runtime / reverse-engineering handoff

Scope: start the next OMP session on autonomous harness construction. Do not resume door reverse engineering unless the harness requires a validation fixture.

## 1. Current project state

- Project root: `G:\ws\zlato2re`.
- Current repository metadata: no `.git` directory exists at the project root. `git branch --show-current`, `git status --short`, and `git diff` fail with `not a git repository`. Branch: **N/A**. Git status: **unavailable**. Do not infer the sibling `G:\ws\zlato2` branch; that is a different, immutable project.
- Writable boundary: only `G:\ws\zlato2re`. External games, DLLs, saves, DXWnd, and resources are read-only inputs.
- No commit was made.

Files created or modified during the current session:

- `tools/_native_door_registration_probe.py` — modified. Added candidate census mode, module/hash validation, `--door-postguard`, cleanup verification, caller tracking, and bounded state-change samples for `field_3BC`, `field_3C8`, `field_3CC`, and `field_3D0`.
- `evidence/native-client-kind20-candidates-20260923.json` — created.
- `evidence/native-client-door-ab-20260923.json` — created; summary with limitations.
- `evidence/native-client-door-temporal-20260923.json` — created; compact one-PID temporal evidence.
- `docs/AUTONOMOUS_RE_HANDOFF.md` — this file.

Earlier evidence that must not be lost:

- `evidence/native-client-2e1fc-validated-20260923.json` — first module-validated runtime hit.
- `evidence/native-client-2e1fc-attempt-20260923.json` — blocked historical attempt; do not overwrite.
- `runtime/current-goldenland-34464.png` — scene screenshot used by the validated hit.
- `tools/_native_door_registration_probe.py` — current runtime probe; preserve before refactoring.

The project has no current Git status to distinguish staged, unstaged, or untracked changes. Treat the listed files as uncommitted working-tree changes in the filesystem.

## 2. Last proven runtime result

Evidence path: `evidence/native-client-door-temporal-20260923.json`.
Fuller summary: `evidence/native-client-door-ab-20260923.json`.
Raw session artifact: `artifact://10264` in the prior OMP session; no separate raw capture file was written under `G:\ws\zlato2re`.

Runtime provenance:

- PID: `36144`.
- Executable: `E:\Games\zlato22\GoldenLand.exe`.
- Validated Client module: `E:\Games\zlato22\Client.dll`.
- Client base: `0x12000000`.
- Client size: `1441792` bytes.
- Client SHA-256: `fbf2134b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`.
- Window/build evidence from the earlier validated run: `GoldenLand v1.3 (Apr 19 2004 10:44:02)`.
- Target: `Client.dll + RVA 0x2E1FC`, loaded VA `0x1202E1FC`.
- Software INT3 original byte `0x57`, armed byte `0xCC`, restored byte `0x57`; restoration verified.
- Expected caller return: `0x1202E1C2` (`Client.dll + 0x2E1C2`).

Candidates from the 25-second same-PID temporal capture:

| derived drawable | embedded record | initial state | temporal result |
|---|---|---|---|
| `0x13B73C70` | `0x13B7402C` | `field_3BC=0`, `field_3C8=0x14`, `field_3CC=1`, `field_3D0=0` | at `t=1790177628.1131966` (`t-first_hit ≈14.818s`), `field_3BC 0→1` and `field_3D0` entered an animation/value sequence; `field_3C8` later appeared as `0x13`; at `t≈1790177636.963` (`≈23.667s`), `field_3BC 1→0` and `field_3D0→0` |
| `0x13B74068` | `0x13B74424` | `field_3BC=0`, `field_3C8=0x16`, `field_3CC=1`, `field_3D0=0` | no discrete transition observed |

Classification:

- **PROVEN:** both records reached the validated kind-`0x20` handler in one PID; candidate 1 changed `field_3BC` `0→1→0`; candidate 1 showed `field_3C8` `0x14→0x13`; candidate 2 stayed unchanged; breakpoint cleanup restored the original byte.
- **Correlation only:** the candidate-1 activation/animation sequence temporally overlaps the user's reported close/wait/open interaction window.
- **OPEN:** which transition is close versus open; whether either pointer is the visible door; resource identity; door index; save identity; semantic meaning of `field_3D0`.
- Do not promote the temporal correlation to a proven door identity or polarity.

The earlier first-hit evidence is separate and remains useful: `evidence/native-client-2e1fc-validated-20260923.json` records PID `34464`, the same Client base/hash, embedded record `0x13B09A9C`, derived drawable `0x13B096E0`, raw kind `0x220`, masked kind `0x20`, `field_3BC=0`, and `field_3C8=0x14`. It explicitly did not prove a door/resource mapping.

## 3. Reproduce the current runtime experiment

The current probe validates the loaded `Client.dll` path, base, size, and SHA-256 before arming the breakpoint. It requires a live process and may cause the game to exit after debugger detach; use one long attach if temporal interaction is required.

### Launch

```powershell
cd G:\ws\zlato2re
G:\ws\zlato2re\runtime\launcher\start-dxwnd.cmd
```

Expected: DXWnd starts using `E:\Games\dxwnd\dxwnd.exe /R:1`. Failure: missing DXWnd, profile, wrapper, or external runtime write. The launcher changes working directory to `E:\Games\dxwnd`; it is not an isolated disposable-runtime launcher.

### Load scene and determine PID

User action is currently required: launch through DXWnd, focus the game, load a known save/scene, and leave the target state visible.

```powershell
tasklist /FI "IMAGENAME eq GoldenLand.exe"
```

Expected: one live `GoldenLand.exe` row and PID. Failure: no row, wrong executable, or process exits before attach. Save filename/hash and exact door identity are not currently automated.

### Validate module and start the probe

```powershell
cd G:\ws\zlato2re
python tools\_native_door_registration_probe.py 25 <PID> --door-candidates --no-drive
```

Expected: stdout contains `client_module` with path `E:\Games\zlato22\Client.dll`, base `0x12000000`, the expected SHA-256, `0x1202e1fc` armed as `cc`, candidate records, and cleanup with restored byte `57`. Failure conditions: PID gone, Client.dll not loaded, hash mismatch, unreadable target byte, debug attach failure, or failed restoration.

For the post-guard point only:

```powershell
python tools\_native_door_registration_probe.py 10 <PID> --door-postguard --no-drive
```

This arms `Client.dll + 0x2E214`. It is a generic post-guard observation mode, not a door semantic proof.

### Interaction and stop

User action is still required for a controlled temporal run: perform exactly one known interaction while the long probe remains attached, then wait for the probe duration to expire. Do not detach and reattach between baseline and action if same-PID evidence is required.

The probe prints JSON to stdout, followed by a cleanup JSON object. Save the console output inside `G:\ws\zlato2re` if needed, then inspect the candidate `state_changes`, `last_sample`, timestamps, and cleanup status. The probe does not automatically create the final evidence summary; the operator must write a project-local evidence JSON with provenance and limitations.

### Inspect evidence

```powershell
python -m json.tool evidence\native-client-door-temporal-20260923.json
python -m json.tool evidence\native-client-kind20-candidates-20260923.json
```

Expected: valid JSON with explicit `PROVEN`, correlation-only, and `OPEN` claims. Failure: missing artifact, malformed JSON, absent module/hash provenance, or claims stronger than the raw samples.

## 4. Runtime environment

Known real paths from `runtime/manifest.json` and filesystem checks:

| item | path | status / boundary |
|---|---|---|
| project | `G:\ws\zlato2re` | writable |
| DXWnd executable | `E:\Games\dxwnd\dxwnd.exe` | exists; external read-only input |
| DXWnd game runtime | `E:\Games\zlato22` | exists; contains `GoldenLand.exe`, `Client.dll`, `Server.dll`, `dare.dll`, `protect.dll`, `version.dll`, `dxwnd.ini`; external read-only input |
| original runtime | `E:\Games\zlato2` | exists; external read-only input |
| DXWnd saves | `E:\Games\zlato22\Saves` | external read-only input; preserve originals |
| original saves | `E:\Games\zlato2\Saves` | external read-only input; preserve originals |
| launcher wrapper | `G:\ws\zlato2re\runtime\launcher\start-dxwnd.cmd` | project-local launcher script |
| launcher shortcut | `G:\ws\zlato2re\runtime\launcher\dxwnd_zlato2.lnk` | project-local shortcut; manifest source points to immutable `G:\ws\zlato2\dxwnd_zlato2.lnk` |
| DXWnd profile | `E:\Games\dxwnd\dxwnd.ini` | external read-only input |
| wrapper DLL | `E:\Games\zlato22\version.dll` | exists; external read-only input |

Known launch requirements:

- Use DXWnd profile `/R:1` through the provided shortcut or wrapper.
- System scaling requirement in manifest: `100% system scale`.
- The probe can force the game window foreground for its built-in input helper, but focus is not reliably maintained by all old helper scripts.
- The runtime must load `version.dll` from the DXWnd runtime directory.
- Refresh `runtime/inventory.json` with `python tools/snapshot_runtime.py` before native tracing, but do not overwrite external saves.
- A disposable runtime/copy is not currently implemented. Do not launch a configuration that inevitably writes outside `G:\ws\zlato2re` without first solving that boundary.

## 5. Existing automation/probe tooling

| tool/script | purpose | works? | last verified command | limitations |
|---|---|---:|---|---|
| `runtime/launcher/start-dxwnd.cmd` / `runtime/launcher/dxwnd_zlato2.lnk` | launch DXWnd profile and GoldenLand runtime | YES | `cmd /c runtime\launcher\start-dxwnd.cmd` → `E:\Games\dxwnd\dxwnd.exe /R:1` | Starts external DXWnd/game paths; no disposable config/save redirection; external-write safety remains unresolved |
| `tools/_native_door_registration_probe.py` | WOW64 attach, Client.dll validation, INT3 at `0x2E1FC` or `0x2E214`, memory reads/writes, temporal candidate sampling, cleanup | YES | `python tools/_native_door_registration_probe.py 25 36144 --door-candidates --no-drive` | Requires live user-launched process; debugger detach has coincided with game exit; stdout is not a durable evidence file; door polarity/resource identity unresolved |
| `tools/snapshot_runtime.py` | Hash original and DXWnd executables/DLLs/saves into `runtime/inventory.json` | YES | `python tools/snapshot_runtime.py` | Reads external runtime; default output is project-local inventory; does not copy or isolate saves |
| `tools/validate_trace.py` | Validate JSONL against `TRACE_SCHEMA.md` | YES | `python tools/validate_trace.py <trace.jsonl>` | Requires all schema record classes; current native probe does not emit this schema |
| `probe/trace_recorder.cpp` / `probe/recorder_smoke.cpp` | C++ JSONL recorder and compile smoke target | compile target only | see `probe/README.md` | Not attached to Client.dll hooks; not a live native recorder |
| `replay/trace_validate.cpp` | portable replay compile marker | compile marker | see `START_HERE.md` | Not the structural JSONL gate; use `tools/validate_trace.py` |
| `tools/_native_sendinput_click.py` | foreground validation, mouse click, screenshot through PIL | LIMITED | script source only; hard-coded `hwnd=16125160`, `pid=20468` | Stale hard-coded window/PID; must be generalized before autonomous use |
| `tools/_native_click_frames.py` | click and capture before/after frames | LIMITED | script source only; hard-coded `hwnd=62982574`, `pid=24948` | Stale handles/PIDs; useful implementation pattern, not reusable as-is |
| `tools/_native_ui.py` | enumerate GoldenLand window, print geometry, click, send key codes, screenshot | YES for primitive | `python tools/_native_ui.py ...` | Requires foreground/focus; coordinates are caller-supplied; no scene/readiness detector |
| `tools/_native_dxwnd_attach_trace.py` / `_native_dxwnd_child_trace.py` | DXWnd/process attachment tracing | UNKNOWN current run | inspect script usage | Not revalidated in this session; external process lifecycle and output paths require review |
| `tools/_native_eip_sample.py` | WOW64 EIP sampling | UNKNOWN current run | inspect script usage | No current smoke result in this handoff |
| `tools/_native_shared_field_watch.py` / `_native_weather_breakpoint_probe.py` | other native watch/breakpoint probes | UNKNOWN current run | inspect script usage | Narrow historical experiments; do not assume reusable harness APIs |
| `tools/_native_play_immediate.py`, `_native_enter_immediate.py`, `_native_nav_immediate.py`, `_native_sendinput_preset.py`, `_native_dik_preset.py` | input/navigation presets | UNKNOWN current run | inspect script usage | Old scene-specific coordinates/timing; not autonomous fixture navigation |
| `tools/_native_activate_shot.py`, `_native_click_capture.py`, `_native_foreground_capture.py` if present | foreground screenshot/click helpers | UNKNOWN current run | inspect script usage | Validate paths before use; avoid hard-coded stale PIDs |

## 6. What the agent can do autonomously

| capability | result | evidence / limitation |
|---|---|---|
| launch ordinary processes | YES | Python, PowerShell, Git, DXWnd executables are callable; external game launch is constrained by write-boundary rules |
| enumerate PIDs | YES | `tasklist`; probe window enumeration |
| enumerate loaded modules | YES | probe uses Toolhelp `Module32FirstW/NextW` |
| attach/debug process | YES | `DebugActiveProcess`, WOW64 debug events, software INT3 were validated |
| read process memory | YES | `ReadProcessMemory` in current probe |
| write process memory | YES | `WriteProcessMemory` / `VirtualProtectEx` in current probe; restore is verified |
| send keyboard/mouse input | YES | `SendInput`/User32 primitives exist in probe and UI helpers; coordinates and focus remain manual/fragile |
| screenshots | YES | PIL `ImageGrab` helpers and project-local runtime screenshots exist |
| run PowerShell | YES | `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` |
| run Python | YES | Python `3.14.6`, `C:\Users\serfe\AppData\Local\Python\bin\python.exe` |
| run Git | YES | Git `2.45.1.windows.1`; no Git repository at this project root |
| clone GitHub repositories | UNKNOWN | Internet/GitHub clone was not tested; do not assume network or permission |
| download/install dependencies | UNKNOWN | Not tested; do not install during harness bootstrap without explicit need |
| launch GUI applications | YES | DXWnd and GoldenLand paths exist; external write side effects are unresolved |
| kill/restart GoldenLand | YES as OS primitive, not exercised here | `taskkill`/process APIs are available; do not kill a user process without an explicit harness step |
| copy runtime directory | YES as filesystem operation, not yet implemented | Must copy into project-local disposable runtime and avoid modifying external originals |

## 7. External tool availability
Tool-index lookup was unavailable: neither `G:\ws\zlato2re\tool-index.md` nor `G:\ws\tool-index.md` exists. Availability claims below come from direct executable/package/path checks only.


| tool | result | exact path / version |
|---|---|---|
| Ghidra | installed, not in PATH | `C:\Users\serfe\AppData\Local\ghidra_12.1.2_PUBLIC`; `support\analyzeHeadless.bat`; version inferred from directory name |
| `analyzeHeadless` | installed, not in PATH | `C:\Users\serfe\AppData\Local\ghidra_12.1.2_PUBLIC\support\analyzeHeadless.bat` |
| Java | installed, in PATH | `C:\Program Files\Microsoft\jdk-21.0.11.10-hotspot\bin\java.exe`; OpenJDK `21.0.11` LTS |
| Frida Python package | not available in current Python | `importlib.util.find_spec('frida') == None` |
| Frida CLI | not in PATH | `where frida` returned no path; installation status outside PATH is unknown |
| x32dbg / x64dbg | not in PATH and not found in searched standard user/program-file roots | no executable path found |
| Python | installed, in PATH | `C:\Users\serfe\AppData\Local\Python\bin\python.exe`; `3.14.6` |
| Git | installed, in PATH | `C:\Program Files\Git\cmd\git.exe`; `2.45.1.windows.1` |
| PowerShell | installed, in PATH | `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`; version not captured because shell quoting corrupted the probe command |
| DXWnd | installed, not in PATH | `E:\Games\dxwnd\dxwnd.exe` |

“Installed but not in PATH” is intentionally distinguished from “not found”: Ghidra and DXWnd are usable by absolute path; Frida/x64dbg status is not equivalent to installation proof.

## 8. Manual dependencies

Current user-dependent steps:

| manual dependency | current requirement | automation primitive that could remove it |
|---|---|---|
| launch game through DXWnd | user currently launches the GUI/runtime | isolated launch wrapper with redirected config/save paths |
| load a known save/scene | no reliable save/scene detector | copied save fixture plus deterministic keyboard macro and readiness detector |
| identify the target visible door | no visual object detector | screenshot/state detector or fixed fixture camera |
| keep focus on GoldenLand | old helpers require foreground focus | window activation plus focus verification/retry |
| perform door interaction | user currently closes/opens the door | validated keyboard/mouse macro with input acknowledgement |
| report action timing | exact manual timestamps unavailable | harness-controlled input event timestamp and synchronized capture clock |
| reset state after capture | process often exits after debugger detach; no fixture reset | disposable runtime/save copy and process supervisor |

## 9. Requirements for an autonomous harness

Do not implement in this handoff. Minimum capabilities:

### Already available

- Absolute-path DXWnd launcher and runtime manifest.
- Runtime hash inventory generator.
- Process/module enumeration and Client.dll SHA-256 validation.
- WOW64 attach, memory read/write, INT3 patching, breakpoint restoration.
- Basic User32 input and screenshot primitives.
- JSON evidence and JSONL validation conventions.

### Missing

- A disposable project-local runtime or redirected DXWnd/game config and save tree.
- Deterministic save fixture selection and hash verification.
- Process supervisor that launches DXWnd, discovers GoldenLand child PID, waits for readiness, and restarts safely.
- Focus/readiness detector based on window state plus screenshot/state evidence.
- Generalized keyboard/mouse macro layer with event timestamps and acknowledgement.
- A capture format that stores baseline/action/result in one PID with stable relative timestamps.
- Automated extraction of raw probe stdout into project-local evidence JSON.
- Reset/rollback after a failed run.

### Uncertain

- Whether GoldenLand can be launched with all writes redirected without changing behavior.
- Whether a copied runtime can run independently of registry/current-directory assumptions.
- Whether save loading can be made deterministic through keyboard automation alone.
- Whether DXWnd exposes a reliable readiness signal for this profile.
- Whether process exit after debugger detach is caused by the probe, game anti-debug behavior, or runtime lifecycle.

Target autonomous cycle:

```text
restore fixture
→ launch through DXWnd
→ discover GoldenLand child PID
→ detect known scene/save readiness
→ attach instrumentation
→ capture baseline
→ send timestamped input
→ capture result
→ compare normalized evidence
→ terminate/reset disposable runtime
```

## 10. Knowledge/evidence to read first

Read only these files initially:

1. `START_HERE.md` — project startup order and whole-game scope.
2. `START_FULL_GAME.md` — launch, inventory, save, and resource boundaries.
3. `runtime/manifest.json` — real runtime, DXWnd, wrapper, and launcher paths.
4. `runtime/inventory.json` — recorded external hashes and save inventory.
5. `tools/_native_door_registration_probe.py` — current validated attach/patch/cleanup implementation.
6. `evidence/native-client-2e1fc-validated-20260923.json` — first module-validated runtime hit.
7. `evidence/native-client-kind20-candidates-20260923.json` — bounded census result.
8. `evidence/native-client-door-temporal-20260923.json` — latest same-PID temporal observation and explicit unknown polarity.
9. `evidence/native-client-door-ab-20260923.json` — fuller temporal summary and limitations.
10. `probe/README.md` — x86 recorder boundary and non-claims.
11. `replay/README.md` — portable replay boundary.
12. `TRACE_SCHEMA.md` — intended normalized evidence contract.
13. `EVIDENCE_CONTRACT.md` — evidence/provenance rules.
14. `tools/README.md` — utility conventions and inferred/native fact separation.
15. `runtime/launcher/start-dxwnd.cmd` — actual DXWnd launch command.

## 11. Things the new session should not redo

- Do not restart Server allocator research.
- Do not repeat a broad Client static pass.
- Do not repeat old address-assumed captures.
- Do not re-prove module validation already recorded in `native-client-2e1fc-validated-20260923.json`.
- Do not redo the already established function boundaries around `0x1202E1FC`, the embedded argument, and the `0x2E1C2` caller return.
- Do not claim a door identity or open/closed polarity from the temporal candidate sequence.
- Do not repeat temporal correlation without adding automation for exact action timestamps and visual/state proof.
- Do not write into `G:\ws\zlato2`, `E:\Games\zlato2`, or `E:\Games\zlato22`.
- Do not install new tools or modify the host solely to continue reverse engineering.
- Do not implement the harness in this handoff task; this document is the stop point.

## 12. Immediate recommendation

The first engineering step should be to build a project-local disposable-runtime launcher/supervisor that copies or redirects the DXWnd profile and saves, discovers the GoldenLand child PID, records readiness and input timestamps, and resets the fixture after each run.
