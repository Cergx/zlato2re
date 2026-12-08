# OMP native `/loop`

OMP `/loop` is the sole supported native continuation driver. Standalone
OpenCode/OmO continuation support is suspended; retained profiles are recovery
material, not an active execution route. One OMP primary follows the lifecycle in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
`AUTONOMOUS_RE_STATE.md` and the active plan. This guide adds no scheduler,
watcher, adapter or separate accounting path.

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
/loop "Continue the whole project from the authoritative AUTONOMOUS_RE_STATE.md Current NEXT and active AUTONOMOUS_RE_TASK_PLAN.md. Before substantive work, read the live compact STATE header through mode, Iteration and sole Current NEXT; read additional STATE history and canonical evidence when the current task or recovery requires it. Also read AGENTS.md, AUTONOMOUS_RE_LOOP.md, AUTONOMOUS_RE_GLOBAL_PLAN.md (compact current strategy/milestones), AUTONOMOUS_RE_TASK_PLAN.md, AUTONOMOUS_RE_USER_ACTIONS.md, AUTONOMOUS_RE_REPORTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, docs/OMP_AUTONOMOUS.md, reviews/workflow-status.json, and run python tools/re_workflow.py status. Read docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md only when historical cycle context or recovery requires it, not at every entry. Apply LOOP's verification authority: focused checks are not the whole suite, skips are not executed passes, and C155 permits known foreground-free checks and terminal smoke, not blanket full-suite/desktop execution. Use the shared lifecycle: one meaningful milestone per durably begun iteration; verify the real intended consumer, clean up owned runtime, commit only owned changes, and finish/report before the next begin. Count every unique durable start including failed, research-only, partial and interrupted work. Before each begin, check runs/opencode-control/STOP, pending review/reporting/accounting, unfinished IDs and sole-primary ownership in runs/opencode-control/owner.json. OMP /loop is the sole supported driver; never run concurrent primaries. Verify the previous primary's native stop/exit, session/owner identity, active requests and children before claiming ownership; process presence/absence or stale owner fields alone prove nothing. Reconcile stale ownership only with session-specific inactivity evidence or the bounded crash-exit recovery in docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md; never invent historical cancellation or resume the old session during recovery. Resume an existing unfinished ID and its artifacts; never create a duplicate begin. Use only the named OMP specialist roles: re-strategist via @slow, re-results-reporter via @task. Wait for real completion; independently verify each receipt, role, agent identity, success, actual usage and result. Missing proof keeps the gate pending. Never substitute the primary/default agent, change model-role mappings, weaken acceptance, reset accounting, duplicate a specialist, or rewrite historical results. N and the hard cycle maximum are review/closure decision points, not stops or reasons to request new RE permission. Preserve standing authorization across iterations and cycle transitions. STOP and soft pause forbid continuation; never clear STOP yourself, and preserve pending state. At a stop, toggle /loop off and verify native state and inactive requests/children; Esc alone does not disable the loop. Stop only for the whole-task conditions in AUTONOMOUS_RE_LOOP.md and AGENTS.md; claim project completion only after all GLOBAL_PLAN acceptance is independently verified."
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
