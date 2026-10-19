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
- No API keys, paid fallback, auto-update, retry plugin or goal/start-work/Atlas.
  Official todo auto-continuation is enabled only for unfinished current-invocation
  work, not automatic RE iteration starts. OmO auxiliary MCP services are disabled; retain the
  existing guarded Ghidra MCP transport instead.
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

## One explicitly requested RE invocation

Migration ends with `runs/opencode-control/STOP` present and no running executor.
Launching the TUI alone is not authorization to remove that marker. When the
operator actually wants to resume, the operator may remove it in the repository:

```powershell
Remove-Item .\runs\opencode-control\STOP
```

Then issue native `/re-step` in the TUI. This declarative project command does not
implement a loop or an adapter. It requires authoritative STATE/task plan/reports,
`python tools/re_workflow.py status`, due/pending specialist dispatch, durable begin,
one supported milestone, real verification, cleanup, one report, scoped commit and
single Current NEXT. The official `todo-continuation-enforcer` resumes an idle
session with unfinished current todos after a 2-second countdown; this is not an
external invocation and must never create a new RE start. After the milestone and
required review/reporting, complete current todos and call native `skill` with
`name: "stop-continuation"` before the final report. It cancels countdowns and marks
the session stopped. Use a fresh session for the next explicitly requested iteration.
There is no repeated custom runner or unattended goal loop. OmO does not read the
RE budget or dispatch specialists itself: `/re-step` plus authoritative instructions
require those operations. This is policy, not technical shell/filesystem enforcement.

To stop auto-continuation, issue native `/stop-continuation` in that same session.
To interrupt an already-running tool/model request, also use native cancellation
(Esc in the TUI; the diagnostic checks exercise the equivalent session-abort API).
Recreating STOP prevents a next RE invocation by policy but does not kill a current
request. Quit OpenCode and verify owned children are gone before starting OMP.
Never leave future work in current todos. See the migration report's continuation
addendum for the actual timer-aware tests and their limits.

For the carried baseline (status must still say next1007, C0263/4), the later
operator launch is: use the isolated PowerShell block above, explicitly remove STOP
only when ready to authorize RE, start the TUI, create a fresh session with `/new`,
then issue `/re-step 1007`. The optional argument must match status.next_iteration;
it cannot force an old/new ID. `/new` is the standard
[TUI new-session command](https://opencode.ai/docs/tui/#new).
Keep the TUI alive for native idle/timer continuation. The real auto-continuation
checks used a persistent official `serve` process; do not assume a standalone
one-shot `run` command preserves idle timers after its client exits.

Iteration1007's durable begin consumes the fourth C026 start, including a failed or
interrupted attempt. Finish/reconcile that iteration and its single report, then
require real Sol review before another substantive start. Do not automatically
close C026, extend N, reset accounting or begin1008. If Sol genuinely archives a
closed cycle and activates its successor, invoke real Luna once on that archived
cycle. Keep a failed review/reporting marker durable. The next RE milestone still
requires a new explicit external invocation; new-plan work is never a current todo.
This paragraph describes the carried migration baseline, not a competing Current NEXT.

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
mappings were not changed. RE-C026 r1 remains 3/4 starts, next iteration1007;
migration neither begins1007 nor closes/revises the cycle.
