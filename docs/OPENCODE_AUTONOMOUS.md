# OpenCode autonomous execution

This harness adapter does not replace AGENTS.md, factual STATE, active plans or
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`. Their accounting, ownership, native
launch/input/cleanup boundaries and one meaningful RE milestone per external
invocation remain authoritative. No migration setup/check starts an RE iteration.

## Executor and specialists

The primary is explicitly `opencode/deepseek-v4.1-flash-free`, never the paid
`deepseek-v4.1-flash` or another fallback. Free availability is temporary. Stop on
provider/authentication/unavailability errors; do not purchase, enable billing,
copy credentials or silently select another model. OMP remains installed.

Dispatch the two specialist roles as OpenCode's native subagents, configured in
`opencode.json` and launched with the native `subagent` tool from the primary
session:

| role | native agent | model |
| --- | --- | --- |
| re-strategist | `re-strategist` | `openai/gpt-6.1-sol#high` |
| re-results-reporter | `re-results-reporter` | `openai/gpt-6-luna#medium` |

The agents carry the existing OMP specialist instructions (only the routing
sentences differ) and their existing file-ownership rules; the primary's
`subagent` permission allows exactly these two and denies every other agent. The
`openai` provider uses the existing ChatGPT/OAuth connection, so no API key or
paid model is involved. Verify the real route from the child session's recorded
usage (`agent`, `model`, `cost`) before accepting a result — never from the
requested configuration or from the agent's own claim. Persist the routing
receipt in existing pending status when a real review/report is due. No
recursive/duplicate reviews. Do not dispatch DeepSeek subagents to bypass
specialist ownership.

Fallback only (when native subagents are unavailable): the bounded OMP bridge,
which reuses OMP subscription authentication and the same specialist
definitions.

```text
python tools/omp_specialist_bridge.py --agent re-strategist --assignment-file runs/<run>/strategist-assignment.md
python tools/omp_specialist_bridge.py --agent re-results-reporter --assignment-file runs/<run>/reporter-assignment.md
```

Require a successful routing-verified receipt before accepting its completion.
The bridge and the native agents are bounded specialists, not autonomous OMP
executors.

On due/early review follow the existing request-review, archive-before-reset,
receipt verification, STATE alignment and activate protocol exactly. The reporter
runs only after a genuinely closed cycle and successor activation; acknowledge
with `reported`. Editorial failure stays pending, not a second strategy review.
Diagnostic assignments write only dedicated migration artifacts and never plans,
cycle results or accounting. The migration does not close or revise C026.

## Tools and state

OpenCode loads root AGENTS.md. Its `skills.paths` points at existing `.omp/skills`:
read applicable SKILL.md before using its procedure. `skill://`, `xd://`, OMP
memory, eval, RTK interception, task metadata and OMP todo do not transfer as APIs.
Use OpenCode native read/edit/bash/skill tools and existing Python/Windows runners.
Read images with the native image-capable read tool; never infer screenshot gates
from text or sample counts. Resolve host paths through `automation.host_paths`.
Reuse existing authorized disposable launch/input/capture procedures, not an
attach-only substitute. Keep full logs under runs and return bounded summaries.

Use native todos only for work executable in the current invocation; future work
belongs solely in STATE's single Current NEXT and the active task plan. Start
fresh compact file-backed context per external invocation, not unrelated latest
sessions or the entire historical corpus. Read authoritative files selectively.

File ownership is workflow policy, not a shell-write sandbox. A tool permission
does not enforce ownership or protected-root safety. Verify every write target.

## Entry points

Use `python tools/opencode_autonomous.py once` for one invocation, or `repeat`
for sequential external invocations. `check` is a migration-only diagnostic;
`repeat --check` repeats diagnostics without consuming an RE iteration. Stop via
`python tools/opencode_autonomous.py stop` (graceful: finish the current bounded
invocation, start no next one), or Ctrl+C (interrupted; reconcile before resume).
A stop marker persists until explicit `resume`; never clear it automatically.

Never run another OMP/OpenCode autonomous executor concurrently. The runner lock
covers this adapter; manual OMP execution must obey the same ownership rule.
An interrupted/unresolved executor marker requires operator reconciliation, not
blind deletion or terminating unrelated processes. Before OMP fallback, stop this
runner, verify its process/runtime cleanup and accounting, then launch OMP from
this same checkout and continue durable STATE. Never start `/loop` during setup.

## Visible TUI loop (same session, no headless session)

