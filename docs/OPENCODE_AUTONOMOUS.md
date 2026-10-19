# OpenCode 1 + official OmO

This is the active harness guide. Historical V2/custom-plugin instructions are retired
under `archive/opencode-v2-custom/`; do not execute their commands or load their plugins.
No RE iteration is part of migration diagnostics.

## Pinned installation and isolation

- Project-local Windows CLI: official npm `opencode-ai@1.19.3` (registry.npmjs.org),
  installed with `npm install --prefix .vendor/opencode-1.19.3 --save-exact opencode-ai@1.19.3`.
- Official OpenCode plugin: `oh-my-openagent@4.19.4`; **not** the incompatible-purpose
  v5 standalone Pi offering. The actual CLI loaded the plugin and Free DeepSeek replied.
- Project config: `opencode.json`; OmO migrated its own configuration into
  `.omo/omo.jsonc` with an `[opencode]` section. Keep that canonical file.
- Primary: `opencode/deepseek-v4.1-flash-free`. Free availability is temporary.
  All enabled OmO workers/categories use this exact model. Hephaestus is disabled:
  it otherwise selected a GPT model despite the non-GPT override.
- Native Goal is disabled after the reproduced4.19.4 continuation defect.
  Todo-continuation-enforcer/Atlas/start-work remain disabled; no competing driver.
  No paid fallback, API keys, auto-update, old retry plugin or custom RE loop.
  Ordinary todo planning and the existing guarded Ghidra MCP remain available.
- V2's original auth and history were not deleted. An initial diagnostic server
  received incorrectly shell-expanded XDG assignments and briefly opened the default
  profile before any API request. It was stopped immediately. The main DB/SHM times
  changed; the existing WAL time did not. Read-only integrity/ledger checks and a
  post-stop backup are recorded in `runs/omo-migration/default-profile-incident.json`.
  Byte-for-byte prelaunch DB identity cannot be asserted; no new schema migration
  was found. **Never start V1 against that directory or downgrade/restore its DB.**
  No global `opencode` launcher remains: V2 was removed, and the transient global V1
  alias was removed to prevent accidental opening of the V2 profile.

From the repository root, use this PowerShell block in a dedicated terminal:

```powershell
$profileRoot = Join-Path (Get-Location) 'local\opencode-omo-v1'
$env:XDG_DATA_HOME = Join-Path $profileRoot 'data'
$env:XDG_CONFIG_HOME = Join-Path $profileRoot 'config'
$env:XDG_CACHE_HOME = Join-Path $profileRoot 'cache'
$env:XDG_STATE_HOME = Join-Path $profileRoot 'state'
$env:OMO_SEND_ANONYMOUS_TELEMETRY = '0'
$env:OMO_DISABLE_POSTHOG = '1'
& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe
```

With the same environment, `& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe debug paths`
must show the project-local directories first. Do not use
`--continue` without selecting the exact intended session. OpenCode 2's Orca TUI
plugin remains preserved in the old user configuration, outside this isolated
profile; it has not been claimed compatible or copied into V1.

## Autonomous execution: installed4.19.4 BLOCKED

Installed OmO4.19.4 has native `/goal <objective>`, `/goal pause`, `/goal resume`,
`/goal clear` and `/stop-continuation`, but registration is not proof of operation.
The first real automatic continuation failed with `InvalidObjectiveError`.
Its minimum generated continuation is2016 characters against its2000-character
objective limit: the internal prompt is handled as a new objective in this tested
OpenCode1.19.3/OmO4.19.4 path. Shortening the user's objective is not a fix.
Goal is disabled again. Do not patch the package, create another adapter/loop, or
present an installed4.19.4 command as a verified autonomous launch.

The official4.14.1 package is a separately installed, compatible **candidate**:
its native Ralph passed two automatic continuations, a STOP checkpoint and native
cancel-before-abort, with193.07 seconds without late resumption. It is not activated
in `opencode.json`. Selecting that official version, or a verified upstream fix,
is a real remaining prerequisite; no silent downgrade has occurred.

The retired one-shot command is archived outside autoload at
`archive/opencode-one-shot-control/re-step.md`. No new manual command per ordinary
RE milestone is required by the revised protocol. Setup leaves
`runs/opencode-control/STOP` present and every owned executor stopped. Only the
operator may remove it when ready, after a working official driver is selected:

```powershell
Remove-Item .\runs\opencode-control\STOP
```

### Proposed official4.14.1 launch, NOT active in current4.19.4

After explicit selection/configuration of the tested official candidate, enter
this ONE native command in a fresh project TUI session:

```text
/ralph-loop "Автономно продолжай RE и реализацию игры с актуального Current NEXT в AUTONOMOUS_RE_STATE.md по активному плану и docs/OPENCODE_AUTONOMOUS.md. Последовательно выполняй итерации и переходы циклов без ручного re-step. Каждая итерация имеет отдельные durable begin/finish, N, проверку потребителя, cleanup, commit и отчёт; перечитывай status и STATE перед каждым begin. Дожидайся обязательных реальных Sol review/transition и Luna reporting до соответствующего продолжения. При STOP, явной отмене или блокере, требующем пользователя, вызови native cancel-ralph, сохрани pending и остановись без повторов. FULL_GAME_COMPLETE допустим только при выполнении всех критериев GLOBAL_PLAN, не после промежуточной вехи." --max-iterations=1000 --completion-promise=FULL_GAME_COMPLETE --strategy=continue
```

