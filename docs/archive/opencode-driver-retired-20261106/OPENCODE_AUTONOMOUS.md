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
- Primary and enabled OmO workers use the operator's current OpenCode configuration.
  This workflow imposes no model, provider or thinking-level requirements; model
  changes are not project-file changes. Hephaestus follows the same configuration.
- Native `/ralph-loop` is the OpenCode driver only when the explicit continue instruction selects this environment; OMP's existing `/loop` is its peer. Neither is a lifecycle substitute, and only one may own the checkout. The disabled Goal/start-work/ulw-loop paths remain disabled.
- No custom fallback, credential copying, auto-update, old retry plugin or custom RE loop. Ordinary todo planning and guarded Ghidra MCP remain available.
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
# Reconcile the shared owner/session and native continuation state; process presence or absence alone proves neither ownership nor safe handoff.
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
# STOP is shared. Never clear it here; only the operator may remove it after an explicit decision to resume.
# Open the native command only after the shared handoff, ownership and workflow gates pass.
& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe
```

With the same environment, `& .\.vendor\opencode-1.19.3\node_modules\opencode-ai\bin\opencode.exe debug paths`
must show the project-local directories first. Do not use
`--continue` without selecting the exact intended session. OpenCode 2's Orca TUI
plugin remains preserved in the old user configuration, outside this isolated
profile; it has not been claimed compatible or copied into V1.

## OpenCode native driver (one supported environment)

The operator selected official OmO4.14.1 in the isolated OpenCode1.19.3 profile.
The active config registers `/ralph-loop`, `/cancel-ralph` and
`/stop-continuation`; Goal/start-work/ulw-loop/re-step are absent. Prior harmless
native cancellation, MCP and isolated continuation diagnostics are retained in
`docs/OPENCODE_GOAL_VERIFICATION.md`; they are evidence about this installation,
not a requirement to choose OpenCode. OMP's existing `/loop` is an equal driver.

The failed4.19.4 Goal and its2016/2000 limit failure remain historical, not an
active driver or version-choice prerequisite. Do not patch packages, add an
adapter/loop, transfer credentials, alter model-role routing or downgrade a DB.
See `docs/OPENCODE_OMO_ACTIVATION.md` for this profile's provenance.

The retired one-shot command remains archived at
`archive/opencode-one-shot-control/re-step.md`. No setup command may remove
`runs/opencode-control/STOP`: the marker applies to both environments, only the
operator clears it, and an explicit continue instruction does not clear it.
Before opening the TUI, apply the shared owner handoff in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`; a live or ambiguous owner blocks launch.
Use the dedicated profile block above, then continue only when all shared gates
pass.

### One native autonomous launch

In the selected OpenCode TUI, use the native command below. It reads the current
repository context at runtime; it is not a second RE protocol.

```text
/ralph-loop "Continue the whole project from the authoritative AUTONOMOUS_RE_STATE.md Current NEXT and active AUTONOMOUS_RE_TASK_PLAN.md. Before substantive work, read the live compact STATE header through mode, Iteration and sole Current NEXT; read additional STATE history and canonical evidence when the current task or recovery requires it. Also read AGENTS.md, AUTONOMOUS_RE_LOOP.md, AUTONOMOUS_RE_GLOBAL_PLAN.md, AUTONOMOUS_RE_TASK_PLAN.md, AUTONOMOUS_RE_USER_ACTIONS.md, AUTONOMOUS_RE_REPORTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, docs/OMP_AUTONOMOUS.md, docs/OPENCODE_AUTONOMOUS.md, reviews/workflow-status.json, and run python tools/re_workflow.py status. Apply LOOP's verification authority: focused checks are not the whole suite, skips are not executed passes, and C155 permits known foreground-free checks and terminal smoke, not blanket full-suite/desktop execution. Use the shared lifecycle: one meaningful milestone per durably begun iteration; verify the real intended consumer, clean up owned runtime, commit only owned changes, and finish/report before the next begin. Count every unique durable start including failed, research-only, partial and interrupted work. Before each begin, check shared STOP, pending review/reporting/accounting, unfinished IDs and sole-primary ownership. The explicit continue instruction selects its receiving environment as the sole primary; never run both native drivers concurrently. Verify old-driver native stop/exit, session/owner identity, active requests and children before handoff; process presence/absence or stale owner fields alone prove nothing. Reconcile stale ownership only with session-specific inactivity evidence. Resume an existing unfinished ID and its artifacts; never create a duplicate begin. Use only the named OMP specialist roles: re-strategist via @slow, re-results-reporter via @task. Wait for real completion; independently verify each receipt, role, agent identity, success, actual usage and result. Missing proof keeps the gate pending. Never substitute the primary/default agent, change model-role mappings, weaken acceptance, reset accounting, duplicate a specialist, or rewrite historical results. N and the hard cycle maximum are review/closure decision points, not stops or reasons to request new RE permission. Preserve standing authorization across iterations and cycle transitions. STOP and soft pause apply to both drivers; never switch automatically, never clear STOP yourself, and preserve pending state. Use only the selected session's documented native stop control at a stop. Stop only for the shared whole-task conditions in AUTONOMOUS_RE_LOOP.md and AGENTS.md; claim project completion only after all GLOBAL_PLAN acceptance is independently verified." --max-iterations=1000 --completion-promise=FULL_GAME_COMPLETE --strategy=continue
```