The optional loop `.opencode/plugins/re-loop.js` repeats work in the *visible*
session the operator armed it in, so every invocation keeps its messages, tool
calls and permissions on screen. It is one project plugin: `.opencode/plugins/` is
auto-discovered and hot-reloaded, so adding or editing it needs **no restart** of
the TUI, its local server or the config. Its runtime state is
`runs/opencode-loop/` (`state.json`, `log.jsonl`, `status.txt`, `driver.lock`) and
never shares a file with the headless runner's `runs/opencode-control/`.

Commands, typed in the TUI session that should do the work:

| command | effect |
| --- | --- |
| `/re-loop-start [N]` | arm RE mode for this session and send invocation 1 using `.opencode/re-loop-prompt.md`, whose milestone contract mirrors the headless `work_prompt()`. `N` defaults to 3, hard maximum 10. |
| `/re-loop-diag [N]` | arm diagnostic mode: the same bounded sends with a built-in read-only prompt (no RE, no accounting change), for verifying the loop itself. |
| `/re-loop-stop` | forbid the **next** send. The invocation already running keeps going; interrupt that one separately with the TUI's normal Esc. |
| `/re-loop-status` | print arm state, counters, stop reason, prompt file, competing-executor and STOP-marker state. Starts no model turn. |

Where to read status: `/re-loop-status` writes the same snapshot to
`runs/opencode-loop/status.txt` (last notice overwrites it);
`runs/opencode-loop/state.json` carries
`enabled/mode/sessionID/sent/remaining/stopReason/run/baseline`; `runs/opencode-loop/log.jsonl` appends the durable record
(`arm`, `decide`, `sent`, `boundary` for `session.inbox.delivered` and
`session.execution.succeeded`, `terminal`, `halt`, `stop`, `pump-end`, `notice`).
`driver.lock` exists only while a run is armed.

Behaviour: one invocation at a time, in the session that armed the loop. Each prompt
is queued (`delivery: "queue"`), so it is delivered when that session next goes idle —
an invocation armed from inside a running turn starts after that turn ends. The next
send happens only if the previous invocation succeeded **and** the shared
`runs/opencode-control/STOP` marker is absent **and** accounting is clean **and**
(RE mode) a new iteration was durably consumed **and** the exact free model
`opencode/deepseek-v4.1-flash-free` is available **and** no other executor owns the
checkout. Every failure mode — failed/interrupted/timed-out invocation, missing or
disabled free model, competing executor, unclean accounting, no durable progress,
send bound reached, delivery/terminal timeout — halts the loop instead of retrying.
The loop never creates a session, never interrupts one, and never uses
`ctx.session.synthetic()` (measured on 2.0.32: it starts a model turn in the loop's
own session). Notices go to `status.txt`/`log.jsonl`, never into the session.

Guard checks that must be re-run after any plugin edit: `node
tools/re_loop_selftest.mjs` (pure helpers and source invariants; also registered as
`tests/test_re_loop_plugin.py`). The loop is a second autonomous executor by
definition, so it must not run beside the headless runner, OMP or another executor;
one invocation consumes one RE iteration exactly like any other external invocation.

## Local retry-delay plugin (main executor, transient 5xx)

`.opencode/plugins/retry-backoff.js` (auto-loaded project plugin, plain
`{ id, setup }` default export) re-times retries of the main executor only:

