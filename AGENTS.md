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

## Persistent autonomous cycle workflow

- Before substantive RE, read `AUTONOMOUS_RE_STATE.md`, active `AUTONOMOUS_RE_TASK_PLAN.md`, `AUTONOMOUS_RE_REPORTS.md` and `reviews/workflow-status.json`; follow `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` and run `python tools/re_workflow.py status`. Record a durable iteration start before substantive work; failed/research-only/interrupted iterations count. OMP todo is the iteration execution plan, not the global/cycle plan.
- Only project agent `re-strategist` via existing `slow` role edits GLOBAL_PLAN, TASK_PLAN, LOOP, USER_ACTIONS and review/archive/transition files; it alone archives/resets active REPORTS. Default maintains factual STATE and its single Current NEXT, appends reports and owns pending/ack status. Only `re-results-reporter` via existing `task` role edits RESULTS_RU. Other agents must not modify these files; default may commit owner edits without rewriting them. These are workflow ownership rules, not filesystem ACLs.
- Cycles normally span3–5 dependent iterations through required-input producers, supported implementation and actual intended-consumer verification (N hard max10). Count every unique substantive start, including failed/interrupted work. Before exceeding N, or early only on achieved outcome, materially invalidated route/scope, necessary protected-file change, or repeated equivalent failures with no useful in-plan alternative, mark review pending and dispatch one fresh `re-strategist`; wait and verify completion. Keep immediate safety stops. Default may repair local queries/harnesses, follow new dependencies and change methods within target/boundaries without review; do not review after every iteration/local obstacle. Same-outcome revisions preserve cycle ID and accounting; never rename a cycle to escape N or create one per unresolved edge. Never duplicate a running reviewer, erase failed accounting or recursively dispatch reviews/advisors. Check role overrides/routing; never change mappings or silently use default.
- Dispatch fresh `re-results-reporter` once per genuinely closed archived cycle after successor planning/activation, and wait. A superseded plan revision is not a cycle close and gets no reporter. Reviews may be short; no word minimum. Preserve archive-before-reset, reporting recovery/idempotency and all starts/reports across revisions; never reset reports for an in-cycle revision. Keep failed reporting durably pending; editorial failure need not block valid work within budget. User recommendations are advisory except genuine prerequisites/authorization; no extra user approval gate beyond standing authorization/safety rules. Use compact assignments/file paths, not conversation/history dumps.
- Require both specialists to explicitly read `AGENTS.md` and `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` before work; installed OMP18.11.1 task children did not automatically receive the repo-rules block in the verified bootstrap. Keep supplied assignment compact; explicit reads do not imply passing the main conversation.
- Workflow entry checks and dispatch are instruction-driven, not an installed hook/daemon. Reviews/reporting/setup are not gameplay RE iterations; do not let bookkeeping dominate. Existing runtime/evidence/safety boundaries and one meaningful RE milestone per external invocation remain. Never start `/loop` yourself.

## OpenCode harness adapter

- OpenCode uses the pinned official OmO plugin and the isolated profile described in `docs/OPENCODE_AUTONOMOUS.md`. The native `/re-step` command performs one explicitly requested invocation, not a background loop. The old custom loop/retry sources are retired under `archive/opencode-v2-custom/`; never load or run them. Migration checks are not RE iterations. Keep only current-invocation work in native todos.
- Existing STATE, plans, accounting, ownership, runtime authorization and cleanup rules remain authoritative. OmO goal/start-work/Atlas are disabled. The official todo-continuation-enforcer may resume unfinished current-invocation work, never create another RE iteration; it does not implement the RE protocol. At a milestone boundary complete current todos and invoke native `skill` with `name: "stop-continuation"` before the final report. Entry checks and specialist dispatch remain instruction-driven, not an enforced hook. Do not start RE while `runs/opencode-control/STOP` exists; only an explicit operator action may clear it.
- Native specialist definitions remain registered as `re-strategist` (Sol/high) and `re-results-reporter` (Luna/medium). An isolated profile does not inherit subscription authentication. Until supported native subscription login and child-usage checks pass, use only the existing `tools/omp_specialist_bridge.py` fallback with the same `@slow` / `@task` roles and verified receipts; do not substitute DeepSeek, API keys, paid models or fallbacks. Read current verification/authentication limits in the OpenCode guide.
- Only one autonomous primary may own this checkout. Explicitly stop and reconcile OpenCode before returning to OMP. Bounded requested OMP specialists are not a second autonomous primary. Ownership and STOP checks are workflow policy, not filesystem/shell enforcement.
