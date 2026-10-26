# AUTONOMOUS_RE_LOOP — GoldenLand 2 behavioral reimplementation charter

Stable project-level charter for long autonomous reverse-engineering sessions. It describes *how* to work, not *what* to work on next. Mutable plan and findings live in `AUTONOMOUS_RE_STATE.md`.

Edit this file only when project-level information is objectively stale, and keep such edits minimal and clearly attributable. Never rewrite it for ordinary plan changes.

## 1. Ultimate goal

A complete behavioral reimplementation of GoldenLand 2, playable and comparable to the native game — not the study of one door, one renderer call, or one subsystem. Every subsystem (renderer, input, UI, world, entity, combat, trade, travel, scripting, audio, saves, assets) must eventually be recovered and ported. A slice is finished only when its native contract is proven and the port exists; a slice that stops at "we observed it" is not done.

## 2. Current known state

Read the authoritative docs; do not trust this summary over them.

- Goal and startup order: `START_HERE.md` → `FULL_GAME_SCOPE.md` → `START_FULL_GAME.md` → `RESEARCH_BRIEF.md` → `EVIDENCE_CONTRACT.md` → `TRACE_SCHEMA.md` → `probe/README.md` → `replay/README.md`.
- Runtime environment and tool inventory: `docs/AUTONOMOUS_RE_HANDOFF.md` — treat as historical. Its "no .git repository" claim, "no disposable runtime", and "user must launch" statements are all superseded by the live repo; its runtime-provenance results and do-not-redo list remain valid.
- Harness capability matrix: `docs/RUNTIME_HARNESS_GAP.md`.
- Evidence: ~1450 curated artifacts in `evidence/`; `evidence/static-claims.json` and `evidence/pe-inventory.json` are broad indexes. Raw captures are immutable; derived files declare `derived_from`.
- Binary identity: `Client.dll` base `0x12000000`, image size `1441792`, SHA-256 `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`. `GoldenLand.exe` SHA-256 `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff` (byte-identical in both installs).
- Runtime harness state: project-local disposable tree (`runtime/disposable`, prepared and hash-verified), owned-process discovery/validation in `automation/goldenctl.py` and `automation/lifecycle.py`, Procmon-backed monitored run in `automation/monitored_run.py`, and an unvalidated screenshot path in `automation/render_capture.py`. The new DxWnd Alt-F12 render-capture pipeline has produced no frame yet validated as authentic runtime output. Earlier native runtime frames do exist and are recorded elsewhere — for example `runtime/current-goldenland-34464.png`, used by the validated `Client.dll` hit in `evidence/native-client-2e1fc-validated-20260923.json`; the gap is this specific pipeline, not the project's runtime evidence as a whole. Screenshots from earlier partial/focus-unconfirmed runs also exist, but their provenance is insufficient to confirm any capture pipeline, this one included.
- Ghidra 12.1.2 is installed headless (`C:\Users\serfe\AppData\Local\ghidra_12.1.2_PUBLIC\support\analyzeHeadless.bat`, Java 21 in PATH). Procmon lives in `.vendor/sysinternals-procmon/`.

## 3. Operating modes

The **current mode lives in `AUTONOMOUS_RE_STATE.md`** and governs what may be done. It is mutable and changes when the user's availability changes; read it before acting. Two modes exist.

### `USER_AWAY_RUNTIME_ALLOWED`

The user is away. Both static and dynamic reverse engineering are permitted, including:

- launching GoldenLand, DXWnd, Procmon, Ghidra, debuggers and probes;
- attaching debuggers, arming breakpoints, reading and temporarily writing process memory;
- bringing GoldenLand to the foreground and sending it keyboard/mouse input;
- taking screenshots;
- terminating only processes whose ownership by the current experiment is reliably established;
- running project-local helpers; ordinary UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt.

Normal transient Windows/tool side effects attributable to the experiment process tree (TEMP, AppData caches, HKCU, debugger state) are allowed when they are part of a named experiment. Foreground ownership is not a blocker in this mode.

### `USER_ACTIVE_BACKGROUND_ONLY`

The user is at the computer. The desktop belongs to them. Permitted:

