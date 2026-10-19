# OpenCode / OmO migration verification — 2026-10-19

> Current autonomous-readiness correction: installed4.19.4 Goal failed its first
> real continuation and is disabled. Official4.14.1 Ralph passed isolated tests
> but is not activated. This installation history is not an autonomous-readiness
> verdict; see `OPENCODE_GOAL_VERIFICATION.md` and `OPENCODE_AUTONOMOUS.md`.

## Result and provenance

Installed and exercised the official Windows npm CLI `opencode-ai@1.19.3` in
`.vendor/opencode-1.19.3`, with the official `oh-my-openagent@4.19.4` OpenCode plugin.
Version 5 is a standalone Pi offering and was not chosen as an OpenCode plugin.
The active config pins the exact plugin version. Registry metadata, integrity values,
installation logs and resolved config are preserved under `runs/omo-migration/`.
Sources: [OpenCode installation](https://opencode.ai/docs/#install),
[CLI package](https://registry.npmjs.org/opencode-ai/1.19.3),
[official plugin package](https://registry.npmjs.org/oh-my-openagent/4.19.4),
[official plugin repository/tag](https://github.com/code-yeongyu/oh-my-openagent/tree/v4.19.4).

OpenCode 2.0.32's process tree was reidentified and terminated before any plugin
change. Its npm CLI was removed from the active installation. No global `opencode`
launcher is left: the briefly installed global V1 alias was also removed to avoid
an accidental launch against V2 data. The local pinned CLI remains installed and
verified. Use the exact isolated PowerShell launch in `OPENCODE_AUTONOMOUS.md`.
No replacement adapter, retry plugin, loop or background RE controller was written.

## Real checks (no RE iteration)

| Surface | Observed result | Detailed local evidence |
| --- | --- | --- |
| Official OmO loading | CLI resolved OmO's actual agents/commands; canonical config migrated to `.omo/omo.jsonc` | `runs/omo-migration/v1-omo-root-resolved.txt`, `omo-models-verified-config.txt` |
| Free primary | Real `OMO_FREE_OK` reply; recorded assistant usage `opencode/deepseek-v4.1-flash-free` | `omo-free-request.jsonl`; `verification.json` below |
| Native specialists | Both real task dispatches failed with missing OpenAI authentication; no API key supplied | `native-specialist-diagnostic.jsonl` |
| Operational specialists | DeepSeek invoked the existing OMP bridge, read both completed receipts and shared scratch edits; actual child usage was independently checked | `omp-specialists-through-primary.jsonl`; receipts listed below |
| Explicit session continuation (not automatic OmO continuation) | Second externally requested diagnostic resumed exact session `ses_ead96a383ffe3Elz8fCQqxjU1L`, including tool use | `omp-specialists-through-primary.jsonl` |
| Ghidra MCP | Connected; primary successfully called real `list_open_programs`, receiving the already-open `Client.dll` | `v1-mcp-list.txt`, `primary-real-ghidra-mcp.jsonl` |
| STOP / native command | `/re-step` detected STOP and returned without a durable begin or RE mutation | `stop-gate-command.jsonl` |
| Manual cancellation | Explicit native `/session/{id}/abort` cancelled a running bash tool; session stayed idle, with 2 messages before/after 10 seconds | `manual-cancel.json`, `cancel-events.jsonl` |
| Accounting | Exact baseline retained: RE-C026 r1, N=4, starts1004–1006 (3/4), next1007, no unfinished iteration/pending reporting | `baseline.json`, `workflow-final-status.json` |
| Regression scope | Existing workflow tests passed; edited test-runner syntax compiled after restoring its dictionary closer | `workflow-regression-tests.txt`, `run_all.pyc` |
| Documented launch | Direct PowerShell block ran `debug paths` and resolved all four isolated directories | `documented-launch-paths.txt` |

Evidence filenames without a prefix in this table are under `runs/omo-migration/`.
Complete native/CLI/tool logs remain there, not in active context or git.

Verified specialist receipts in the shared checkout:
- `runs/opencode-migration/20261019T042918Z-7fda3f00.json`: @slow,
  actual `openai-codex/gpt-6.1-sol`, high, completed, routing verified.
- `runs/opencode-migration/20261019T042956Z-3de4d048.json`: @task,
  actual `openai-codex/gpt-6-luna`, medium, completed, routing verified.
- Temporary writes: `runs/omo-migration/strategist-check.md` and `reporter-check.md`.
  Neither is a strategic review or closed-cycle result. No RESULTS_RU entry was added.

## Controls, preserved state and limitations

- The old re-loop/retry sources, prompt, helper/diagnostic scripts and their obsolete
  tests are archived verbatim outside autoload under `archive/opencode-v2-custom/`.
  The historical V2 guide is archived there too. The main test runner no longer
  includes the retired plugin test floors. No old loop was repaired.
- Existing global configs were backed up and compared byte-for-byte unchanged.
  The third-party Orca V2 TUI plugin was assessed separately: preserved in the old
  profile, not loaded or claimed compatible in the isolated V1 profile.
- At the initial migration snapshot all enabled OmO worker/category models were
  pinned to Free DeepSeek; fallback/update/goal/start-work/todo auto-continuation
  were off. **The todo setting is superseded by the verified follow-up below**;
  goal/start-work/Atlas remain disabled. Hephaestus remains disabled because its
  resolver substituted GPT despite a non-GPT override. No paid model was requested.
- Native subscription authentication is **not transferred**. Both native agent
  definitions are registered but currently unusable without user login. The tested
  existing OMP bridge is the sole operational specialist path; OMP role mappings and
  subscription credentials were not changed. Native login is optional while that
  fallback works; the guide gives the supported command. No tokens were copied.
- An initial diagnostic server launch received shell-expanded, broken XDG assignments
  and briefly opened the original profile. It was stopped before API requests.
  Original DB/SHM timestamps changed; the existing WAL timestamp did not. Read-only
  quick_check returned `ok`; the latest migration ledger entry predates this run;
  history remains present (13 sessions, 219 messages, 998 parts). The one valid
  committed WAL page matches the main DB; stale WAL suffix frames were excluded.
  These checks do **not** establish unavailable byte-for-byte prelaunch DB identity.
  No speculative database restore/downgrade was performed. Full findings and a
  post-stop database backup are under `default-profile-incident.json` and
  `backup/v2-data-after-stopped-probe/`. Removing the global launcher prevents the
  same bare-command mistake; the documented direct PowerShell launch was verified.
- Interactive TUI rendering and its Esc key were not independently exercised; the
  actual native session-abort endpoint and absence of re-enqueue were exercised.
  Cancellation observation is bounded, not a claim about infinite future behavior.
- Free availability is temporary. No image-comprehension claim was tested. Ghidra
  connectivity/program registration was tested, not fresh analysis or runtime RE.
- RE lifecycle dispatch/ownership remains instruction-driven, not a technical ACL or
  automatic budget/review hook. Native `/re-step` runs one explicitly requested
  milestone; the follow-up enables only within-invocation todo continuation and
  native stop at its boundary. No repeated RE executor or new iteration loop exists.
- Plans, reports, results, accounting and the preexisting dirty LOOP were preserved.
  STATE's only factual-control edit replaces the retired resume command; its single
  NEXT outcome and highwater remain unchanged. Unrelated changes from the migration
  baseline were not included in the scoped migration commit.

## Stop and rollback

Migration ends stopped: STOP remains, no RE start was recorded, owned diagnostic
servers/processes are cleaned up. Final snapshots are in `verification.json`.
Backups and the offline V2.0.32 binary are under `runs/omo-migration/backup/`;
`runs/omo-migration/ROLLBACK.md` contains the operator rollback procedure. Restore
configs coherently or revert only the migration commit; never reset unrelated work
or restore/downgrade the V2 database. Global V2 reinstall, if actually desired:
`npm install -g @opencode/cli@2.0.32 --registry=https://registry.npmjs.org`.
Close the dedicated XDG terminal before returning to the original V2 profile.
Returning to OMP needs no model-role reconfiguration, but requires stopped OpenCode,
STOP/ownership checks and `python tools/re_workflow.py status` first.

## Follow-up: actual native auto-continuation and cancellation

The previous explicit-session continuation and 10-second abort check did not prove
OmO auto-continuation. That gap was closed without RE on 2026-10-19.

- Enabled the installed official `todo-continuation-enforcer`; retained native
  `stop-continuation-guard`, disabled independent Atlas continuation. Goal/start-work,
  paid fallback and the old custom plugins remain disabled.
- In session `ses_ead10dd8effeTxqZXhcqqdBn9l`, exactly one external seed created
  current-diagnostic todos and deliberately yielded. The actual plugin journal
  records countdown at06:53:03.983Z and automatic injection at06:53:06.007Z.
  The second user message has `synthetic: true` and the native TODO CONTINUATION
  directive; no second external prompt was sent.
- On that automatic turn, Free DeepSeek itself invoked the existing OMP bridge,
  received real Sol's result, read/verified the receipt and calculated output391,
  completed all current todos and invoked native `skill(name="stop-continuation")`.
  Independently checked receipt:
  `runs/opencode-migration/20261019T065311Z-2daa2d3d.json`; actual child usage
  `openai-codex/gpt-6.1-sol`, high. This is actual delegation from the primary,
  not a separate direct model query. Luna's already verified same bridge/@task
  path remains operational; this follow-up's automatic-turn delegation used Sol.
- In a separate diagnostic session `ses_ead0dc566ffes3vUrDwF4msWRk`, the same native
  auto-continuation reached an actual running sleep tool. Explicit native abort
  and the native `/stop-continuation` command stopped it. A pending diagnostic
  todo was deliberately retained to distinguish stop-guard behavior from
  automatic completion. Over180.04 seconds, message count stayed7, session stayed
  idle and the journal recorded zero later injections.
- Installed timer constants: countdown2s, grace0.5s, abort window3s, base cooldown5s,
  compaction guard60s, maximum failure cooldown160s. The 300s failure reset is
  evaluated on an idle event, not an armed retry timer. The observation window
  exceeds the relevant countdown/cooldown windows; it is not an infinite guarantee.
- `/re-step 1007` was exercised ONLY while STOP remained present: native argument
  expansion was verified, the primary invoked the native stop skill, and no begin
  occurred. All RE authority hashes and exact accounting stayed unchanged.
- All diagnostic OpenCode/sleep processes were stopped. STOP remains. Native stop
  is per-session; do not treat its in-memory guard as a persistent RE lock or resume
  the cancelled diagnostic as a new iteration. Use a fresh real RE session.

Full proof: `runs/omo-continuation-check-20261019/verification.json`,
`auto-events.jsonl`, `auto-messages.json`, `cancel-auto-events.jsonl`,
`cancel-messages.json`, `stop-observation.json`, `re-step-command-expanded.json`.
The full official journal is in that run's `tmp/oh-my-opencode.log`.

The native mechanism does not count RE starts or implement review/reporting.
The primary's native command/instructions require workflow status and durable begin,
real verified specialist dispatch and archive/recovery rules. At the milestone
boundary it completes current todos and invokes the native stop skill. A real C026
closure was intentionally not simulated or fabricated.
