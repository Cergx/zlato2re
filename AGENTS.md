# zlato2re Working Boundaries

These rules apply to every research and implementation session in this project.

## Start with the requested task

- An explicit operator task (including a short game command) uses task mode by default. Start from the request and [the current board](docs/RE_TASKS.md) when it affects the work. Read the relevant code or evidence ranges only. The historic cycle workflow below applies exclusively to an explicitly resumed OMP `/loop`.
- For a short action in an already open disposable game, use `game_window` or `python -m automation.game_command`. One tool result and the operator reply are enough. Keep using the raw result if an action fails; never resend an input whose outcome is unknown. Use the existing actor-aware driver when you need to target an actor.
- Standing operator authorization covers starting, closing, and restarting the game and DXWnd, attaching observers, and sending game input for project work in the disposable runtime. A narrower instruction for a particular task governs that task. Historical session-specific grants and pauses remain records of those sessions.
- Continue autonomous work during ordinary desktop activity. Do not wait for an idle interval or the operator to leave. If a pending game action needs focus, request it for the verified disposable game window, check that focus reached that window, and continue the pending task. After a focus interruption, recheck the game state before retrying an unsent gesture. Keep retrying focus at short intervals while the pending action is still useful. Never blindly replay a gesture that may have been delivered. This applies in both runtime modes and supersedes old run-local operator-away gates for these actions.
- For an investigative task, reuse the active run folder. Keep one task goal/budget, machine evidence, and one short outcome. Routine fixes, changed-condition retries and focused checks are work inside the task. Re-read prior material and request a specialist only when the task needs it. Record the actual elapsed time for operational work, including setup and reporting when available.

## Protected inputs and writable runtime

- Resolve machine-local paths from ignored `local/host.json` through `automation.host_paths`; do not hardcode host-specific input paths.
- Keep implementation, evidence, manifests, screenshots, traces, dumps, and other intentional project files inside resolved `project_root`.
- Treat configured `authoritative_zlato2` and `authoritative_dxwnd` as immutable inputs. Treat configured `legacy_zlato2` as strictly read-only reference material.
- `runtime/disposable/base` is the project-local baseline; `runtime/disposable/work` is the only writable game/DXWnd runtime. Use disposable copies for runtime changes and keep run outputs under `project_root/runs/`.
- Never transfer implementation, evidence, or research results into configured authoritative or legacy roots.

## Temporary game-resource copies and cleanup

- Create a full game copy only when isolation demands it; otherwise use the existing `runtime/disposable` runtime. Before creating one, check free space (the `prepare` path does) and clear only explicitly accounted reproducible copies if it is short; if that is not enough, record the blocker instead of writing a partial copy.
- When a check ends, remove from its temporary copy only reproducible game resources that are no longer needed. Keep reports, logs, screenshots, manifests, saves, unique fixtures and modified resources.
- Record for every copy the source root, per-file digests and how it was prepared (`runtime/disposable/baseline.json`).
- Use `automation.disposable.prune_reproducible_game_files` (dry run first, then `apply=True`). Removal additionally needs an explicit per-file entry in `accounted` with a non-empty check id and `finished: True`, and the file must not lie under an `active` root; an unaccounted, unknown-purpose or still-active copy is kept and reported. It removes only files inside a project-writable temp tree that carry an authoritative basename, hash byte-identically to that resource, are not git-tracked and are not hardlinked. Never reach files through a junction or symlink, and never delete a directory by name, age or a single hash match.
- Never delete configured authoritative or legacy roots, the required `runtime/disposable/base` and `work` trees, resources of active checks, evidence, or git-tracked files.

## Bounded runtime side effects

- A bounded experiment may cause normal transient Windows/tool runtime effects outside the repository, including `%TEMP%`, user-local AppData/cache, HKCU values, process/debugger state, and a trusted tool's driver/service runtime state.
- Such effects are permitted only as part of the named experiment, attributable to its tool/process tree, and not directed at protected authoritative paths. Incidental OS/tool writes are not automatically a blocker.
- Keep PML files and experiment logs, traces, screenshots, dumps, and other controllable outputs inside `project_root/runs/<id>/`. Record known external effects with Procmon or equivalent evidence when available; distinguish observed effects from unknowns.
- Identify persistent state that can affect reproducibility and restore/reset it when practically safe. If restoration is unsafe or unavailable, record the exact limitation; do not perform speculative cleanup.
- Avoid external autosaves or persistent game/config changes where practical; do not modify external DXWnd/game configuration as persistent state.
- Stop before an experiment that targets protected data, requires a global security-policy change, creates lasting persistence such as scheduled tasks, autostart entries, or unrelated durable services, bypasses a privilege boundary, or has an unbounded/unattributable persistent effect. Procmon's normal driver/service runtime lifecycle during a user-approved capture is explicitly permitted by rule 14; it is not a privilege bypass.

## Native dialogue scrolling

- When a native dialogue window needs scrolling, use exactly one hover followed
  by 15 left clicks at 3 Hz (`BURST@x:y*15` / `_burst_click`) and then re-check
  the page state. Do not use repeated hover-click cycles or `CLICK*count` for
  dialogue scrolling, and do not use a burst to choose a reply. Reply selection
  remains one state-gated click followed by a fresh page check.

## Native character delivery (RE-C664 corrective, confirmed 2981-2982)

