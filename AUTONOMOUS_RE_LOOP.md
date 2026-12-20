# AUTONOMOUS_RE_LOOP — GoldenLand 2 behavioral reimplementation charter

Stable project-level charter for long autonomous reverse-engineering sessions. It describes *how* to work, not *what* to work on next. Mutable plan and findings live in `AUTONOMOUS_RE_STATE.md`.

Edit this file only when project-level information is objectively stale, and keep such edits minimal and clearly attributable. Never rewrite it for ordinary plan changes.

## 1. Ultimate goal

A complete behavioral reimplementation of GoldenLand 2, playable and comparable to the native game — not the study of one door, one renderer call, or one subsystem. Every subsystem (renderer, input, UI, world, entity, combat, trade, travel, scripting, audio, saves, assets) must eventually be recovered and ported.

**The terminal deliverable is a finished, runnable build of the reimplementation that can play the game end-to-end.** Reverse-engineering notes, parsers, replay tools, fixtures, screenshots and isolated vertical slices are means to that end, not the final product. The project is not complete merely because all interesting formats or functions have been studied: the recovered behaviour must converge into the runnable implementation and be verified against native behaviour.

A slice is finished only when its native contract is proven and the port exists; a slice that stops at "we observed it" is not done. Whole-project completion additionally requires the integrated build to exercise the recovered systems together rather than leaving them as disconnected test harnesses or research prototypes.

## 2. Current known state

Read the authoritative docs; do not trust this summary over them.

- Goal and startup order: `START_HERE.md` → `FULL_GAME_SCOPE.md` → `START_FULL_GAME.md` → `RESEARCH_BRIEF.md` → `EVIDENCE_CONTRACT.md` → `TRACE_SCHEMA.md` → `probe/README.md` → `replay/README.md`.
- Runtime environment and tool inventory: `docs/AUTONOMOUS_RE_HANDOFF.md` — treat as historical. Its "no .git repository" claim, "no disposable runtime", and "user must launch" statements are all superseded by the live repo; its runtime-provenance results and do-not-redo list remain valid.
- Harness capability matrix: `docs/RUNTIME_HARNESS_GAP.md`.
- Autonomous milestone / controls / pivot discipline: `docs/AUTONOMOUS_WORKFLOW.md`. Treat it as the operational companion to this charter; this file defines stable policy, while that document defines reusable execution discipline.
- Evidence: a large curated corpus lives in `evidence/`; `evidence/static-claims.json` and `evidence/pe-inventory.json` are broad indexes. Do not rely on an exact artifact count in this charter because it changes as the project advances. Raw captures are immutable; derived files declare `derived_from`.
- Binary identity: `Client.dll` base `0x12000000`, image size `1441792`, SHA-256 `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`. `GoldenLand.exe` SHA-256 `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff` (byte-identical in both installs).
- Runtime harness state: project-local disposable tree (`runtime/disposable`, prepared and hash-verified), owned-process discovery/validation in `automation/goldenctl.py` and `automation/lifecycle.py`, Procmon-backed monitored runs in `automation/monitored_run.py`, and working desktop/client capture through the current render-capture tooling. The game reaches the main menu unattended after startup delay; a validated 1024x768 desktop-backed frame exists, and a native gameplay frame has been captured through the working ImageGrab/desktop path. The DxWnd Alt-F12 screenshot-output path remains a closed dead end for new captures; do not mistake that one failed backend for absence of native runtime imagery.
- Ghidra 12.1.2 is installed headless; resolve its root from `ghidra_home` in ignored `local/host.json` through `automation.host_paths` (Java 21 is in PATH). Procmon lives in `.vendor/sysinternals-procmon/`.

## 3. Operating modes

The **current mode lives in `AUTONOMOUS_RE_STATE.md`**. The standing shared-desktop authorization in `AGENTS.md` applies in both modes. Ordinary desktop activity and elapsed idle time do not gate project work.

### `USER_AWAY_RUNTIME_ALLOWED`

The user is away. Both static and dynamic reverse engineering are permitted, including:

- launching GoldenLand, DXWnd, Procmon, Ghidra, debuggers and probes;
- attaching debuggers, arming breakpoints, reading and temporarily writing process memory;
- bringing GoldenLand to the foreground and sending it keyboard/mouse input;
- taking screenshots;
- terminating only processes whose ownership by the current experiment is reliably established; the separately authorized normal-exit exception is in §4;
- running project-local helpers; ordinary UAC elevation for a trusted tool is allowed only when the user explicitly confirms the prompt.

