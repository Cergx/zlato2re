# OMP native `/loop`

OMP `/loop` is the sole supported native continuation driver. Standalone
OpenCode/OmO continuation support is suspended; retained profiles are recovery
material, not an active execution route. One OMP primary follows the lifecycle in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
`AUTONOMOUS_RE_STATE.md` and the active plan. This guide adds no scheduler,
watcher, adapter or separate accounting path.

## Start from the checkout

Open this checkout in Orca or run `omp` from its root. Start a fresh session
after updating project settings or extensions. Use the native command below
after checking the prior owner. No Python launcher or global changes are needed.

OMP reads `.omp/config.yml` for all sessions in this checkout, including
ordinary chats and specialist dispatches. Choose models and providers in OMP
as usual. Each independent specialist process reads the current saved
mapping for its named role at dispatch. A temporary selection in the primary
session stays local to that session. Automatic model fallback, context
promotion, quota waiting and retries are disabled. The former bridge retry
environment overrides no longer apply. The primary inherits OMP's configured
tools, extensions, advisor and autolearn settings. Bounded specialists keep
their own tool lists and no-recursion rules.
Do not silently re-dispatch after quota errors. Preserve pending work, verify
whether there is a usable completed result, respect retry-after and stop
continuation on a provider blocker. Agents must preserve the operator's routes.

## One response per milestone

The project configuration requests soft context compaction at 160,000 tokens
with 20,000 recent tokens retained. This is a trigger and can be exceeded.
After compaction, refresh the compact STATE header, workflow status, current
plan and any unfinished start before resuming the same task. Keep large logs
in runs and read focused ranges. Use web research for a concrete question
about the current task. Keep queries generic and keep private project files,
game data, saves, traces and credentials out of external searches.

Game access follows AGENTS.md, the live STATE mode and the scope of the
current experiment. Use the verified disposable runtime and check process
and window identity before input. A hidden Tk test, a retained-data check
and an observation in the original game answer different questions. Pick
the evidence that resolves the current question and record its limits.
Apply the scope rules in docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md at planning
and review. The previous night session's deadline and runtime restrictions
expired with that session.

Each native prompt covers at most one new RE iteration. Finish its checks,
accounting and owned commit, then return a short result (iteration, player
effect, verification, limitations, commit and NEXT, up to 6 lines). If a
review, recovery or reporting handoff is pending on entry, settle that work
instead and return its outcome. Keep mandatory evidence in project files.
The next native prompt continues from live status, independently choosing
the next useful player outcome within the current plan. Replenish the plan
through the verified strategist when needed. Never disable a healthy loop
at a normal handoff. No time budget applies.

The project extension `.omp/extensions/re-loop.ts` recognizes the [RE] prefix
on the prompt body. It also recognizes the two previous project prompts.
Opening OMP, ordinary prompts and specialist runs do not reserve the project.
The first marked prompt exclusively reserves runs/opencode-control/primary.json
using the native PID, session_id and session_file. Check these against the
running process and native session header. Keep the same session throughout.
Before substantive work, record that PID and session_id in owner.json with
environment OMP and status active. If the reservation is missing, check project
trust, extension discovery and the prompt prefix before continuing.

The workflow CLI checks STOP, the owner and the native transcript identity
before begin. Only an assistant stop unlocks another start. Return the handoff
on a duplicate refusal. Markers under primary-sessions/<UUID> prevent duplicate
starts. REPORTS remains authoritative. Never edit markers.

A conflicting reservation, unreleased foreign owner or STOP blocks RE work.
After stopping the loop and verifying release, close the session. Shutdown or
a session change removes only this extension's own reservation. It never
releases owner.json. After a crash reconcile both records using the recovery procedure below.
Archive a stale reservation only after verifying release. Do not remove a
reservation on the basis of elapsed time.

## Ownership checks at entry

Check the prior owner before enabling the loop. On the first marked prompt, verify the reservation and complete these checks before work.