- static analysis, Ghidra/headless work, parsing, tests, code and docs work;
- evidence analysis, normalization and reconciliation;
- any experiment that neither launches the game nor touches the user's foreground or input.

Forbidden in this mode:

- launching GoldenLand or DXWnd;
- calling `SetForegroundWindow` / `AttachThreadInput` / `focus()` for the game;
- sending keyboard or mouse input to the game or the desktop;
- any experiment that can steal foreground, cover windows, move the cursor, or otherwise alter what the user sees;
- terminating unrelated interactive processes.

Switch to background work rather than waiting. If a runtime experiment is the only way forward, record it as pending and pick a background-safe task with real information gain.

## 4. Safety boundaries

- Resolve machine-local roots through ignored `local/host.json` using `automation.host_paths`. Treat configured `authoritative_zlato2` and `authoritative_dxwnd` as immutable; configured `legacy_zlato2` is strictly read-only.
- All intentional project writes (implementation, evidence, manifests, and controlled artifacts) must be inside resolved `project_root`. Before each mutation, verify the destination is inside `project_root` and outside every configured authoritative/legacy root.
- Runtime experiments may mutate only `runtime/disposable/work`; treat `runtime/disposable/base` and all configured input roots as immutable. Never write through or run directly from authoritative or legacy roots.
- Prefer the disposable runtime (`automation.disposable prepare|reset`) over touching any external copy. `reset` refuses to run while owned processes are alive.
- Never terminate a process whose image path and ownership are not verified. A stale PID, a re-used PID, or an ambiguous inventory is a hard stop for termination, not a reason to guess.
- Runtime patching (breakpoints, hooks, memory writes) must be reversible: restore the original bytes and verify the restoration, and record cleanup verification explicitly in the run manifest.
- Do not bypass UAC, never disable or alter security policy, never create persistence, scheduled tasks, autostart entries, or privilege-bypass services. Ordinary UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt.
- Identify and restore persistent state that affects reproducibility. Where restoration is unsafe or unavailable, record the exact limitation rather than performing speculative cleanup.
- Keep run artifacts (PML, CSV, manifests, screenshots, logs, dumps) under `runs/<id>/`. Raw runs are usually not committed.
- Do not modify global security policy or the host beyond what a named experiment requires.

## 5. Things not to redo

- Server.dll allocator research — closed dead end.
- Broad, untargeted Client.dll static passes; target a specific question with a specific address or structure instead.
- Re-proving module validation already recorded in `evidence/native-client-2e1fc-validated-20260923.json`, or the function boundaries around `Client.dll+0x2E1FC`, its embedded argument, and the `0x2E1C2` caller return.
- Old address-assumed capture experiments whose target was never module-validated.
- Door polarity/identity claims from the temporal candidate sequence — it is correlation only and stays that way until controlled input plus visual/state proof exists.
- Whole-game inventory restarts: `evidence/` and `runtime/inventory.json` already cover the broad sweep.
- PowerShell process enumeration via `Get-Process` with interpolated `$_` — it corrupts and floods output. Use `automation.goldenctl` / Toolhelp helpers.
- Eagerly module-enumerating `inspect()` inside a startup discovery poll (it raises WinError 299 on transient WOW64 enumeration). Use `process_rows()` for discovery and validate modules after the process stabilizes.
- Repeating a failed approach without a new reason. A repeat needs a stated new hypothesis.

## 6. Work-selection policy

Do not follow a fixed long checklist mechanically. Each iteration, pick the work with the highest expected information gain for the *whole-game reimplementation*, and prefer a slice that closes or unblocks another slice over one that only deepens an isolated corner.

Acceptable directions:

- targeted static analysis (Ghidra headless, address manifests, xrefs, structure recovery);
- runtime hypothesis validation (breakpoints, memory watches, EIP sampling, input/response experiments);
- Client/Server call-graph and structure recovery;
- save format and progression state;
- PAK/archive resources and asset pipelines;
- renderer, input, and UI contracts;
- scripting and event system;
- world/entity/combat/trade/travel structures;
- automation harness work that unblocks the above;
- trace/replay contracts and validators;
- function/type/vtable/global recovery feeding the port.