Normal transient Windows/tool side effects attributable to the experiment process tree (TEMP, AppData caches, HKCU, debugger state) are allowed when they are part of a named experiment. Foreground ownership is not a blocker in this mode.

### `USER_ACTIVE_BACKGROUND_ONLY`

When the user is at the computer, work may continue. Permitted:

- static analysis, Ghidra/headless work, parsing, tests, code and docs work;
- evidence analysis, normalization and reconciliation;
- background runtime work, including observation and disposable launch or cleanup that leaves the user's foreground and input alone;
- requesting focus for the verified disposable game when the next action needs it, and sending input after verifying the foreground and owning process.

Forbidden in this mode:

- sending input to another window or interfering with the operator's input to the game;
- terminating unrelated interactive processes.

Keep the pending game action when focus briefly changes. Request focus again at short intervals while the action is useful. Recheck the game window and state before retrying an unsent gesture.

## 4. Safety boundaries

- Resolve machine-local roots through ignored `local/host.json` using `automation.host_paths`. Treat configured `authoritative_zlato2` and `authoritative_dxwnd` as immutable; configured `legacy_zlato2` is strictly read-only.
- All intentional project writes (implementation, evidence, manifests, and controlled artifacts) must be inside resolved `project_root`. Before each mutation, verify the destination is inside `project_root` and outside every configured authoritative/legacy root.
- Runtime experiments may mutate only `runtime/disposable/work`; treat `runtime/disposable/base` and all configured input roots as immutable. Never write through or run directly from authoritative or legacy roots.
- Prefer the disposable runtime (`automation.disposable prepare|reset`) over touching any external copy. `reset` refuses to run while owned processes are alive.
- Never terminate a process whose image path and ownership are not verified. A stale PID, a re-used PID, or an ambiguous inventory is a hard stop for termination, not a reason to guess.
- Sole exception for a foreign process: default may request ordinary closure of a verified blocking `GoldenLand.exe` or `dxwnd.exe` for an already authorized unattended session, under the permanent procedure in `AUTONOMOUS_RE_USER_ACTIONS.md`. This is not permission to force termination, close anything else, change protected files or skip live gates.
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

## 6. Reference material policy

`reference/` contains **untrusted reference material**, not authoritative project evidence. It may include copied legacy parsers, ancestor-project material, shallow clones of external repositories, or other implementation hints collected to accelerate reverse engineering.

- Use `reference/` to generate hypotheses, locate likely structures, compare parser strategies, or identify candidate consumers.
- Never promote a claim to `PROVEN_STATIC` / `PROVEN_RUNTIME` merely because reference code says so. Validate important behaviour against the native binaries, reproducible runtime evidence, or mechanically strong corpus evidence.
- Code from the same lineage is not independent corroboration. In particular, the legacy C# decoder and the TS parser lineage must not be counted as two independent sources when one derives from the other.
- GoldenLand 1 / ancestor-project code is architectural context only unless GoldenLand 2 evidence independently confirms the same contract.
- Keep generic format decoding separate from consumer-specific semantics; legacy code often conflates them.
- Do not execute unknown external binaries just because they are present in a reference repository.
- `reference/` may remain untracked unless the repository deliberately chooses to vendor specific material. Do not accidentally stage or commit the whole directory while committing unrelated project work.
- External-reference intake must be **bounded**. Preserve provenance, record concrete agreements/disagreements and hypotheses, then return to the live blocker. Do not keep mining an external tool or codebase merely because it is interesting.

### Legacy implementation: configured `legacy_zlato2`

The configured `legacy_zlato2` root is the previous experimental GoldenLand 2 implementation. It is **STRICTLY READ-ONLY legacy reference material**. It may be inspected to shorten research, but it must never be treated as the implementation being developed.

**Absolute rule: never modify configured `legacy_zlato2`.** This includes source edits, bug fixes, formatting, generated files, dependency installation, build output, caches, logs, IDE metadata, configuration changes, and mutating Git operations such as checkout/reset/clean/add/commit. Do not test a fix by patching the legacy tree.

Permitted uses are read-only:

