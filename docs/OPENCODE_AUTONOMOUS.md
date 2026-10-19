# OpenCode 1 + official OmO

This is the active harness guide. Historical V2/custom-plugin instructions are retired
under `archive/opencode-v2-custom/`; do not execute their commands or load their plugins.
No RE iteration is part of migration diagnostics.

## Pinned installation and isolation

- Project-local Windows CLI: official npm `opencode-ai@1.19.3` (registry.npmjs.org),
  installed with `npm install --prefix .vendor/opencode-1.19.3 --save-exact opencode-ai@1.19.3`.
- Official OpenCode plugin: `oh-my-openagent@4.14.1`, explicitly selected by the
  operator after its native Ralph verification. Both CLI and plugin are pinned.
- Project config: `opencode.json`; canonical4.14.1 OmO config:
  `.opencode/oh-my-openagent.json`. The4.19.4 `.omo/omo.jsonc` is archived outside
  autoload at `archive/opencode-omo4.19.4/omo.jsonc` for rollback.
- Primary: `opencode/deepseek-v4.1-flash-free`. Free availability is temporary.
  All enabled OmO workers/categories use this exact model. Hephaestus is disabled:
  it otherwise selected a GPT model despite the non-GPT override.
- Native Ralph is the sole continuation driver. Todo-continuation-enforcer,
  Atlas, start-work and ulw-loop are disabled; no competing driver or custom loop.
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
$ErrorActionPreference = 'Stop'
if (Get-Process -Name opencode -ErrorAction SilentlyContinue) { throw 'OpenCode is already running; reconcile ownership first.' }
$profileRoot = Join-Path (Get-Location) 'local\opencode-omo-v1'
$env:XDG_DATA_HOME = Join-Path $profileRoot 'data'
$env:XDG_CONFIG_HOME = Join-Path $profileRoot 'config'
$env:XDG_CACHE_HOME = Join-Path $profileRoot 'cache'
$env:XDG_STATE_HOME = Join-Path $profileRoot 'state'
$env:OPENCODE_CONFIG = Join-Path (Get-Location) 'opencode.json'
Remove-Item Env:OPENCODE_DISABLE_PROJECT_CONFIG -ErrorAction SilentlyContinue
$env:OMO_SEND_ANONYMOUS_TELEMETRY = '0'
$env:OMO_DISABLE_POSTHOG = '1'
$env:TMP = Join-Path $profileRoot 'tmp'
$env:TEMP = $env:TMP
$env:TMPDIR = $env:TMP
New-Item -ItemType Directory -Force $env:TMP | Out-Null
# Only when intentionally resuming RE, uncomment BEFORE opening the TUI:
# Remove-Item .\runs\opencode-control\STOP
& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe
```

With the same environment, `& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe debug paths`
must show the project-local directories first. Do not use
`--continue` without selecting the exact intended session. OpenCode 2's Orca TUI
plugin remains preserved in the old user configuration, outside this isolated
profile; it has not been claimed compatible or copied into V1.

## Active official autonomous Ralph

The operator selected official OmO4.14.1; it is now active in the existing isolated
OpenCode1.19.3 profile. Actual config loading registers `/ralph-loop`,
`/cancel-ralph` and `/stop-continuation`; Goal/start-work/ulw-loop/re-step are absent.
A real harmless working-profile Ralph request read the preserved STOP and invoked
native cancellation. MCP handshake confirms ghidra-mcp connected. Prior isolated
two-continuation and193.07-second cancel proof remains valid, labelled as isolated
rather than a new working-profile multi-iteration test.

The failed4.19.4 Goal and its2016/2000 limit failure remain historical evidence,
not the active driver or a pending version-choice prerequisite. No package patch,
new adapter/loop, model-role change, credential transfer or DB downgrade occurred.
See `docs/OPENCODE_OMO_ACTIVATION.md` for evidence and rollback.

The retired one-shot command is archived outside autoload at
`archive/opencode-one-shot-control/re-step.md`. No new manual command per ordinary
RE milestone is required by the revised protocol. Setup leaves
`runs/opencode-control/STOP` present and every owned executor stopped. Only the
operator may remove it when actually intending RE; version selection is complete:

```powershell
Remove-Item .\runs\opencode-control\STOP
```

### One native autonomous launch

With STOP intentionally removed by the operator, enter this ONE native command
in a fresh project TUI session:

```text
/ralph-loop "Автономно продолжай RE и реализацию игры с актуального Current NEXT в AUTONOMOUS_RE_STATE.md по активному плану и docs/OPENCODE_AUTONOMOUS.md. Последовательно выполняй итерации и переходы циклов без ручного re-step и без промежуточных запросов разрешения. Каждая итерация имеет отдельные durable begin/finish, проверку реального потребителя, cleanup, commit и ровно один отчёт; перед каждым begin перечитывай re_workflow.py status и STATE/NEXT. N — обязательная контрольная точка review, а не предел работы над проектом: на ней дождись завершённого проверенного Sol/re-strategist review, примени его исполнимое решение — продление того же цикла с конечным бюджетом до следующего review (python tools/re_workflow.py revise --receipt <путь>), пересмотр подхода в том же цикле либо честное закрытие цикла с выбором следующей полезной задачи (verify-transition + activate) — и продолжай без нового запроса пользователя. Исчерпание N, неполная приёмка и смена подхода не являются блокерами и не завершают задание; при достижении жёсткого максимума10 использованных стартов цикла допустимо только честное закрытие и перевыбор задачи. Один review на конкретное состояние, без повторного review того же состояния. Дожидайся реального Luna reporting после настоящего закрытия цикла до соответствующего продолжения. Сохраняй accounting: не сбрасывай N и старты, не переименовывай задачу ради бюджета, не создавай неучтённых запусков и не ослабляй приёмку. Вызови native cancel-ralph, сохрани pending и остановись без повторов только при: явной остановке пользователя, включая мягкую паузу; наличии runs/opencode-control/STOP (сам его не удаляй); действительно необходимом действии пользователя; невосстановимой ошибке инфраструктуры/провайдера после ограниченной диагностики; либо подтверждённом выполнении всей цели проекта. FULL_GAME_COMPLETE допустим только при выполнении всех критериев GLOBAL_PLAN, не после промежуточной вехи." --max-iterations=1000 --completion-promise=FULL_GAME_COMPLETE --strategy=continue
```

This is the actual4.14.1 parser's syntax, not a new project command.
`--max-iterations` caps native continuation turns, **not** RE starts or N.
Keep the TUI alive; do not resume an unrelated latest session. Only one primary
may own the checkout. Always re-read live STATE/`re_workflow.py status`; older
setup baselines (e.g. RE-C027 r2/NEXT1010) are historical, not a launcher.

### Per-iteration and transition gates

Before EVERY substantive start, check STOP, pending/unfinished work, current
STATE/NEXT, active task plan and `python tools/re_workflow.py status`. Record a
separate durable begin, including failed/research/interrupted starts. Finish the
one meaningful milestone with actual consumer verification, evidence, owned
runtime cleanup, coherent commit and exactly one report/finish. Complete that
iteration's todos; future iterations live in STATE/plan, never blocked reminders.

Ordinary boundaries keep the authorized working native driver active: no
unconditional stop-continuation, new user command or full-project completion claim.
Re-read live files/status. At N (the interval budget that ends in a mandatory review)
or an early-review trigger, dispatch one real Sol/re-strategist and WAIT for the
completed, verified review. The review must end in an executable decision —
`extend_budget` or `revise_approach` for the same cycle, or an honest close with a
successor task — and default then applies it (`python tools/re_workflow.py revise
--receipt <path>`, or `verify-transition` + `activate` for a close) and continues
without a new user command. `review_due` and `cycle_hard_max_reached` are decision
points, not stops: exhausting N, an incomplete acceptance verdict or a needed change
of approach never ends the authorized run by itself, and at the10-start ceiling only
honest closure and re-selection are allowed. Never re-dispatch a review for a state
whose review already completed. After genuine
cycle closure/archive and successor activation, dispatch real Luna once and WAIT
for required completed reporting before corresponding continuation. Failures stay
pending and stop automation, not an endless retry. Never reset N/starts/accounting,
drop a consumed start, rename the same task to gain budget, weaken acceptance,
manufacture closure or alter model roles. Setup/reviews/reporting are not RE
iterations.

### Native stop and limits

For active official4.14.1, use `/cancel-ralph` in the same session;
if a request/tool is already running, also interrupt that request and verify
idle/cleanup. The diagnostic used native cancel followed by the native abort API.
Actual keyboard Esc timing was not separately tested. Source also handles user
abort, but do not substitute a source assertion for the tested cancel sequence.

Operator sequence: preserve/create STOP from another project-root PowerShell;
if a request is busy, Esc interrupts it; then submit `/cancel-ralph`, wait for its
acknowledgement, and submit `/exit`. Confirm the command-picker selection if it
only autocompleted on the first Enter. The actual opening block and native
`/exit` were exercised in the working TUI and returned exit0. An emergency
interrupted RE start stays unfinished for recovery; never fabricate its finish.
STOP creation, without overwriting an existing marker:
`if (-not (Test-Path .\runs\opencode-control\STOP)) { New-Item .\runs\opencode-control\STOP -ItemType File | Out-Null }`.

Historically, failed4.19.4 Goal's native `/goal pause` set status `paused`;
`/stop-continuation` clears Goal. Raw abort/Esc alone is not a Goal stop.
Do not use `skill(name="goal", arguments="pause")`: it sets a new objective.
These diagnostic controls do not make that driver's continuation functional.

STOP is a protocol checkpoint, not an OS filesystem watcher. The harmless4.14.1
primary read the real STOP and invoked official `cancel-ralph` at native iteration1.
The authorized run stops only on: an explicit operator stop (including a soft pause),
an operator STOP marker, a genuinely user-only action, an unrecoverable
workflow/provider failure after bounded diagnosis, or verified completion of the whole
project goal. An ordinary milestone, N exhaustion, an incomplete acceptance verdict or
a change of approach are not stop conditions. On a stop, pause/cancel the selected
driver and preserve pending
state without spin or false completion. A failed provider cannot be assumed able
to execute agent-side cancellation; native operator cancellation/quit remains
necessary. Neither Goal nor Ralph enforces RE accounting, ownership, specialist
receipts or protected-input rules. Those are explicit primary-agent duties.
No new plugin, watcher, daemon, scheduler, wrapper or filesystem ACL was added.

See `docs/OPENCODE_OMO_ACTIVATION.md` for current readiness and rollback;
`docs/OPENCODE_GOAL_VERIFICATION.md` preserves the earlier diagnostic proofs.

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

### Roll back this activation to4.19.4

First cancel/interrupt/quit OpenCode and preserve STOP. From the repository root:

```powershell
$b = '.\runs\omo-4.14.1-activation-20261019\backup'
Copy-Item "$b\opencode.json" .\opencode.json -Force
Copy-Item "$b\.omo\omo.jsonc" .\.omo\omo.jsonc -Force
Remove-Item .\.opencode\oh-my-openagent.json
```

This restores the prior4.19.4 pin and disabled-Goal config, not working autonomy.
Do not restore/downgrade any database, authentication, STATE, plans or accounting.
Have factual/owned readiness notes reconciled before further execution. Both
official package caches remain available; full pre-change controls are in that
backup directory. No additional version approval is needed for the selected4.14.1.