This is the verified native OmO4.14.1 syntax. `--max-iterations` limits driver
turns, not RE starts or review budgets. Keep this TUI alive; never resume an
unrelated session. Re-read live files/status after each turn. STOP already present
is a launch blocker; do not remove it from this command or this guide.

### Per-iteration and transition gates

Before EVERY substantive start, check STOP, pending/unfinished work, the live compact
STATE header through mode, Iteration and sole Current NEXT, active task plan/reports
and `python tools/re_workflow.py status`; read additional history/evidence on demand. Record a
separate durable begin, including failed/research/interrupted starts. Finish the
one meaningful milestone with actual consumer verification, evidence, owned
runtime cleanup, coherent commit and exactly one report/finish. Complete that
iteration's todos; future iterations live in STATE/plan, never blocked reminders.

Ordinary boundaries keep the selected authorized native driver active: no
unconditional stop-continuation, new user command or full-project completion claim.
Re-read live files/status. At N (the interval budget that ends in a mandatory review)
or an early-review trigger, dispatch one real `re-strategist` via OMP `@slow` and WAIT for the
completed, verified review. The review must end in an executable decision —
`extend_budget` or `revise_approach` for the same cycle, or an honest close with a
successor task — and default then applies it (`python tools/re_workflow.py revise
--receipt <path>`, or `verify-transition` + `activate` for a close) and continues
without a new user command. `review_due` and `cycle_hard_max_reached` are decision
points, not stops: exhausting N, an incomplete acceptance verdict or a needed change
of approach never ends the authorized run by itself, and at the10-start ceiling only
honest closure and re-selection are allowed. Never re-dispatch a review for a state
whose review already completed. After genuine
cycle closure/archive and successor activation, dispatch `re-results-reporter` via OMP `@task` once and WAIT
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

#### Emergency/crash exit without `/cancel-ralph` receipt

For a live OpenCode session, use `/cancel-ralph`, interrupt a busy request if
needed, and verify the native loop/request/children are inactive. If a process
crash prevents that command or receipt, do not infer that cancellation occurred:
the absent receipt is incomplete history, not proof of current execution. Apply
the shared bounded crash-exit recovery procedure in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`. It requires exact owner/session/process
binding and a current inventory of OpenCode/server/request/child/specialist
execution, plus fresh STOP and workflow/accounting checks.

Do not reopen or resume the old session during recovery. Record current
non-executability and explicitly leave historical cancellation unproven. Any
surviving or unmapped executor, active/unresolved request or child, uncertain
session identity, or incomplete inventory blocks release; identify the exact
missing observation. Never use process termination to manufacture a cancel
receipt.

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

## OMP specialist roles and dispatch

The existing `.omp/agents/` definitions route `re-strategist` through `@slow`
and `re-results-reporter` through `@task`. OMP's current model assignments to
those roles are operator-owned and may change at any time; the workflow imposes
no model, provider or thinking-level allowlist and requires no project-file
change when a role's model changes.

The isolated OpenCode profile does not inherit OMP authentication. Do not copy
credential files, extract tokens or supply credentials to bridge calls. Do not
substitute OpenCode native subagents, the primary/default agent or another OMP
role for lifecycle specialists.

Use the existing bounded OMP bridge, not a new adapter. Supply a compact
assignment file in the repository:

```powershell
python tools/omp_specialist_bridge.py --agent re-strategist --assignment-file runs/<id>/assignment.md
python tools/omp_specialist_bridge.py --agent re-results-reporter --assignment-file runs/<id>/assignment.md
```

Each invocation uses the named `.omp/agents/` definition and its assigned OMP
role, a fresh bounded session and the shared checkout. Accept lifecycle work
only when the receipt verifies the actual invoked role, agent identity,
successful execution, observed child usage and a non-empty final result.
Provider/model usage is retained as factual provenance, never compared with a
fixed expectation. Missing or unverifiable proof keeps the gate pending.
Do not recursively or concurrently duplicate a specialist. Dispatch the
reporter once per genuinely archived closed cycle, not per iteration.
Ownership, archive/reset and recovery rules in `AGENTS.md` and the cycle
protocol remain unchanged. A bounded requested specialist is not another
autonomous primary.


## Evidence and cross-environment handoff

See `docs/OPENCODE_OMO_MIGRATION.md` for migration provenance and
`docs/OPENCODE_OMO_ACTIVATION.md` for this profile's activation evidence. These
historical setup files do not select the future primary or authorize changing any
OpenCode/OMP model or role configuration.

To transfer from this OpenCode primary to OMP, use the shared handoff in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`: for a live session, stop natively with
verified `/cancel-ralph`/exit controls and confirm loop/request/children and
owner/session identity are inactive. If emergency exit left no cancellation
receipt, use the approved crash-exit recovery procedure; do not fabricate
historical cancellation. Preserve STOP and every pending accounting/review/
reporting gate. Process absence alone does not certify a handoff. If an iteration
is unfinished, resume its same begin and artifacts only after the old primary is
inactive; never start a new ID until it is finished. An explicit OMP continue
instruction selects OMP only after these checks pass. Do not restore/downgrade a
database, change configuration, clear STOP or run both primaries.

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
