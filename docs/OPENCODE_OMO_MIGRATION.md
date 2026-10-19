# OpenCode / OmO migration verification — 2026-10-19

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
| Continuation | Second diagnostic request resumed exact session `ses_ead96a383ffe3Elz8fCQqxjU1L`, including tool use | `omp-specialists-through-primary.jsonl` |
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
- All enabled OmO worker/category models are pinned to Free DeepSeek; runtime/model
  fallback and update/goal/start-work/todo auto-continuation are off. Hephaestus was
  disabled after its resolver substituted GPT despite a non-GPT override. No paid
  model was requested in that resolution check.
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
  automatic OmO hook. Native `/re-step` runs one explicitly requested milestone;
  there is intentionally no automatic repeated execution. Scope, budgets, archives,
  review/reporting duties and genuine runtime authorization boundaries are unchanged.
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