- search and read source code or read-only Git history/metadata;
- identify previously discovered resource relationships, formats, paths, structures, or candidate algorithms;
- compare legacy visual output or data flow with the native game and the current port;
- use legacy behaviour to formulate the smallest useful hypothesis for native/corpus/runtime validation.

- If an experiment based on legacy code requires **any write**, copy only the minimum required material into the resolved `project_root`; runtime tests must use disposable copies under `runtime/disposable/work`. The configured legacy root remains untouched.

Legacy behaviour is **not native evidence**. In particular, the legacy renderer achieved good visual results in some scenes but has a known unresolved failure around character occlusion/order versus doors and static scene objects. Later attempts to compensate for that may contain speculative draw-order/depth rules, excessive overlap checks, repeated compositing, special cases, or other performance-costly heuristics. Therefore renderer/depth/occlusion code from legacy deserves extra scrutiny rather than extra trust.

For a useful legacy finding, use this chain:

`legacy clue -> smallest testable hypothesis -> native/corpus/runtime validation -> native contract where feasible -> clean implementation under project_root -> observable regression`

For renderer changes, also measure algorithmic/performance cost before adopting an idea that increases sorting, overlap/intersection work, compositing passes, or asymptotic complexity.

- **Do not** make legacy archaeology the primary task. Continue from `AUTONOMOUS_RE_STATE.md` and consult configured `legacy_zlato2` only when it reduces uncertainty or shortens the route to the current blocker.

## 7. Work-selection policy

Do not follow a fixed long checklist mechanically. Each iteration, pick the work with the highest expected information gain for the *whole-game reimplementation*, and prefer a slice that closes or unblocks another slice over one that only deepens an isolated corner. A useful default ranking is:

`expected information gain × impact on the playable build ÷ expected effort`

The preferred recovery pipeline is:

`native scenario -> structured observable result / trace -> minimal behavioral contract -> clean implementation -> observing regression -> deliberate mutation / ablation -> native-vs-port differential -> next visible gap`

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

Prefer a bounded slice that ends in a reproducible fixture, a written native contract, a clean port and an observing regression over open-ended exploration. A discovery that can immediately be implemented and regression-tested should normally continue to that implementation in the **same iteration**.

### Playable-spine bias

When the live `Current NEXT` becomes open-ended, prefer work that advances an end-to-end playable spine:

`load/start -> movement -> interaction -> dialogue -> inventory/equipment -> travel/level transition -> combat -> loot/trade -> quest/script state -> save/load`

Do not start another broad format inventory merely because data remains unexplored. Research an isolated subsystem when it blocks or materially accelerates that spine, or when it resolves a high-impact fidelity defect already visible in a scenario.

### Infrastructure restraint

Infrastructure is valuable only when it has an immediate consumer. Extend the scenario oracle, add a machine-readable contract ledger, or add a persistent structured Ghidra query path only when the live blocker benefits from it. Do not spend an iteration building a general framework that no current scenario or RE target consumes.

Repeated ad-hoc scanner failures, stale-VA mistakes or one-off Ghidra dumps are a signal to prefer a persistent structured query path over more throwaway scanners. This is a tooling preference, not a requirement to install new infrastructure pre-emptively.

### Renderer discipline

Do not repair occlusion or draw order by guessing screen-Y sort, actor×door×static pairwise overlap rules, special cases, repeated compositing or other heuristic complexity unless native evidence requires it. When renderer behavior becomes the live blocker, prefer recovering the native draw/submit ordering, depth, clipping and resource-consumer contract from targeted static/runtime evidence. Any renderer change that increases sorting, overlap/intersection work, compositing passes or asymptotic complexity must be measured on fixed benchmark scenes before adoption.

## 8. Evidence policy

Label every claim explicitly and keep the project's status vocabulary consistent:

- `PROVEN_STATIC` — direct disassembly or disassembly-derived structure with provenance.
- `PROVEN_RUNTIME` — reproducible native trace or validated runtime observation.
- `STRONG_INFERENCE` — multiple consistent observations, no direct read/write proof.
- `CORRELATION` — temporal or numeric coincidence only.
- `HYPOTHESIS` — a testable guess, stated as such.
- `UNKNOWN` — open, with what would resolve it.

