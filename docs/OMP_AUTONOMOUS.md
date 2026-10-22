# OMP native `/loop`

OMP `/loop` is one of the two supported native continuation drivers. OpenCode's
isolated native `/ralph-loop` is its peer. The environment receiving the explicit
continue instruction owns the single current primary; the two drivers never run
concurrently. Both follow the same shared lifecycle in
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`,
`AUTONOMOUS_RE_STATE.md` and the active plan. This guide adds no scheduler,
watcher, adapter or separate accounting path.

## Before enabling `/loop`

In the current OMP interactive session:

1. Read `AGENTS.md`, `AUTONOMOUS_RE_LOOP.md`, `AUTONOMOUS_RE_GLOBAL_PLAN.md`,
   `AUTONOMOUS_RE_TASK_PLAN.md`, `AUTONOMOUS_RE_USER_ACTIONS.md`,
   `AUTONOMOUS_RE_REPORTS.md`, authoritative `AUTONOMOUS_RE_STATE.md`,
   `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`, this guide and
   `reviews/workflow-status.json`; run `python tools/re_workflow.py status`.
2. Check the shared `runs/opencode-control/STOP`, the old primary's native
   session/loop state, active requests and children, owner/session/process identity,
   pending review/reporting/accounting gates and unfinished iteration IDs. Process
   absence, a stale PID or an `idle` owner field alone does not prove closure.
   Reconcile stale ownership only after session-specific native stop/exit evidence
   and request/child inactivity prove it inactive. A live or ambiguous owner blocks.
3. Recover an unfinished iteration from its existing begin and artifacts; never
   create a duplicate begin or advance its ID. Pending review, transition,
   accounting, required reporting, or shared STOP blocks both drivers.
4. Once every shared gate passes, write the current OMP environment/session to the
   shared owner record `runs/opencode-control/owner.json` before work. Its historic
   `opencode` filename is not an environment restriction. Ownership remains an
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
/loop "Continue the whole project from the authoritative AUTONOMOUS_RE_STATE.md Current NEXT and active AUTONOMOUS_RE_TASK_PLAN.md. Before substantive work, read AGENTS.md, AUTONOMOUS_RE_LOOP.md, AUTONOMOUS_RE_GLOBAL_PLAN.md, AUTONOMOUS_RE_TASK_PLAN.md, AUTONOMOUS_RE_USER_ACTIONS.md, AUTONOMOUS_RE_REPORTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, docs/OMP_AUTONOMOUS.md, docs/OPENCODE_AUTONOMOUS.md, reviews/workflow-status.json, and run python tools/re_workflow.py status. Use the shared lifecycle: one meaningful milestone per durably begun iteration; verify the real intended consumer, clean up owned runtime, commit only owned changes, and finish/report before the next begin. Count every unique durable start including failed, research-only, partial and interrupted work. Before each begin, check shared STOP, pending review/reporting/accounting, unfinished IDs and sole-primary ownership. The explicit continue instruction selects its receiving environment as the sole primary; never run both native drivers concurrently. Verify old-driver native stop/exit, session/owner identity, active requests and children before handoff; process presence/absence or stale owner fields alone prove nothing. Reconcile stale ownership only with session-specific inactivity evidence. Resume an existing unfinished ID and its artifacts; never create a duplicate begin. Use only the named OMP specialist roles: re-strategist via @slow, re-results-reporter via @task. Wait for real completion; independently verify each receipt, role, agent identity, success, actual usage and result. Missing proof keeps the gate pending. Never substitute the primary/default agent, change model-role mappings, weaken acceptance, reset accounting, duplicate a specialist, or rewrite historical results. N and the hard cycle maximum are review/closure decision points, not stops or reasons to request new RE permission. Preserve standing authorization across iterations and cycle transitions. STOP and soft pause apply to both drivers; never switch automatically, never clear STOP yourself, and preserve pending state. Use only the selected session's documented native stop control at a stop. Stop only for the shared whole-task conditions in AUTONOMOUS_RE_LOOP.md and AGENTS.md; claim project completion only after all GLOBAL_PLAN acceptance is independently verified."
```

`/loop <prompt>` starts OMP's built-in interactive loop; bare `/loop` toggles it.
`Esc` interrupts a turn but does not disable an active loop. To stop or transfer,
use `/loop` again and verify the loop is off; then verify that the request, session
and children are settled and update/release the shared owner record only with
session-specific evidence. An explicit pause never switches to OpenCode, and an
explicit continue never clears STOP. On a stop, preserve unfinished begins and all
pending workflow state. Only the operator clears STOP. Follow the shared
cross-environment handoff protocol before another primary starts.

At each repeated turn, reread current STATE/plan/status. Do not treat OMP Loop turns
as RE starts; the accounting helper's durable iteration IDs are authoritative.
A turn boundary does not waive N, reviews, closed-cycle reporting, ownership,
acceptance, cleanup or commit requirements. Review and cycle transitions continue
under the same standing authorization only after the required `@slow`/`@task`
results are independently verified. Whole-project completion requires every
`AUTONOMOUS_RE_GLOBAL_PLAN.md` criterion; intermediate milestones are not completion.
