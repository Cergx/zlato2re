# OMP native `/loop`

OMP `/loop` is the sole supported native continuation driver. Standalone
OpenCode/OmO continuation support is suspended; retained profiles are recovery
material, not an active execution route. One OMP primary follows the lifecycle in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
`AUTONOMOUS_RE_STATE.md` and the active plan. This guide adds no scheduler,
watcher, adapter or separate accounting path.

## Economy profile

From the project root run `python tools/omp_loop.py --check` to check the
effective routes without calling a model. After settling any prior primary,
run `python tools/omp_loop.py` for a fresh interactive session. This opens OMP
only. Start native `/loop` explicitly after the checks below. Existing sessions
retain their original primary configuration. Do not run two primaries.

The launcher and specialist bridge load `tools/omp_loop.yml` for these processes
only. Default, plan, slow and task use opencode-go. The bridge still invokes
the named roles in independent sessions. Automatic model fallback, context
promotion, quota waiting and retries are disabled. The former bridge retry
environment overrides no longer apply. The OMP `--offline` option limits
auxiliary providers, but the selected provider still needs network access.
Do not silently re-dispatch after quota errors. Preserve pending work, verify
whether there is a usable completed result, respect retry-after and stop
continuation on a provider blocker. Never substitute OpenAI automatically.
Any separate OpenAI audit is a manual operator decision outside this loop.

## Before enabling `/loop`

In the current OMP interactive session:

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
   historical path and `runs/opencode-control/STOP` unchanged. Ownership remains an
   instruction-driven protocol rule, not an OS lock.

The operator's explicit OMP continue instruction selects OMP under standing
authorization; no additional RE permission is required. Do not change OMP model-role
mappings. Lifecycle specialists remain the existing `re-strategist` via `@slow`
and `re-results-reporter` via `@task`, with independent receipt, role, identity,
success, actual usage and result verification. Missing proof keeps the shared gate
pending; never substitute the current primary or a native subagent.

## Start and stop

Use OMP's built-in syntax in the selected interactive session:

```text
/loop Продолжай по AGENTS.md, docs/OMP_AUTONOMOUS.md, текущему STATE и плану. Сам выбирай и пополняй задачи для игрока. Только офлайн и скрытый Tk, без запуска игры, OpenAI и push.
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
