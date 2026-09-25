# zlato2re Working Boundaries

These rules apply to every research and implementation session in this project.

## Protected projects and authoritative game data

- Keep implementation, evidence, manifests, screenshots, traces, dumps, and other intentional project files inside `G:/ws/zlato2re`.
- `G:/ws/zlato2`, `E:/Games/zlato2`, and `E:/Games/zlato22` are immutable authoritative projects/installs. Never patch, overwrite, delete, move, or persistently alter their executables, DLLs, saves, configuration, or game data.
- Treat external executables, DLLs, resources, saves, fixtures, and DXWnd/game installations as read-only on disk. They may be read or launched for a bounded experiment; use project-local disposable copies for changes.
- Never transfer implementation, evidence, or research results into `zlato2` or another project.

## Bounded runtime side effects

- A bounded experiment may cause normal transient Windows/tool runtime effects outside the repository, including `%TEMP%`, user-local AppData/cache, HKCU values, process/debugger state, and a trusted tool's driver/service runtime state.
- Such effects are permitted only as part of the named experiment, attributable to its tool/process tree, and not directed at protected authoritative paths. Incidental OS/tool writes are not automatically a blocker.
- Keep PML files and experiment logs, traces, screenshots, dumps, and other controllable outputs inside the run directory under `G:/ws/zlato2re/runs/`. Record known external effects with Procmon or equivalent evidence when available; distinguish observed effects from unknowns.
- Identify persistent state that can affect reproducibility and restore/reset it when practically safe. If restoration is unsafe or unavailable, record the exact limitation; do not perform speculative cleanup.
- Avoid external autosaves or persistent game/config changes where practical; do not modify external DXWnd/game configuration as persistent state.
- Stop before an experiment that targets protected data, requires a global security-policy change, creates lasting persistence such as scheduled tasks, autostart entries, or unrelated durable services, bypasses a privilege boundary, or has an unbounded/unattributable persistent effect. Procmon's normal driver/service runtime lifecycle during a user-approved capture is explicitly permitted by rule 14; it is not a privilege bypass.

## Elevation and implementation

- Ordinary Windows UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt. Never bypass UAC, store credentials, create a scheduled-task/service privilege bypass, disable security controls, or change global security policy.
- Before each intentional file mutation, verify its destination is inside `G:/ws/zlato2re`.
- Use the existing `zlato2re` structure, configuration, and technology stack; inspect the repository before choosing tools or languages.
- If implementing the game or any part of it, implement it inside `zlato2re`; do not assume a language or framework before inspection.