Never raise confidence without new evidence. A plausible-looking port screenshot does not upgrade an inference to proof. Addresses may be recorded but must never identify an object across runs; use stable identity (scene, kind, resource id, registration ordinal, normalized snapshot). Derived evidence must declare `derived_from`. If a run produced no usable observation, say so — a negative result is still evidence.

For a negative search or census that changes planning, record the exact module/corpus/window and validate the method against a known-positive control. A clean zero from an unvalidated scanner is a property of the scanner until proven otherwise. Use section-aware PE mapping; when tools, decoders or prior evidence disagree, inspect the relevant raw bytes or other mechanically decisive source instead of adjudicating by plausibility.

A regression is only evidence for a behavior if it observes that behavior. For important newly landed contracts, deliberately mutate or ablate the claimed behavior, prove the regression turns RED, restore it, and prove GREEN again when practical. Reject tests whose conditions cannot meaningfully fail.

Reference and legacy agreement can strengthen a hypothesis or motivate a probe, but cannot by itself promote a claim to `PROVEN_STATIC` or `PROVEN_RUNTIME`. Resolve indirect targets and follow recovered values to their consumers before assigning semantics.

## 9. Iteration protocol

Each autonomous iteration:

1. read `AUTONOMOUS_RE_LOOP.md`;
2. read the live compact header of `AUTONOMOUS_RE_STATE.md` through its sole authoritative `Current NEXT`, including mode and Iteration; read additional STATE history and canonical evidence when the current task or recovery requires it, not the entire history at every entry;
3. read/apply `docs/AUTONOMOUS_WORKFLOW.md` and `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`;
4. inspect the actual repo, evidence and observing tests needed to verify that `Current NEXT` is still valid;
5. reconcile unfinished accounting, check live status/budget/pending work, and record a separate durable `begin` before substantive RE; keep only this iteration in execution todos;
6. choose and perform the highest-value next action;
7. verify with a real runnable check, preserve evidence/code with provenance, and close owned runtime/instrumentation with verified cleanup;
8. update factual STATE and its single `Current NEXT`;
9. record a separate durable `finish` and compact report for every started iteration, including failed, research-only and interrupted work;
10. commit coherent owned changes and run workflow status;
11. re-read live status/NEXT and apply the continuation/review/stop gates in section12. Return a compact handoff after this iteration. Leave the authorized native driver running for the next prompt.

Do **not** yield merely because one local fact was discovered. One address, xref, vtable slot, table, function boundary, buffer, corrected decode, external-reference agreement or negative scan is normally an intermediate observation, not an iteration endpoint. Continue when safe and useful until one bounded milestone is reached:

- a behavioral/native contract is strong enough to implement **and** the implementation plus an observing regression are landed;
- a concrete hypothesis is decisively refuted, the route is explicitly closed, and the next materially different route is identified or attempted;
- a predeclared bounded experiment reaches its stop condition after at least one validated pivot where useful; or
- safety or a genuinely user-only decision prevents further useful work.

Do not make iterations artificially long; the unit is a meaningful milestone, not elapsed time. If the first observation immediately enables implementation/regression, continue to that implementation in the same iteration. After two failures of materially the same approach, pivot. A blocked experiment is not a reason to stop the project; choose another high-value route consistent with the current mode.

If verification cannot be performed for the changed surface, say so explicitly and mark the claim unverified rather than letting a checklist entry stand in for proof.

### Entry and verification authority (workflow-study reconciliation, 2026-11-05)

The compact entry rule does not truncate STATE or weaken accounting: keep the full searchable history and lesson high-water. Read through NEXT wherever it moves, not a fixed line count; active TASK_PLAN, REPORTS, workflow status and `python tools/re_workflow.py status` remain mandatory before substantive work.

`tests/run_all.py` is the existing aggregate suite entry: it discovers `tests/test_*.py` and runs each file in a separate process, including custom runners. Module self-checks and focused test files are scoped verification, not the whole suite; there is no fixed nine-module full pass. Historical skill bodies, including manually readable hidden skills, do not override the live code, root rules, current plan or these verification limits.

Suite identity is not execution permission. C154 closed PARTIAL: known pre-spawn/pre-root containment and visible skips are supported, not blanket background-suite safety. Under C155 use focused known foreground-free checks plus actual ordinary terminal smoke, not the full suite or desktop paths. When an aggregate run is otherwise authorized and safe, report its TOTAL together with skips; a skip is not an executed pass. A green suite alone is never intended-consumer acceptance.