This is the actual4.14.1 parser's syntax, not a new project command.
`--max-iterations` caps native continuation turns, **not** RE starts or N.
Keep the TUI alive; do not resume an unrelated latest session. Only one primary
may own the checkout. The live setup baseline is RE-C027 r2,1/3 starts, NEXT1010;
always re-read live STATE/status instead of treating that snapshot as a launcher.

### Per-iteration and transition gates

Before EVERY substantive start, check STOP, pending/unfinished work, current
STATE/NEXT, active task plan and `python tools/re_workflow.py status`. Record a
separate durable begin, including failed/research/interrupted starts. Finish the
one meaningful milestone with actual consumer verification, evidence, owned
runtime cleanup, coherent commit and exactly one report/finish. Complete that
iteration's todos; future iterations live in STATE/plan, never blocked reminders.

Ordinary boundaries keep the authorized working native driver active: no
unconditional stop-continuation, new user command or full-project completion claim.
Re-read live files/status. At N or an early-review trigger, dispatch one real
Sol/re-strategist and WAIT for completed verified review/transition. After genuine
cycle closure/archive and successor activation, dispatch real Luna once and WAIT
for required completed reporting before corresponding continuation. Failures stay
pending and stop automation, not an endless retry. Never reset N/starts, manufacture
closure or alter model roles. Setup/reviews/reporting are not RE iterations.

### Native stop and limits

For the tested official4.14.1 candidate, use `/cancel-ralph` in the same session;
if a request/tool is already running, also interrupt that request and verify
idle/cleanup. The diagnostic used native cancel followed by the native abort API.
Actual keyboard Esc timing was not separately tested. Source also handles user
abort, but do not substitute a source assertion for the tested cancel sequence.

For the failed4.19.4 Goal, native `/goal pause` was verified to set status `paused`;
`/stop-continuation` clears Goal. Raw abort/Esc alone is not a Goal stop.
Do not use `skill(name="goal", arguments="pause")`: it sets a new objective.
These diagnostic controls do not make that driver's continuation functional.

STOP is a protocol checkpoint, not an OS filesystem watcher. The harmless4.14.1
primary read the real STOP and invoked official `cancel-ralph` at native iteration1.
On STOP, explicit cancellation, user-required blockers or unrecoverable
workflow/provider failure, stop/pause the selected driver and preserve pending
state without spin or false completion. A failed provider cannot be assumed able
to execute agent-side cancellation; native operator cancellation/quit remains
necessary. Neither Goal nor Ralph enforces RE accounting, ownership, specialist
receipts or protected-input rules. Those are explicit primary-agent duties.
No new plugin, watcher, daemon, scheduler, wrapper or filesystem ACL was added.

See `docs/OPENCODE_GOAL_VERIFICATION.md` for versions, receipts and raw evidence.

## Specialists and authentication

The native `re-strategist` / `re-results-reporter` definitions select discovered
`openai/gpt-6.1-sol` high / `openai/gpt-6-luna` medium. The isolated profile starts
without credentials; it does **not** inherit V2/OMP login. Do not copy credential
files, extract tokens, supply API keys, or silently route these agents to DeepSeek.
Native subscription access is not ready until the actual authentication/model
checks described in the migration verification record pass.

Until then, the sole operational specialist transport is the **existing** bounded
OMP bridge, not a new adapter. Supply a compact assignment file in the repository:

```powershell
python tools/omp_specialist_bridge.py --agent re-strategist --assignment-file runs/<id>/assignment.md
python tools/omp_specialist_bridge.py --agent re-results-reporter --assignment-file runs/<id>/assignment.md
```

Each invocation uses its existing `.omp/agents/` definition and @slow/@task role,
fresh bounded session and shared checkout. Require `routing_verified: true` and
completed status from the returned receipt; verify the actual child usage and output
before acknowledging lifecycle work. No recursive or concurrent duplicate specialist.
The reporter runs once per genuinely archived closed cycle, not per iteration.
Ownership/archive/reset/recovery rules in `AGENTS.md` and the cycle protocol remain
unchanged. A bounded requested specialist is not another autonomous primary.

Optional native authentication, in the same isolated PowerShell environment:
`& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe auth login --provider openai`.
Choose the supported ChatGPT subscription
browser method shown by the actual CLI; never choose API-key billing. This requires
user interaction. Then verify both native child sessions' recorded model/provider
and reasoning variant before switching transports. Do not run both dispatch paths.

## Evidence, rollback and returning to OMP

See `docs/OPENCODE_OMO_MIGRATION.md` for verified outcomes and limits. Complete
migration diagnostics/config backups are under ignored `runs/omo-migration/`;
`ROLLBACK.md` there includes exact restore steps and the saved offline V2 binary.
No credentials are committed. The original V2 user configuration is preserved.

Before rollback/OMP: cancel and quit OpenCode, leave STOP present, identify and stop
only owned OpenCode/diagnostic children, run workflow status, and confirm no unfinished
iteration or unresolved specialist lock. Restore global V2 only if desired:
`npm uninstall -g opencode-ai`; `npm install -g @opencode/cli@2.0.32`.
Restore backed-up project configs as one coherent unit, never the V2 database/auth.
Do not start two primaries. Close the dedicated PowerShell terminal to discard its
XDG overrides before using the original V2 profile. OMP configuration and role
mappings were not changed. Always obtain cycle/budget/NEXT from current STATE and
`re_workflow.py status`; historical migration baselines are not execution authority.