Prefer a bounded slice that ends in a reproducible fixture, a written native contract, and a ported behavior over an open-ended exploration.

## 7. Evidence policy

Label every claim explicitly and keep the project's status vocabulary consistent:

- `PROVEN_STATIC` — direct disassembly or disassembly-derived structure with provenance.
- `PROVEN_RUNTIME` — reproducible native trace or validated runtime observation.
- `STRONG_INFERENCE` — multiple consistent observations, no direct read/write proof.
- `CORRELATION` — temporal or numeric coincidence only.
- `HYPOTHESIS` — a testable guess, stated as such.
- `UNKNOWN` — open, with what would resolve it.

Never raise confidence without new evidence. A plausible-looking port screenshot does not upgrade an inference to proof. Addresses may be recorded but must never identify an object across runs; use stable identity (scene, kind, resource id, registration ordinal, normalized snapshot). Derived evidence must declare `derived_from`. If a run produced no usable observation, say so — a negative result is still evidence.

## 8. Iteration protocol

Each autonomous iteration:

1. read `AUTONOMOUS_RE_LOOP.md`;
2. read `AUTONOMOUS_RE_STATE.md`;
3. read/apply `docs/AUTONOMOUS_WORKFLOW.md` and `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`;
4. inspect the actual repo and evidence, not memory of it;
5. reconcile unfinished accounting, check live status/budget/pending work, and record a separate durable `begin` before substantive RE; keep only this iteration in execution todos;
6. choose and perform the highest-value next action;
7. verify with a real runnable check, preserve evidence/code with provenance, and close owned runtime/instrumentation with verified cleanup;
8. update factual STATE and its single `Current NEXT`;
9. record a separate durable `finish` and compact report for every started iteration, including failed, research-only and interrupted work;
10. commit coherent owned changes and run workflow status;
11. re-read live status/NEXT and apply the continuation/review/stop gates in section12; an iteration milestone alone does not end an authorized verified official native long-running driver.

If verification cannot be performed for the changed surface, say so explicitly and mark the claim unverified rather than letting a checklist entry stand in for proof.

## 9. Git discipline

- Commit coherent, useful changes atomically with focused messages.
- Do not mix unrelated or unfinished work into one commit, and do not revert or reformat pre-existing user modifications.
- Raw/generated run directories are usually not committed; commit harness code, docs, and curated evidence.
- Before committing, check `git status --short` and confirm staged files are exactly the milestone's files.

## 10. Hard stops

Abandon the risky path and choose a different task when an action would require:

- a credential that is not available;
- an irreversible change to host or user data;
- a security-boundary bypass or security-policy change;
- an unauthorized modification of an authoritative runtime or install;
- terminating a process whose ownership cannot be established.

A single blocked experiment is not a reason to stop the whole session: move to another useful direction and record what blocked the first one.


## 12. Persistent cycle dispatch (bootstrap946 addition)

This appended section clarifies planning authority without replacing the policy
above: STATE is factual authority and contains the only Current NEXT; GLOBAL_PLAN
owns global outcomes and TASK_PLAN owns the active bounded cycle. OMP todo is the
iteration execution plan. Follow `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` and the
persistent cycle section of AGENTS.md; existing runtime/safety boundaries remain.

Before **each iteration**, including continuation under the same authorized driver,
read STATE, TASK_PLAN, REPORTS and workflow status and run
`python tools/re_workflow.py status` before substantive work. Reconcile every
started iteration, including failures/interruption; record separate begin/finish,
report, verification, cleanup and coherent commit for each. N counts all unique
starts, including failed and interrupted work; it is a hard maximum (<=10), not a
task checklist. Keep only current-iteration work in execution todos; future work
belongs in STATE/plan. Cycles normally
span 3–5 dependent iterations through source/caller analysis, required producers,
supported implementation and actual intended-consumer verification. A standalone
fixture is intermediate unless independently useful, not a substitute consumer.

