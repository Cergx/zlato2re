# zlato2re Working Boundaries

These rules apply to every research and implementation session in this project.

## Protected inputs and writable runtime

- Resolve machine-local paths from ignored `local/host.json` through `automation.host_paths`; do not hardcode host-specific input paths.
- Keep implementation, evidence, manifests, screenshots, traces, dumps, and other intentional project files inside resolved `project_root`.
- Treat configured `authoritative_zlato2` and `authoritative_dxwnd` as immutable inputs. Treat configured `legacy_zlato2` as strictly read-only reference material.
- `runtime/disposable/base` is the project-local baseline; `runtime/disposable/work` is the only writable game/DXWnd runtime. Use disposable copies for runtime changes and keep run outputs under `project_root/runs/`.
- Never transfer implementation, evidence, or research results into configured authoritative or legacy roots.

## Bounded runtime side effects

- A bounded experiment may cause normal transient Windows/tool runtime effects outside the repository, including `%TEMP%`, user-local AppData/cache, HKCU values, process/debugger state, and a trusted tool's driver/service runtime state.
- Such effects are permitted only as part of the named experiment, attributable to its tool/process tree, and not directed at protected authoritative paths. Incidental OS/tool writes are not automatically a blocker.
- Keep PML files and experiment logs, traces, screenshots, dumps, and other controllable outputs inside `project_root/runs/<id>/`. Record known external effects with Procmon or equivalent evidence when available; distinguish observed effects from unknowns.
- Identify persistent state that can affect reproducibility and restore/reset it when practically safe. If restoration is unsafe or unavailable, record the exact limitation; do not perform speculative cleanup.
- Avoid external autosaves or persistent game/config changes where practical; do not modify external DXWnd/game configuration as persistent state.
- Stop before an experiment that targets protected data, requires a global security-policy change, creates lasting persistence such as scheduled tasks, autostart entries, or unrelated durable services, bypasses a privilege boundary, or has an unbounded/unattributable persistent effect. Procmon's normal driver/service runtime lifecycle during a user-approved capture is explicitly permitted by rule 14; it is not a privilege bypass.

## Elevation and implementation

- Ordinary Windows UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt. Never bypass UAC, store credentials, create a scheduled-task/service privilege bypass, disable security controls, or change global security policy.
- Before each intentional mutation, verify the destination is inside resolved `project_root` and is not inside any configured authoritative or legacy root. For game/runtime changes, verify it is under `runtime/disposable/work`.
- Use the existing `zlato2re` structure, configuration, and technology stack; inspect the repository before choosing tools or languages.
- If implementing the game or any part of it, implement it inside `zlato2re`; do not assume a language or framework before inspection.