### Scenario oracle

`tools/scenario_oracle.py` is a project primitive for behavior that can be compared at native and port checkpoints. Prefer extending it when a live contract has a concrete scenario-level observable. Do not build a large generic framework without an immediate scenario consumer.

A scenario should preserve enough provenance to distinguish at least the starting state/resources, relevant inputs, native checkpoint, port checkpoint and comparison result; add positions, dialogue/action state, inventory/state deltas, screenshots, traces or filesystem diffs when the live contract needs them. A partial oracle must state its scope explicitly and must not be described as equivalent VM/gameplay execution when it only compares text or another subset.

### Planning authority

`AUTONOMOUS_RE_STATE.md` is the mutable planning authority; actual code, evidence, tests and scenario results are mechanical reality. Stale conversation memory, old prompt-specific tasks, historical advisor notes and superseded claims do not override the live repository.

The OMP todo/status surface is **non-authoritative** for project planning. Its checked count, an empty list, or a stale/reappearing list must never override `AUTONOMOUS_RE_STATE.md`, code, tests, and evidence. Do not spend iterations trying to synchronize that UI.

## 10. Git discipline

- Commit coherent, useful changes atomically with focused messages.
- Do not mix unrelated or unfinished work into one commit, and do not revert or reformat pre-existing user modifications.
- Raw/generated run directories are usually not committed; commit harness code, docs, and curated evidence.
- Before committing, check `git status --short` and confirm staged files are exactly the milestone's files.

## 11. Hard stops

Abandon the risky path and choose a different task when an action would require:

- a credential that is not available;
- an irreversible change to host or user data;
- a security-boundary bypass or security-policy change;
- an unauthorized modification of an authoritative runtime or install;
- terminating an unverified or foreign process, except for the verified normal-exit procedure in §4.

A single blocked experiment is not a reason to stop the whole session: move to another useful direction and record what blocked the first one.


## 12. Persistent cycle dispatch (bootstrap946 addition)

This appended section clarifies planning authority without replacing the policy
above: STATE is factual authority and contains the only Current NEXT;
`AUTONOMOUS_RE_GLOBAL_PLAN.md` is the compact authority for current strategy,
milestone status and completion criteria; TASK_PLAN owns the active bounded cycle.
Read `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` only when historical cycle
context or recovery requires it, never as a mandatory entry read. OMP todo is the
iteration execution plan. Follow `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` and the
persistent cycle section of AGENTS.md; existing runtime/safety boundaries remain.

Before **each iteration**, including continuation under the same authorized driver,
read the live compact STATE header through mode, Iteration and sole Current NEXT,
active TASK_PLAN, REPORTS and workflow status, and run
`python tools/re_workflow.py status` before substantive work. Read additional STATE
history and canonical evidence on task/recovery demand. Reconcile every
started iteration, including failures/interruption; record separate begin/finish,
report, verification, cleanup and coherent commit for each. N budgets one review
interval, not the cycle or project. Every unique substantive start counts,
including failed/interrupted work; the cycle has a hard maximum10. Keep only
current-iteration work in execution todos; future work belongs in STATE/plan.
For future ordinary review intervals default to N=6, capped by remaining cycle
starts. Shorten for specific risk or bounded optimization. Existing approved
budgets stand until a verified transition. Plan one player-visible result or
independently verifiable capability through source/caller analysis, required producers,
supported implementation and actual intended-consumer verification. A standalone
fixture is intermediate unless independently useful, not a substitute consumer.

Review is required at the N-start interval checkpoint, or early only on achieved
outcome, materially invalidated route/scope, necessary protected-file change, or
repeated equivalent failures with no useful in-plan alternative. Keep immediate
safety stops. Default may repair local queries/harnesses, follow dependencies and
change methods within target/boundaries without review; neither each iteration
nor each local obstacle triggers review. When required, default records pending
and dispatches one fresh `re-strategist` through existing OMP `@slow` with compact file paths.
Bundle the review, decision, corresponding plan revision or closure with successor,
archives and ready receipt in ONE assignment. No routine recommendation-only
pass or second planning call. Preserve separate primary verification and reporting.
Review early on acceptance only when the complete planned outcome is established.
Prefer a playable change or a confirmed fix with its checks over a series of
test-only milestones. Do not count individual input methods, window sizes or
extra assertions as separate objectives for the same behavior.
Wait for a running reviewer; never duplicate it or re-dispatch a completed review
for the same state. Recover interrupted transitions only after confirming the
old session is inactive. Slow owns plans/LOOP/USER_ACTIONS, review, archives and
ready receipt; default aligns factual STATE/NEXT and verifies/applies the decision.