- scope: `model.providerID === "opencode" && model.id === "deepseek-v4.1-flash-free"`
  (the primary executor's model) with `error.status` in 500/502/503/504 and a
  `provider.*` error type. Other models, the Sol/Luna specialists, other providers
  and every non-transient failure are untouched;
- delays: retry 1 → 15 s, retry 2 → 30 s, retry 3 → 60 s, retry 4 and later → 120 s,
  applied as `max(OpenCode's own proposal, that delay)`, so a longer delay OpenCode
  already proposed — including a provider `Retry-After` it honoured — is never
  shortened;
- it never changes OpenCode's retry decision: `decision.retry` is only read and the
  replacement is `{ ...event.decision, delay }`, so a failure OpenCode will not retry
  is never made retryable, the attempt count is OpenCode's own, and the built-in
  attempt cap is unchanged;
- it calls no session API at all — no `prompt`, no `synthetic`, no `interrupt`, no new
  execution, no `continue`, no tool or file access — so it cannot re-send a request,
  start a turn or cancel anything. Every decision (agent, model, status, attempt,
  proposed and applied delay) is appended to `runs/retry-backoff/log.jsonl`. The
  policy is idempotent, so a plugin hot-reload that leaves an extra registration
  behind changes nothing (the second pass sees its own delay as "not shorter").
  `opencode plugin list` on the running server shows the plugin as loaded:
  `zlato2re.retry-backoff  local  .opencode/plugins/retry-backoff.js`.

Supported API, and why the delay is the only lever: `ctx.session.hook("retry",
handler, { providerID: "opencode" })`, the V2 promise-plugin "Retry policy" hook that
is embedded in 2.0.32 (`@opencode/plugin/promise/session`). OpenCode calls it from the
retry-decision driver in `SessionRunner.runStep` (`retry: (cause, error, retryable) =>
te.decide({ cause, error, agent, model, hook: fe.retry, retry })`, byte 145,927,627)
before it computes the wait, and the handler receives `{ sessionID, agent, model,
error, attempt, decision }`. That driver is reached only from the agent-loop path
(the other `.retry(` call sites in the bundle are redis/audio/git/export code), so the
hook belongs to the main executor rather than a title/compaction/generate request.
A 5xx is classified as `ProviderInternal → "provider.internal"` (byte 145,141,959).
There is no configuration knob for any of this — the embedded config schema has no
retry/attempt/backoff field, the schedule is a literal, and the V2 docs state "The
built-in maximum attempt count remains a hard limit"; an *unbounded* retry would need
an OpenCode change, not a parameter.

Checks to re-run after any edit:

```powershell
node tools/retry_backoff_selftest.mjs      # 22 checks: pure policy, no provider call
python tests/test_retry_backoff_plugin.py  # registered in tests/run_all.py (floor 2)
```

Controlled end-to-end diagnostic (no provider traffic): a local fake endpoint answers
every request with the configured transient 5xx, and the env-gated `model.request`
redirect plugin (`ZLATO2RE_RETRY_DIAG_BASE_URL`) is copied into `.opencode/plugins/`
for the run and removed afterwards. The harness drives the documented API
(`POST /api/session`, `POST /api/session/{id}/prompt`,
`POST /api/session/{id}/interrupt`) against its own `opencode serve` instance:

```powershell
python tools/retry_backoff_diag.py --report runs/retry-backoff/diag-report.json
```

On 2026-10-18 that run observed, for session `ses_eb0ee86a9ffe6W72NQ7h9Ck3e0`
(`outcome: interrupted`, no request reached the real provider): the hook fired with
`error.type=provider.internal`, `status=503`, `attempt=2`, where OpenCode proposed
1696 ms and the plugin applied 15000 ms; then `attempt=3`, 3969 ms → 30000 ms. The two
attempts hit the fake endpoint 15.36 s apart, i.e. the applied delay really spaced the
retries, and after `POST /api/session/{id}/interrupt` during the second wait
(`interrupted: true`) no further attempt arrived in the following 40 s while the
cancelled wait still had ≈25 s to run. Two entries of the schedule were verified
end-to-end; the whole 15/30/60/120 series and the never-shorten rule are pinned by the
self-test.

A second run whose fake endpoint answered with `Retry-After: 45` (session
`ses_eb0e613edffeZXJBcJvKk4PEPj`) shows the plugin changing nothing where OpenCode was
already slower: `attempt=2` proposed 45000 ms against its 15000 ms → `applied=false`
("OpenCode proposed 45000ms, not shortened"), the attempts stayed 45.36 s apart, and
the same interrupt again left no later attempt (50 s window).

**Esc**: the installed TUI keybind table binds `session.interrupt` to `"escape"`
("Interrupt current session", bundle byte 137,935,455) and the client action posts
`/api/session/:sessionID/interrupt` (byte 138,623,882) — the exact endpoint the
diagnostic called during a live retry wait. Pressing Esc in the operator's visible
session was deliberately not automated (it would interrupt the operator's own
session), so the keypress itself is static evidence while the cancellation and the
absence of further attempts are measured. Neither the RE loop nor accounting is
involved: this plugin is independent of `/re-loop-*`.

## Installed baseline and operator commands

Verified on native Windows: OpenCode **2.0.32** from the npm package `@opencode/cli`
(installed with the officially documented
`npm install -g "@opencode/cli" --registry=https://registry.npmjs.org`); the OpenCode
1 package `opencode-ai` (1.19.3) is uninstalled. Package/CLI evidence is retained
under `runs/opencode-migration/`, and the exact upgrade, hashes and observed results
under `runs/opencode-v2-migration/MIGRATION.md`. Sources: https://opencode.ai/docs/
(Windows npm installation), https://opencode.ai/docs/cli/ (run) and
https://opencode.ai/v2/docs/console/models/ (distinct Free model ID/pricing).
The installed CLI and its resolved configuration, rather than newer schema names,
are the version-specific authority.

From a terminal at this checkout:

```powershell
python tools/opencode_autonomous.py check
python tools/opencode_autonomous.py once
python tools/opencode_autonomous.py repeat
```

In a second terminal, request graceful stop:

```powershell
python tools/opencode_autonomous.py stop
```

After the current invocation exits, inspect its returned `runs/opencode-invocations/`
log/result and `python tools/re_workflow.py status`. To resume after a graceful stop:

```powershell
python tools/opencode_autonomous.py resume
python tools/opencode_autonomous.py repeat
```

After interruption/failure, inspect `runs/opencode-control/owner.json`, the exact
owned process tree, specialist receipts/locks, runtime cleanup and unfinished report
accounting. Recover the interrupted iteration first; then use
`python tools/opencode_autonomous.py reconcile`. It refuses live/unresolved
ownership or unfinished accounting; it does not kill native processes or erase
reports. Logs persist. `repeat --max-invocations 2` bounds repetition when desired.
No repeat run was left active during migration.

OMP fallback: request stop, wait for the runner to exit, verify no unresolved
executor/specialist/native ownership, then run `.omp\\omp-project.cmd` from CMD
with a continuation request referencing authoritative STATE and active plan.
Do not use an unrelated resumed conversation to guess the next iteration.
OMP installation, role mappings, authentication and existing runtime tooling
remain unchanged. The adapter lock is not global enforcement against manual OMP.

Free requests passed with **zero OpenCode stored credentials**; no login or
billing action was needed at migration time. The native specialists run on the
existing ChatGPT/OAuth `openai` connection (cost 0, no API key); the OMP bridge
fallback reuses OMP's own subscription login. If Free later
becomes unavailable, stop: do not add billing or choose a fallback. If an actual
authentication error requests login, use supported `opencode auth login` only for
the intended provider; credentials must not enter this repository. OMP specialist
login problems must be resolved through `omp login`, never credential-file copying.

## Tool limits and retained accounting

Ghidra MCP reuses ignored `.omp/mcp.json` through
`tools/opencode_ghidra_mcp.py`, preserving strict selectors and disabled
script/debugger gates. It connects to the existing loopback backend; it does not
launch or take ownership of that backend. If unavailable, use the existing
`tools\\ghidra\\start_mcp_backend.cmd` procedure after checking no duplicate backend
or project owner. The initial Windows `execve` transport failed discovery; inherited
stdio via `subprocess.call` fixed it. Image read/skill/MCP metadata checks succeeded;
pixel descriptions are not actor identity or a semantic screenshot gate.

RTK 0.50.0 is installed, but no OMP interception hook was copied. Use explicit RTK
commands only when useful; native bounded tools and file-backed complete logs
remain available. OMP memory, internal URLs, eval state and automatic task delivery
are not OpenCode features and are not prerequisites of this adapter.

Migration baseline: STATE high-water **1004**, **RE-C026 r1**, no pending review and
no unfinished iteration. The applied V2 migration consumed nothing: iteration **1005**
was later consumed by the real RE invocation
`ses_eb375c8ceffeB1v1DUQlG2b4Lg` (2026-10-18T06:25:55Z, `passed`), so current
accounting is **counted_iterations 2** of `N=4`, iteration ids `[1004, 1005]`,
`next_iteration 1006`, `reporting: null`, `decision: execute`.
STATE's sole NEXT remains unchanged: change fixed staging method, obtain settled
native detour arrival, then integrate the supported mover/viewer subset.
No plan, cycle, report, result or gameplay claim was created by migration or by the
adapter work.
Preserved unrelated paths/hashes and complete diagnostic logs are in
`runs/opencode-migration/baseline.json` and `working-tree-before.txt`.

## Verified migration result

(This section records the **V1-era** adapter verification, when specialists were
dispatched through the OMP bridge on provider `openai-codex`. V2 dispatches them as
native subagents on the `openai` provider instead; see the V2 section below.)

`evidence/opencode-migration.json` records the baseline, actual primary exports,
specialist receipts, failed checks and recovery checks. Both real specialist
dispatches were initiated by the free primary: Sol `gpt-6.1-sol` at high, Luna
`gpt-6-luna` at medium, provider `openai-codex`. A strategist scratch proof and
returned reporter diagnostic reached this checkout; no actual strategic review
or cycle-result entry was manufactured.

The bridge loads the existing specialist body/role policy rather than copying
credentials or pretending OpenCode inherits OMP aliases. Its per-run overlay
disables advisor/prewalk, automatic model fallback, autolearn and optional semantic
`find`: that tool's external judge returned HTTP402 during the first diagnostic.
The initial overlay retry still requested the disabled tool and was corrected to
omit it from the runtime allowlist. Ordinary `read/grep/glob` remain available;
OMP fallback settings and role mappings were not globally changed. Local recovered
tool errors remain logged, not treated as a new strategic-review trigger; final
process/provider errors, missing final result or wrong actual routing still fail.

One-shot reads/commands, MCP, image/skill ingestion, paid-override rejection,
duplicate-primary rejection, graceful repeat stop and interrupted-run recovery
were exercised. These diagnostics do not prove future gameplay outcomes or remove
normal evidence/cleanup requirements. No authentication or other user action is
currently required before the first real `once` invocation.

## OpenCode 2.0 migration (applied and verified)

The installed client is OpenCode **2.0.32** from the npm package `@opencode/cli`
(the binary is also exposed as `opencode2`); the OpenCode 1 package `opencode-ai`
is uninstalled, so `opencode.cmd` and `opencode2.cmd` are both 2.0.32. V1 and V2
cannot share the `opencode` command, and neither may be updated while its own
`opencode.exe` is still executing. The PowerShell `.ps1` shims are blocked by this
host's ExecutionPolicy; use `.cmd` or the exe.

Applied project changes:

- `opencode.json` is the V2-native config, regenerated by
  `runs/opencode-v2-migration/build_v2_config.py` from `.omp/agents/*.md` (only the
  routing sentences differ from the OMP definitions). V2 uses `permissions` and
  `policies` (`provider.use`); the V1 `permission` / `enabled_providers` /
  `whitelist` forms are gone, and the **last matching rule wins**, so broad rules
  come first and their exceptions after them. V1 **rejects** this file
  ("V2 permissions are not supported by OpenCode V1 ... or run opencode2"), so it
  must not be reverted while V2 is installed.
- `tools/opencode_autonomous.py` is version-aware: `opencode_major()` selects the V1
  provider-whitelist guard or the V2 provider-policy/title-agent guard, the V2 `run`
  invocation adds `--auto` (unattended; explicit `deny` still applies), and
  `verify_config` merges V2's list-of-sources `debug config` output.
- The free primary is unchanged: `opencode/deepseek-v4.1-flash-free` is the root
  `model`, the `re-executor` agent model and the `title` agent model. OpenAI stays an
  allowed provider through `policies`, using the existing ChatGPT/OAuth connection —
  no API key and no paid model.
- Routing is proven from the session's recorded usage
  (`opencode api get /api/session/<id>` and `/api/session/<id>/message`), because the
  V2 `opencode session export` transcript is normalized and carries no provider
  identity; the V1 `opencode export` command no longer exists.

Verified after the upgrade (receipts in
`runs/opencode-v2-migration/native-specialist-receipts.json`):

- `opencode2 debug config` and `debug agents` exit 0; the resolved project document
  keeps the free primary, `default_agent: re-executor`, the deny-all `provider.use`
  policy with `opencode` + `openai` allowed, and both specialists with their variants
  (`openai/gpt-6.1-sol#high`, `openai/gpt-6-luna#medium`).
- A native `re-strategist` diagnostic child (`ses_eb2499754ffe1rcpnep3bkRJXP`) and a
  native `re-results-reporter` diagnostic child (`ses_eb2485b23ffeiU93GnfRM7isan`)
  each recorded `agent`, `model` and `cost 0` in their own usage records — proof that
  the free primary really dispatched them, rather than their own claim. Both changed
  no plan, cycle result or accounting.
- The earlier real RE invocation `ses_eb375c8ceffeB1v1DUQlG2b4Lg` ran as
  `re-executor` on `opencode/deepseek-v4.1-flash-free` only.
- The two global Orca plugins are **V2-compatible and need no porting**: they branch
  on `ORCA_OPENCODE_PLUGIN_API === "v1"` and otherwise export the V2
  `{id, server, setup, tui}` shape; `opencode2 plugin list` shows both loaded, and the
  log records their load plus a plugin reconciliation (13 plugins) with no plugin
  error. `~/.config/opencode/cli.json` is the V2 terminal config auto-migrated from
  `tui.json` (`plugin` → `plugins`).
- `tools/opencode_ghidra_mcp.py` still reaches the existing loopback Ghidra backend,
  `.omp/skills` resolves as the skills path, and image reads work through the native
  read tool.

Not yet exercised: the headless `run --format json` event shape and session
discovery under the adapter. Confirm it with a single
`python tools/opencode_autonomous.py check` (migration diagnostic, not an RE
iteration) the next time the loop is set up. Compaction stays at the defaults
(`auto: true`, `keep.tokens: 15000`, `buffer` = 10% of the model context limit); no
threshold was introduced in configuration.

Rollback, exact commands and the post-upgrade checklist are in
`runs/opencode-v2-migration/MIGRATION.md`.
