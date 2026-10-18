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

Use only the bounded bridge for the two specialist roles:

```text
python tools/omp_specialist_bridge.py --agent re-strategist --assignment-file runs/<run>/strategist-assignment.md
python tools/omp_specialist_bridge.py --agent re-results-reporter --assignment-file runs/<run>/reporter-assignment.md
```

The bridge reuses existing OMP subscription authentication and exact specialist
instructions. Sol is the existing slow role; Luna is the existing task role.
These are bounded specialist processes, not autonomous OMP executors. Require a
successful routing-verified receipt before accepting specialist completion. Read
the result file returned by the bridge; persist its receipt identity in existing
pending status when a real review/report is due. No recursive/duplicate reviews.
Do not dispatch DeepSeek subagents to bypass specialist ownership. No native
OpenCode Sol/Luna credentials are installed; no opaque credentials are transferred.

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

## Installed baseline and operator commands

Verified on native Windows: OpenCode **1.19.3**, installed using the officially
documented `npm install -g opencode-ai@1.19.3 --registry=https://registry.npmjs.org`.
Package URL/integrity and the installed CLI help are retained under
`runs/opencode-migration/`. Sources: https://opencode.ai/docs/ (Windows npm
installation), https://opencode.ai/docs/cli/ (run/export), and
https://opencode.ai/v2/docs/console/models/ (distinct Free model ID/pricing).
The installed CLI/resolved configuration, rather than newer v2 schema names,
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
owned process tree, bridge receipts/locks, runtime cleanup and unfinished report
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
billing action was needed at migration time. The specialists retain OMP's existing
subscription login via the bridge, not a new paid OpenCode API. If Free later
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

Migration baseline: STATE high-water **1004**, **RE-C026 r1**, **1/4 starts**,
next unused iteration **1005**, no pending review/report or unfinished iteration.
STATE's sole NEXT remains unchanged: change fixed staging method, obtain settled
native detour arrival, then integrate the supported mover/viewer subset.
The active plan/global prose still contains initial-activation wording; canonical
STATE/accounting, not that historical prose, determines current consumption.
No plan, cycle, report, result or gameplay claim was created by migration.
Preserved unrelated paths/hashes and complete diagnostic logs are in
`runs/opencode-migration/baseline.json` and `working-tree-before.txt`.

## Verified migration result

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