A completed review must decide: extend the same cycle with a finite next-interval
budget (`extend_budget`), revise its approach (`revise_approach`), or honestly
close with full/partial/blocked outcome and select the next useful task.
Default applies a same-cycle decision using `verify-revision` then `revise`;
closure uses `verify-transition` then `activate` and required reporting.
Exhausting N, incomplete acceptance or a needed change of approach are checkpoint
outcomes, not user blockers and not reasons to end the authorized run.
At10 unique cycle starts only honest closure and re-selection are allowed.

Same-outcome revisions retain cycle ID, all starts/failed IDs/reports/counts.
Never rename the same task to escape budget or create a cycle per unresolved
edge. Archive replaced revisions and pre-edit REPORTS verbatim with hashes and
`cycle_closed:false` before replacement. A superseded revision does not close the
cycle, reset REPORTS or create reporting. No automatic/unreviewed extension.

After a genuine cycle close and successor activation, default dispatches one fresh
`re-results-reporter` through existing OMP `@task` for the **previous archived closed cycle**, and
waits for its completed RESULTS_RU block before acknowledging it. No reporter for
an in-cycle revision. Reviews can be short, with no imposed word minimum.
Bootstrap instead reports BOOTSTRAP-946 status, excluded from closed-cycle results,
with no invented archives.
Keep failed editorial reporting durably pending. Under an active verified driver, wait for
the real reporter's verified result/acknowledgement before the corresponding next
continuation; if reporting cannot complete, pause continuation without retry spin.
Editorial correction uses only the standing bounded method in
docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, “Bounded editorial recovery”: at most TWO
corrective @task bridge dispatches per documented findings set, durable attempt
accounting, changed preparation for recurring omissions, independent content and
receipt verification each time. Technical failure or exhaustion stays pending;
never recharge the same omissions by renaming them. Retry neither strategy nor
an unrestricted reporter loop. Preserve timestamp/history/outside bytes. Verify
actual routing metadata; do not alter user role mappings or silently fall back.
Neither specialist recursively launches agents.
C060's remaining slot-2 clarification is
`runs/c060-report-recovery-v3/c060-report-repair-authorization.md`: slot 1 remains
consumed despite its no-edit decline; no new allowance or continuation is granted.
Reporter checks source-backed text with read/grep/glob/edit; parent independently
pins/verifies full hashes, exact outside-body bytes and bridge/semantic acceptance.

After normal review and reporting, read the finalized handoff/plan and live
status/NEXT, then create only the current iteration's execution todo. Under one
operator-authorized verified official native long-running driver, continue
sequential iterations and verified cycle transitions without a new user command
at ordinary milestones. End each response after one iteration or pending
handoff as specified in docs/OMP_AUTONOMOUS.md. At N or an early review condition, wait for the real
`re-strategist` review through existing OMP `@slow` and verified revision/transition;
after a genuine archived close and successor activation, wait for the real
`re-results-reporter` report through existing OMP `@task` and acknowledgement before
the corresponding next continuation. Do not reset counts, invent closure,
duplicate specialists or mark the overall objective complete merely because one
iteration/cycle finished. Reviews/reporting consume no RE iterations.
Historical bootstrap946 alone ended without Iteration947.

OMP's existing native `/loop` is the sole supported continuation driver. An explicit
OMP continue instruction authorizes ONE primary under standing authorization.
The driver supplies continuation, not RE accounting, review/reporting, ownership
or STOP enforcement. No custom loop, scheduler, watcher or adapter.
Separate begin/finish, STATE/NEXT, N/10-start, cleanup/commit/report, verified
specialist and protected-input gates above remain unchanged.
Specialists remain `re-strategist` via OMP `@slow` and `re-results-reporter` via
OMP `@task`, through the existing bridge with independently verified role,
definition identity, execution, actual usage and non-empty result receipts.
Use the operator's project-local economy profile described in docs/OMP_AUTONOMOUS.md.
Keep user settings unchanged. Never switch providers to work around a quota.