Review is required before exceeding N, or early only on achieved outcome,
materially invalidated route/scope, necessary protected-file change, or repeated
equivalent failures with no useful in-plan alternative. Keep immediate safety
stops. Default may repair local queries/harnesses, follow new dependencies and
change methods within target/boundaries without review; neither each iteration
nor each local obstacle triggers review. When required, default records pending
and dispatches a fresh `re-strategist` through slow with compact file-path context.
If its recorded reviewer is still running, wait: never dispatch a duplicate.
Recover interrupted transitions only after confirming the old session is inactive.
Slow owns plans/LOOP/USER_ACTIONS, review, archive-before-reset and ready receipt;
default alone aligns factual STATE/NEXT and verifies/activates the transition.

Same-outcome plan revisions preserve the cycle ID and every started/failed ID and
count; never evade N by renaming or create a cycle per unresolved edge. Archive
replaced revisions verbatim with hash/closure status before replacement; a
superseded revision alone does not close the cycle or reset REPORTS.

After a genuine cycle close and successor activation, default dispatches one fresh
`re-results-reporter` through task for the **previous archived closed cycle**, and
waits for its completed RESULTS_RU block before acknowledging it. No reporter for
an in-cycle revision. Reviews can be short, with no imposed word minimum.
Bootstrap instead reports BOOTSTRAP-946 status, excluded from closed-cycle results,
with no invented archives.
Keep failed editorial reporting durably pending. Under an active verified driver, wait for
the real reporter's verified result/acknowledgement before the corresponding next
continuation; if reporting cannot complete, pause continuation without retry spin.
Retry the reporter, not strategy. Verify actual routing metadata; do not alter user role
mappings or silently fall back. Neither specialist recursively launches agents.

After normal review and reporting, read the finalized handoff/plan and live
status/NEXT, then create only the current iteration's execution todo. Under one
operator-authorized verified official native long-running driver, continue
sequential iterations and verified cycle transitions without a new user command
at ordinary milestones. At N or an early review condition, wait for the real Sol
review and verified revision/transition; after a genuine archived close and
successor activation, wait for the real Luna report and acknowledgement before
the corresponding next continuation. Do not reset counts, invent closure,
duplicate specialists or mark the overall objective complete merely because one
iteration/cycle finished. Reviews/reporting consume no RE iterations.
Historical bootstrap946 alone ended without Iteration947.

Use only an explicitly selected and verified official native long-running driver,
with competing continuation hooks disabled. It supplies continuation, not RE
accounting, review/reporting, ownership or STOP enforcement; those gates remain
instruction-driven. On an operator stop, detected `runs/opencode-control/STOP`,
a genuine user-required blocker or unrecoverable workflow/provider failure, use
the selected driver's native pause/cancel/stop and verify inactive state. Preserve
pending/accounting state, perform safe owned cleanup, and do not spin. Only
explicit operator action may clear STOP or authorize resumption after it. Raw
request abort/Esc alone is not evidence that native continuation has stopped.
Ordinary milestones do not stop the driver or complete the overall objective.
Mode, protected-input, runtime ownership and explicit UAC-confirmation boundaries
remain unchanged. Never start OMP `/loop` or another primary yourself.

**Current harness selection (2026-10-19):** the operator selected official
OmO4.14.1 native `/ralph-loop`; it is now pinned and activated in the existing
isolated project profile, not a candidate awaiting version approval. Effective
configuration and command registration were checked; a working-profile diagnostic
read STOP and invoked native `/cancel-ralph`, with cancellation logged and loop
state removed. The prior isolated proof observed two automatic continuations and
193.07 seconds idle after native cancellation; see
`docs/OPENCODE_GOAL_VERIFICATION.md` and
`runs/omo-4.14.1-activation-20261019/strategist-activation-decision.md`.
STOP remains present: activation is not RE resumption, and no real RE began.
RE-C027 r2 stays at1/3 starts (1009), N3; NEXT1010 and all lifecycle, real Sol/Luna,
one-primary and protected-input gates above remain unchanged. The failed4.19.4
Goal path is historical, not the current activation blocker; see
`runs/omo-autonomous-setup-20261019/strategist-followup-decision.md`.
No local patch, adapter, model-map change or further version approval is required
or introduced by this control-note update.
No new user approval gate is introduced beyond standing authorization and safety
rules. Optional user assistance must not block independent autonomous work.