- Native drives use `automation.native_delivery.NativeDelivery` (one mechanism extracted from the drive6-drive14 lineage); do not copy per-cycle driver scaffolding (gate/snap/pan/click/sampler) into new run drivers. Legs stay in the run driver; machinery lives in the module.
- Camera first, then ONE long order: pan the minimap until the final target point is inside the client rect, then a single click. Proven natively (2982): pan + one click on the T11 exit from the L1_3 gate — the hero paths the whole way and feet-entry fires the transition (~44 s, 1 order; the old multi-waypoint route took 176.3 s and ~10 orders).
- Click a walker-free mask cell, never the domain representative pixel blindly: the representative can sit on blocked decor (temple statue feet, 2982 PK2), where a click is not a move order and the hero never moves.
- Progress is observable state (snapshot polls). A stall (no movement ≥7 s) re-issues the same order at most once — this is also the combat wait-for-turn + re-click path — then stop and record the attained position. No intermediate waypoints without a recorded proven-stall reason; no repeats of known-dead points; no long motionless waits.
- The mechanism owns the position sampler: continuous through every leg, terminated in-driver. Input protection is unchanged (OMP control check per click, (pid, hwnd) window selection, gate assert before legs).
- Fast double-click ENABLES RUN (RE-C665 r2 corrective 2984, superseding the invalid 2982 probe whose ≥650 ms DOWN→DOWN exceeded DoubleClickSpeed 500 ms): with short holds (40 ms) and DOWN→DOWN 100–250 ms the hero runs at 205–210 px/s vs 104–105 px/s single-click (sampler common-segment, ×3 single controls). Use `NativeDelivery.goto(..., run_interval_ms=150)` on prep routes only (long repositioning); priced evidence legs stay single-click. Slow doubles (≥650 ms) do not register.
- Port side (2981): `walk_exit_plan` is pure planning (door assumptions snapshotted/restored, carried as plan `door_open`, applied only by `walk_exit_go` at execution); admissibility is fail-fast in `walk_exit_go` before any walking, with `walk_travel` as backstop. New exit edges join `WALK_EDGE_DESTINATIONS` only as exact tuples on bound native firings with a proven in-process handoff.

## Legacy reference

- For a subsystem already implemented in the configured `legacy_zlato2` tree, inspect its concrete code and resources as leads first; keep that tree read-only and never treat its playable or guessed behavior as authoritative.

## Elevation and implementation

- Ordinary Windows UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt. Never bypass UAC, store credentials, create a scheduled-task/service privilege bypass, disable security controls, or change global security policy.
- Before each intentional mutation, verify the destination is inside resolved `project_root` and is not inside any configured authoritative or legacy root. For game/runtime changes, verify it is under `runtime/disposable/work`.
- Use the existing `zlato2re` structure, configuration, and technology stack; inspect the repository before choosing tools or languages.
- If implementing the game or any part of it, implement it inside `zlato2re`; do not assume a language or framework before inspection.

## Task mode

- An investigative task can contain multiple attempts within its authorized goal and budget. Fix local harness issues and repeat the affected check after a material change. Preserve failed observations. Stop for an authorized boundary, a stop request or lack of a useful next step.
- Short game commands have their tool result and chat reply. Investigative tasks use a short goal/budget record, raw evidence and one final outcome. Review and independent reproduction are available when the conclusion needs them. Task mode does not consume historical cycle starts.
- Test-battery ownership: a red `python tests/run_all.py` result is the current session's problem, inherited or not; never dismiss failures as чужые. Triage every red file, group by root cause, and fix causes — including shared retained artifacts under `runs/` that producer tests delete or consumers implicitly depend on. Never green a test by weakening a check, deleting a test, lowering a floor, or re-pinning a hash/expectation without verifying the new behavior against code and evidence. Operator-gated Tk tests skip honestly when their gate refuses (explicit attended opt-in: `ZLATO2RE_TK_IDLE_BYPASS=1`; the gate itself stays unchanged for live work), and consumers of producer-owned retained artifacts install checked-in fixtures from `tests/fixtures/` rather than regenerating through a live producer. Finish stabilization work with a full green battery run (log in `runs/test-battery/latest.log`); rerun only failures with `python tests/run_all.py --rerun-failed`.
- Test mode (2026-12-15): ordinary changes verify with targeted + adjacent tests only (`python tests/run_all.py <name-substring> --log <file>` or the test file directly). A full battery runs at large integration milestones, significant cross-module risk, or after substantial accumulated change — not as automatic per-pass completion. Logs stay separated: the runner owns `runs/test-battery/latest.log` (full runs), `rerun.log` (`--rerun-failed`), and `--log <path>` for targeted runs; never redirect shell stdout into the runner's own log file. Load-sensitive real-Tk/retained-artifact files belong in the runner's serial set (c461 et al.), fixed there rather than by weakening assertions or per-pass rerun rituals.

## Explicit OMP loop continuation

- OMP's native `/loop` is the supported continuous driver. Only an explicit operator request resumes it. Follow [the cycle workflow](docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md) for its STATE header, active plan, start accounting, reviews, archives and results reporting. The historical workflow does not gate task mode. Standalone OpenCode/OmO continuation remains suspended.
- Preserve the existing `re-strategist` via `@slow`, `re-results-reporter` via `@task`, and verified specialist bridge for cycle work. Keep historical records and specialist ownership of the cycle files. Use the existing workflow to reconcile an unfinished start.
- Keep one authorized OMP primary per checkout. Before transfer, verify the former session stopped, requests and child tasks completed, and owner/session/process identity is known. Follow the workflow's emergency recovery for a crashed owner. Keep `runs/opencode-control/owner.json` and `runs/opencode-control/STOP` at their current paths. Only the operator clears STOP. Escape alone does not turn off OMP `/loop`; verify it is off before handoff.