Before a new OMP primary claims ownership, verify the previous primary's native
session-specific stop/exit evidence and inactive state, no active request or child
task, reconciled owner/session/process identity and liveness, live STOP and
workflow/accounting facts. Keep `runs/opencode-control/owner.json` at its historical
path. Process absence alone is insufficient. A live or ambiguous owner blocks a
second primary. Reconcile a stale owner using those combined facts or the bounded
crash-exit procedure below; a stale PID/status alone neither authorizes takeover
nor blocks forever. Preserve evidence; never terminate an unverified process or
infer stop from raw request abort/Esc. Resume an interrupted iteration from its
existing begin and retained artifacts/status, never another begin. Ownership
recovery consumes no start, closes no cycle and creates no report or reporter.

Stop conditions are an explicit operator stop (including a soft pause), the shared
operator STOP marker (`runs/opencode-control/STOP`), a genuinely user-only action,
an unrecoverable infrastructure/provider failure after bounded diagnosis, or verified
whole-project completion. Toggle OMP `/loop` off and verify inactive native state,
requests and children; safely clean owned work and preserve pending/accounting
state without retry spin. Only the operator clears STOP; a new explicit continue
request does not clear it. Ordinary milestones, N exhaustion, incomplete acceptance
and changed approach are decision/continuation points, not stops or whole-project
completion.
No additional approval gate beyond standing authorization/safety. Optional help
cannot block independent work. Mode, protected-input, runtime ownership and
explicit UAC-confirmation boundaries remain unchanged. This policy does not launch
a primary; a bounded specialist must not start the native driver.

### OMP-only continuation

Use `docs/OMP_AUTONOMOUS.md` for the existing OMP `/loop` after the live STOP,
ownership and workflow gates pass. `Esc` interrupts a turn but does not disable
the loop; toggle `/loop` off and verify native state and inactive requests/children
before releasing ownership. Preserve the historical STOP/owner paths, unfinished
begins and pending gates. Standalone OpenCode/OmO continuation support is suspended;
retained profiles and archived instructions are recovery material, not another
supported primary. A crash without a cancellation receipt uses the bounded
owner-recovery procedure below, never an automatic restart.

### Crash-exit owner recovery (2026-10-23 clarification)

The session-specific exit/closure gate above concerns present execution capability,
not proof that an orderly native cancel was the last historical action. After an
emergency/crash exit, a missing historical cancel receipt need not block recovery
forever. Normal owner release still requires native stop and verification above;
this is not permission to replace cancellation with process termination.

Default may record an evidence-backed crash-exit closure and mark a stale owner
`released` only when ALL of these combined facts are retained under project_root:

1. Bind the exact owner record to its invocation/log, native session and available
   process identity. A legacy record missing its session field needs corroborating
   session/result records; an unmatched PID or `idle` label is insufficient.
2. Inspect the native session/events and last known turn/loop state. Record missing
   history explicitly. `passed`, `check:false` or `step-finish` is not cancellation
   proof; unknown historical loop state must not be relabelled cleared/cancelled.
3. A current process/session/task inventory must establish that no old executor,
   server, request, child or specialist can continue that owner. Correlate process
   identities/parents and native task records, not just one PID or executable name.
   Account for every surviving execution channel, including bounded specialists;
   no competing primary, live execution channel or unresolved ownership may remain.
   Any retained loop marker must be inert without an executor; do not reopen/resume
   that old session before native cancellation/state reconciliation.
4. Re-read live STOP, pause, STATE, plan and workflow/accounting immediately before
   release/claim. Preserve unfinished IDs/artifacts and all pending gates. STOP or
   pause still forbids continuation; only the operator clears STOP.

Record the source owner/session/process identities, timestamped evidence paths,
observed inactivity, missing historical cancel and crash-exit reconciliation basis.
This proves current non-executability, not when/how the old process exited. Any
unmapped/live executor, active or unresolved request/child, incomplete inventory or
uncertain session binding blocks release; missing history alone does not. Recheck
live facts before claim if the snapshot has aged or state changed. Recovery itself
starts no driver/RE iteration, revises no plan/budget, closes no cycle and creates
no reporter; a subsequent OMP ownership claim still passes every shared gate.