1. Read `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
   `AUTONOMOUS_RE_GLOBAL_PLAN.md` (compact current strategy/milestones),
   `AUTONOMOUS_RE_TASK_PLAN.md`, `AUTONOMOUS_RE_USER_ACTIONS.md`,
   `AUTONOMOUS_RE_REPORTS.md`, the live compact `AUTONOMOUS_RE_STATE.md` header
   through mode, Iteration and sole Current NEXT (additional history/evidence on demand),
   `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, this guide and
   `reviews/workflow-status.json`; run `python tools/re_workflow.py status`.
   Read `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` only when historical cycle
   context or recovery requires it; it is not part of the mandatory entry path.
2. Check the shared `runs/opencode-control/STOP`, the old primary's native
   session/loop state, active requests and children, owner/session/process identity,
   pending review/reporting/accounting gates and unfinished iteration IDs. Process
   absence, stale PID or `idle` owner field alone does not prove closure. A normal
   owner release requires native stop/exit evidence; if a crash leaves no cancel
   receipt, use the shared crash-exit recovery procedure below. A live or ambiguous
   owner blocks.
3. Recover an unfinished iteration from its existing begin and artifacts; never
   create a duplicate begin or advance its ID. Pending review, transition,
   accounting, required reporting, or shared STOP blocks continuation.
4. Once every shared gate passes, write the current OMP environment/session to the
   shared owner record `runs/opencode-control/owner.json` before work. Keep this
   historical path and `runs/opencode-control/STOP` unchanged. The extension
   reservation supplements the operator's ownership protocol.

The operator's explicit OMP continue instruction selects OMP under standing
authorization; no additional RE permission is required. Do not change OMP model-role
mappings. Lifecycle specialists remain the existing `re-strategist` via `@slow`
and `re-results-reporter` via `@task`, with independent receipt, role, identity,
success, actual usage and result verification. Missing proof keeps the shared gate
pending; never substitute the current primary or a native subagent.

## Start and stop

Use OMP's built-in syntax in the selected interactive session:

```text
/loop [RE] Продолжай по STATE и плану. Сам выбирай задачи. Один этап за ответ, краткий отчёт. Без push.
```

`/loop <prompt>` starts OMP's built-in interactive loop; bare `/loop` toggles it.
`Esc` interrupts a turn but does not disable an active loop. To stop or release
ownership, use `/loop` again and verify the loop is off; then verify that the
request, session and children are settled and update/release the shared owner
record only with session-specific evidence. An explicit continue never clears
STOP. On a stop or pause, preserve unfinished begins and all pending workflow
state. Only the operator clears STOP. Follow the ownership and crash-exit recovery
protocol before another OMP primary starts; never run concurrent primaries.

### Emergency/crash exit without `/loop`-off receipt

If OMP exits abnormally before `/loop` is verified off, do not invent a cancellation
receipt or treat an unclosed history as proof that the loop was stopped. Use
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` → “Emergency/crash exit without native
cancellation receipt”. Bind the exact owner to the OMP session and process tree;
inspect the session's last loop/turn state; account for every OMP executor, worker,
request and child; then recheck STOP and workflow/accounting immediately before
releasing the stale owner.

An OMP session file that could be resumed with `--restore` is historical/restartable,
not a live executor by itself. Do not restore or continue the old session during
recovery. Record current non-executability and state plainly if historical loop
disable/cancel is unproven. Any surviving or unmapped process, request, worker,
child, uncertain session binding or incomplete inventory blocks release; name the
specific missing observation needed. Do not kill processes to manufacture closure.

---

At each repeated turn, reread the live compact STATE header through mode, Iteration
and sole Current NEXT, plus active plan/reports/status; read history/evidence on demand.
Do not treat OMP Loop turns
as RE starts; the accounting helper's durable iteration IDs are authoritative.
A turn boundary does not waive N, reviews, closed-cycle reporting, ownership,
acceptance, cleanup or commit requirements. Review and cycle transitions continue
under the same standing authorization only after the required `@slow`/`@task`
results are independently verified. Whole-project completion requires every
`AUTONOMOUS_RE_GLOBAL_PLAN.md` criterion; intermediate milestones are not completion.
