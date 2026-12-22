# OMP native `/loop`

OMP `/loop` is the sole supported native continuation driver. Standalone
OpenCode/OmO continuation support is suspended; retained profiles are recovery
material, not an active execution route. One OMP primary follows the lifecycle in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
`AUTONOMOUS_RE_STATE.md` and the active plan. This guide adds no scheduler,
watcher, adapter or separate accounting path.

## Start from the checkout

Open this checkout in Orca or run `omp` from its root. Use your normal OMP
settings for roles, tools, context management and retries. No project launcher,
extension or prompt prefix is required. Each specialist reads the saved role
at dispatch. Temporary model selections in the primary remain session-local.

## One response per milestone

After compaction, refresh STATE, status and any unfinished start before resuming.
Keep large logs in runs and read focused ranges. Use web research for a concrete question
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

This is a response rule. The workflow tracks durable iteration IDs independently
of chat sessions. Follow the single-primary handoff procedure in the cycle
workflow when transferring work or recovering from a crash.

## Entry checks

Within one context, reuse the unchanged instructions below. Refresh live
controls and the STATE header every turn. Locate Current NEXT before reading
STATE so the range ends there, including any current operator addendum.
After compaction reload missing instructions and the active outcome.

1. Read `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
   `AUTONOMOUS_RE_GLOBAL_PLAN.md` (compact current strategy/milestones),
   `AUTONOMOUS_RE_TASK_PLAN.md`, `AUTONOMOUS_RE_USER_ACTIONS.md`,
   `AUTONOMOUS_RE_REPORTS.md`, the live compact `AUTONOMOUS_RE_STATE.md` header
   through mode, Iteration and sole Current NEXT (additional history/evidence on demand),
   `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, this guide and
   `reviews/workflow-status.json`; run `python tools/re_workflow.py status`.
   Read `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` only when historical cycle
   context or recovery requires it; it is not part of the mandatory entry path.
2. Check STOP, pauses, live workflow status and pending work. The operator runs
   one primary per checkout. Resolve any actual handoff before starting work.
3. Recover an unfinished iteration from its existing begin. Settle pending
   reviews, transitions and reporting before starting another iteration.

The operator's explicit OMP continue instruction selects OMP under standing
authorization; no additional RE permission is required. Do not change OMP model-role
mappings. Lifecycle specialists remain the existing `re-strategist` via `@slow`
and `re-results-reporter` via `@task`, with independent receipt, role, identity,
success, actual usage and result verification. Missing proof keeps the shared gate
pending; never substitute the current primary or a native subagent.

## Start and stop

Use OMP's built-in syntax in the selected interactive session:

```text
/loop Продолжай автономный RE по AGENTS.md, STATE и плану. Сам выбирай задачи. Один этап за ответ, краткий отчёт. Без push.
```

`/loop <prompt>` starts OMP's built-in interactive loop; bare `/loop` toggles it.
`Esc` interrupts a turn but does not disable an active loop. To stop or release
ownership, use `/loop` again and verify the loop is off; then verify that the
request, session and children are settled and update/release the shared owner
record only with session-specific evidence. An explicit continue never clears
STOP. On a stop or pause, preserve unfinished begins and all pending workflow
state. Only the operator clears STOP. Follow the ownership and crash-exit recovery
protocol before another OMP primary starts; never run concurrent primaries.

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
