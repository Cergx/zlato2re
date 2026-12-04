# Persistent autonomous RE cycle workflow

Lifecycle dispatch is instruction-driven at each RE iteration boundary, not an RE
scheduler, filesystem ACL or automatic model switch. Two existing native
continuation mechanisms are peers: OMP's interactive `/loop` and isolated
OpenCode's native `/ralph-loop`. The environment receiving the explicit continue
instruction selects the single primary for that authorized run; neither choice
changes STATE, plans, accounting, review/reporting, STOP or specialist routing.
Each durable iteration remains one meaningful milestone with separate begin/finish,
verification, cleanup, commit and report. Setup/reviews/reporting are not RE starts.
STATE is factual authority and contains the only Current NEXT; plans define outcomes.
The current session's execution todos contain current-iteration work only.

## Ownership after bootstrap

| Surface | Writer |
| --- | --- |
| GLOBAL_PLAN, TASK_PLAN, LOOP, USER_ACTIONS; reviews, plan/report archives, transition receipts | `re-strategist`, through existing OMP `@slow` role only |
| Factual STATE and its single NEXT; appended iteration start/report entries; workflow pending/ack status | default agent |
| RESULTS_RU, including bootstrap status and incomplete-entry repair | `re-results-reporter`, through existing OMP `@task` role only |

Other agents cannot edit these surfaces. Default may propose changes and commit
completed owner edits without rewriting them. Slow returns factual/NEXT alignment
to default rather than editing STATE. Ownership is a workflow rule, not technical
filesystem enforcement. Do not change user model-role mappings. Missing/mismatched
routing must remain pending, never silently fall back to default.

## Native primary selection and handoff

The explicit continue instruction received in OMP or OpenCode selects that
environment as the single primary under standing authorization. No renewed RE
permission is required. The selected primary must read the shared owner record
(`runs/opencode-control/owner.json`), identify its native session and, when all
gates pass, record the selected environment, native session ID, active status,
available process identity and session-evidence path before work. The legacy path
name does not make this OpenCode-only. After verified native stop/exit, process
identity, request/child inactivity and accounting checks, record the evidence and
mark the old owner `released`. A legacy `idle` value, missing session ID or stale
PID alone does not prove release. This record is instruction-driven coordination,
not a filesystem lock.

Before any new primary or cross-environment handoff:

1. Check `runs/opencode-control/STOP`; it blocks both drivers. A soft pause also
   stops both and never triggers an automatic switch. Only the operator may clear
   STOP; an explicit continue instruction does not remove it.
2. Verify the previous primary's native loop state, current request, child tasks,
   specialist tasks and owner/session/process identity. Confirm session-specific
   stop/exit evidence and current `re_workflow.py status`. Process presence or
   absence, a stale PID or an `idle` field alone is not proof.
3. OMP `/loop` state is session-local. `Esc` may abort its current turn while the
   loop remains enabled; toggle `/loop` off and verify its state. In the selected
   OpenCode 1.19.3/OmO 4.14.1 profile use `/cancel-ralph` and verify Ralph state
   is cleared. In either environment, confirm no request or child remains active.
4. A stale owner record must not block forever: reconcile it only after the
   session-specific native stop/exit, owner/process identity and child-task facts
   prove inactivity; record that evidence and release the old owner before claim.
   A live or ambiguous owner blocks a second primary.
5. If status reports an unfinished iteration, resume its existing begin and
   retained artifacts; do not create another begin or advance to a new ID. Pending
   review, accounting, transition or required closed-cycle reporting blocks work
   in both environments until resolved.

Transfer does not consume an RE start, change cycle/reporting state, or alter
model/role routing. If checks pass, the explicitly selected environment may take
over without another user question. Do not add a loop, scheduler, watcher or
adapter.

| Handoff case | Required result |
|---|---|
| OMP `/loop` active, request active, or children active; target OpenCode | Stop/settle OMP natively and verify before OpenCode; otherwise block |
| OpenCode `/ralph-loop` active, request active, or children active; target OMP | Cancel/settle OpenCode natively and verify before OMP; otherwise block |
| Either direction, old owner record stale but native/session/process/child evidence proves inactivity | Reconcile and release that record, then transfer |
| Either direction, owner live or evidence ambiguous | Block the second primary |
| Either direction, one iteration has a durable begin but no finish | Transfer ownership only after old primary is inactive; recover that same ID/artifacts, never begin another |
| Either direction, STOP, pending review/accounting, or required reporting | Keep both drivers stopped until the shared gate is resolved; never auto-switch |

---
## Before substantive work

1. Read LOOP, factual STATE/compact handoff, active TASK_PLAN, REPORTS and
   `reviews/workflow-status.json`; run `python tools/re_workflow.py status`.
2. Resolve unfinished reports from STATE and selected evidence. Never call failed,
   research-only or interrupted substantive work mere preparation. The budget uses
   unique started iteration IDs, including unfinished ones. A STATE high-water
   without matching accounting blocks new work until reconciled.
3. Pending review/transition: inspect the recorded agent once. If still running,
   wait; do not spawn another reviewer. If failed/interrupted/dead, preserve all
   inputs and resume that transition in a **fresh** task session only after verifying
   no prior reviewer remains active. Update the pending agent ID. Never infer
   completion from files appearing or from an old agent name after restart.
4. Review is a mandatory checkpoint at the end of every N-start interval, or early
   only on achieved outcome, materially invalidated route/scope, necessary
   protected-file change, or repeated equivalent failures with no useful in-plan
   alternative. Keep immediate safety stops. Plan `N` is the budget for the current
   interval, not a limit on the cycle or the project: `review_due` means "decide",
   never "stop". Use `request-review --reason <specific-reason>` and dispatch slow;
   do not begin another RE iteration while it is pending. N is a maximum, not a
   quota. Exhausting N, an incomplete acceptance verdict or a needed change of
   approach are not user-required blockers and never end the authorized run by
   themselves (see "Review decisions at an interval boundary").
5. Wait for required results reporting and verify its completion before corresponding
   next-cycle RE continuation. A failure remains durably pending and pauses the run
   without retry spin. Do not rerun strategic review to repair a Russian summary.
6. Otherwise maintain the OMP execution plan and run
   `python tools/re_workflow.py begin --iteration <number>` **before** substantive
   RE. It appends one durable start marker, not an outcome claim. Routine choices
   within the active target/boundaries need no strategic consultation: default may
   fix local query/harness errors, follow new dependencies and change methods.
   A missing input, failed query or local contradiction is not automatically a
   materially invalidated route. Pivot after equivalent failures when a useful
   in-plan alternative remains; do not review every iteration/local obstacle.
   Cycles normally span3–5 dependent iterations through source/caller analysis,
   actual required-input producers, supported implementation and actual intended-
   consumer verification. Checkpoints are not one-query tasks. Standalone fixtures
   are intermediate unless explicitly independently useful. Never manufacture N steps.

## Iteration close

Verify the changed surface, preserve evidence, clean verified owned runtime and
instrumentation, and update factual STATE/NEXT. Append exactly one compact report:

```text
python tools/re_workflow.py finish --iteration <number> --outcome <outcome> --body runs/<id>/iteration-report.md
```

Outcomes: `completed`, `partial`, `failed`, `research-only`, `interrupted`. Normally
<=200 words: intended outcome; actual result; new executable port behavior (or none);
native/static findings and meaning; blocker/refutation; meaningful verification and
code/evidence/commit references; proposed action; measured usage/time or `unavailable`.
Distinguish native, calculated port, captured/admitted, PORT_ONLY and unsupported.
No raw logs here. The canonical report markers carry iteration/cycle IDs. Identical
retry is a no-op; a different second final report is rejected. Correct a factual
mistake explicitly, preserving its original report. A started interrupted iteration
must be accounted accurately before another starts, not reused for indefinite work.
Commit only coherent owned changes. The helper never changes protected plans,
resets REPORTS or executes a task/model/game. It cannot infer semantic early-review
conditions: default must request them. Run status after closing; at N or achieved
outcome dispatch slow and wait for its decision (see "Review decisions at an interval
boundary"). Under the same authorized verified native driver, after all
required review/transition/reporting gates settle successfully, re-read live
STATE/NEXT and begin the next iteration without another user command. Do not stop
the whole run or mark the project complete merely because one milestone finished.

## Review decisions at an interval boundary

`status` returns `review_due` when the current interval budget `N` is spent. That is a
checkpoint, not a stop: the completed review must end in one of three executable
decisions recorded by `re-strategist`, and default then applies it mechanically.
Standing authorization already covers all three; none of them needs a new user prompt.

1. **Extend the same cycle** (`decision:"extend_budget"`): keep the cycle ID, every
   consumed start, report and count; archive the superseded plan revision and the
   pre-revision reports verbatim; write the next plan revision with a new finite
   interval budget `N` (1–10) and `review_baseline` equal to the factual STATE
   high-water; write the ready revision receipt last. Default verifies with
   `python tools/re_workflow.py verify-revision --receipt <path>` and applies it with
   `python tools/re_workflow.py revise --receipt <path>`, which clears the pending
   review and re-arms `execute` without resetting accounting or creating reporting.
2. **Revise the approach in the same cycle** (`decision:"revise_approach"`): identical
   mechanism and identical accounting preservation; only the method/target of the
   remaining in-plan work changes.
3. **Close the cycle honestly** with `completed|partial|blocked|superseded` and choose a
   new useful project task: use the closed-cycle protocol above (archives, closure,
   successor plan, reset REPORTS last, ready transition receipt), then default runs
   `verify-transition` and `activate` and dispatches the reporter for the closed cycle.

The cycle keeps a hard maximum of `HARD_CYCLE_MAX` (10) unique starts. At that ceiling
`status` returns `cycle_hard_max_reached` and `revise` refuses another extension
(`counted_iterations < 10` is required), so the review must close the cycle honestly
and select the next direction instead of extending forever. Never rename the same task,
drop a consumed start, weaken acceptance or reset accounting to gain budget, and never
re-dispatch a review for a state whose review already completed.

Stop conditions are exactly: an explicit operator stop (including a soft pause), an
operator STOP marker, a genuinely user-only action, an unrecoverable
infrastructure/provider failure after bounded diagnosis, or verified completion of the
whole project goal. An ordinary milestone, N exhaustion, an incomplete acceptance
verdict or a change of approach do not stop the run and do not complete the project.

## Fresh, compact OMP task dispatch

Project definitions: `.omp/agents/re-strategist.md` (`model: "@slow"`) and
`.omp/agents/re-results-reporter.md` (`model: "@task"`). The existing specialist
bridge invokes these OMP roles directly. Their configured model routes are
operator-owned and may change at any time; no provider, model or thinking-level
allowlist or equality check applies. The bridge records the configured route only
as a dispatch-time observation and verifies the role argument, definition identity,
successful process, actual child usage and final result.

Use `tools/omp_specialist_bridge.py --agent <name> --assignment-file <path>` with
one compact assignment inside the repository. Explicitly require `AGENTS.md` and
this workflow document to be read; do not attach the main conversation, all
evidence or raw logs. Check the existing definition's name, role, tool allowlist
and no-prewalk/no-advisor/no-spawn settings. Do not change role mappings or use a
default/main-agent substitute.

Accept a completed dispatch only when the receipt has `role_verified`,
`agent_identity_verified`, `execution_succeeded`, `usage_verified`,
`result_verified` and `execution_verified` all true, with a readable final result.
The observed provider/model values are factual usage metadata, not a gate. Missing
role, identity, success, usage or result proof leaves the review/report pending.
Persist the completed bridge run ID as `agent_id` in workflow status, then
independently inspect the receipt and result before applying or acknowledging it.
No recursive reviews/advisors or concurrent duplicate specialists.

## Strategic transition (slow only)

Bootstrap is `BOOTSTRAP-946`, baseline946, no closed RE cycle and no historical
reports fabricated. Slow finalizes initial plans and Russian user actions, reviews
initial strategy, then writes a ready bootstrap receipt. Initial N defaults5.

For a genuinely closed cycle/replaced outcome:

1. Independently inspect actual results, selectively checking code/evidence. Write
   `reviews/review-<cycle-id>.md`: candid verdict, supported behavior/remaining
   labels, necessary dependencies, repeated research/fragmentation/setup failures,
   corrections, next coherent outcome, escalation, optimization and useful user
   assistance. Reviews may be short when the decision is straightforward; there
   is no word minimum. Recommendations are advisory unless a genuine prerequisite/
   authorization boundary applies; no new user gate beyond standing authorization
   and safety rules. Optional help never blocks independent autonomous work.
2. Archive the **verbatim final task-plan revision and active REPORTS** first:
   `reviews/archive/<cycle-id>/task-plan-r<revision>.md` and `iteration-reports.md`.
   Add `closure.json` with cycle, final revision, actual iteration range, outcome and
   status `completed|partial|blocked|superseded`. Never overwrite different archives;
   identical retry reuses them. A genuinely closed/replaced outcome uses a fresh
   cycle ID, but a same-outcome plan revision does not close the cycle (see below).
   Never erase budget by renaming preparation, failed starts or unresolved edges.
3. Update GLOBAL_PLAN where justified; write the next TASK_PLAN with N<=10 and
   refresh Russian USER_ACTIONS. Normally N=3–5 (max10); bounded optimization
   exceptions are below. Required plan fields are in its `re-plan` metadata plus
   human sections: ID/revision/type/global milestone, coherent target, baseline/
   review baseline, N, observable consumer acceptance, necessary reuse, short
   dependent work/checkpoints, early review/stops, boundaries, latest review and
   relevant recommendations. Archive even an unexecuted superseded plan honestly.
4. Validate review, archives/hashes and next plan. **Only then** reset REPORTS to
   its next-cycle header. If interruption occurs at any point, the pending review
   blocks new RE; the original reports must remain in place or in verified archives.
5. Last, write `reviews/transitions/<closed-cycle-id>.json`, `status:"ready"`, with
   next-cycle/plan/review hashes, immutable archive paths/hashes and closure path.
   Bootstrap uses `bootstrap-946.json`, `closed_cycle:null`, no fabricated archives.
   Use the receipt schema below. This is a completion record, not a checkbox
   replacing verification. Return paths and recommended STATE/NEXT alignment.
6. Default verifies with `verify-transition --receipt <path>`, aligns factual
   STATE/NEXT without rewriting owner edits, then `activate --receipt <path>`.
   Activation clears pending review and creates pending reporting for the **old**
   cycle (bootstrap status only initially). Retry of the same activation is a no-op;
   never reset reports or restart reporting after acknowledged completion.

Receipt JSON fields: `schema:1`, `status:"ready"`, `transition_id`, `closed_cycle`
(string or null), `next_cycle`, `review_path`, `review_sha256`,
`next_plan_sha256`, `global_plan_sha256`, `user_actions_sha256`,
`reports_sha256` (new empty active report file), `closure_path` (or null),
`archives:[{kind:"task_plan"|"reports"|"closure",path,sha256}]` (empty on bootstrap).
The archived plan and reports must name `closed_cycle`; the new plan/report header
must name `next_cycle`. A pending incomplete transition never counts as active.

### In-cycle revision without outcome replacement

Same-outcome revisions preserve the cycle ID, baseline and **all** unique starts,
failed/interrupted IDs, reports and counts. Do not create a cycle per missing edge
or rename to escape N. A budget revision must be explicit and retain consumed
starts; it is not permission to continue after an unreviewed exhausted budget.
Only a genuinely replaced/closed outcome uses the cycle-close protocol above.

1. Inspect current STATE, active plan/REPORTS and workflow status. Reconcile any
   started work; never infer zero from an empty final-report list. If review is
   pending, preserve its inputs/agent identity and block new RE until verified
   completion; never duplicate a running reviewer.
2. Before replacing files, archive the verbatim prior plan revision and pre-edit
   reports (and any compacted detailed global history) under clearly named paths.
   Record hashes and a **revision** closure: superseded revision, successor,
   actual starts/count/range and `cycle_closed:false`. For a zero-start revision,
   state `superseded-before-iteration`, zero and no iteration range. Do not create
   a cycle closure or overwrite different immutable archives. Verify archives and
   retain a pre-revision recovery record before replacement.
3. Finalize plan/global/user actions and update REPORTS metadata only, preserving
   every start/report verbatim; **no reset**. Verify files/hashes/accounting, then
   write a ready **revision receipt last**, explicitly `closed_cycle:null`,
   `cycle_remains_open:true`, no reporter, no closed-cycle activation. Keep the
   prior activation receipt historical; do not overwrite it with new plan hashes.
4. Default checks the revision receipt, aligns factual STATE/NEXT and resolves any
   pending review only after verified completion under its status ownership.
   Do not pass this receipt to closed-cycle `activate`/`verify-transition`, create
   pending reporting or restart acknowledged reporting. On interruption preserve
   accounting/recovery inputs and finish the same revision; no fabricated close.

Revision receipt fields: `schema:1`, `status:"ready"`,
`kind:"in_cycle_plan_revision"`, `closed_cycle:null`, `cycle_remains_open:true`,
`cycle_id`/`next_cycle` naming the same cycle, `decision:"extend_budget"|"revise_approach"`,
`review_budget` (equal to the new plan `N`), `review_baseline` (equal to the factual
STATE high-water), `preserved_iterations` (every archived report ID), `review_path`
plus `review_sha256`, optional `disposition_path`/`disposition_sha256`,
`next_plan_sha256`, `global_plan_sha256`, `user_actions_sha256`, `reports_sha256`, and
`archives:[{kind:"task_plan"|"reports"|"closure",path,sha256}]` covering the superseded
plan revision, the pre-revision reports and, when used, a revision closure declaring
`cycle_closed:false`. Default applies it with
`python tools/re_workflow.py revise --receipt <path>`; `reviews/workflow-status.json`
keeps the prior activation history and records the authorized interval, budget,
baseline and preserved starts. A pending review stays pending until that verified
revision, and `begin` remains refused while it is pending.

The authorized C017 revision1→2 correction has zero starts and no pending review/
reporting. It leaves workflow-status unchanged; its historical C016 activation
remains intact. No RE begin/finish, reporter or new cycle occurs for that correction.

## Results reporting after new planning

Only after a genuine cycle close and successful successor activation, default
dispatches one fresh `re-results-reporter` for that closed cycle and waits. A
superseded plan revision is not a cycle close and produces no result block.
Supply old archived plan/reports, completed review, closure and selectively
relevant evidence paths. New plan is direction context only. Reporter writes
**only** RESULTS_RU and its own temporary artifacts; never code/evidence/plans/
STATE/LOOP, experiments, new direction or further agents. Normally60–120 Russian
words per closed cycle:
cycle/range, goal, concrete result/acceptance, meaningful user check if available,
main limitation and detailed review reference. Say explicitly if no gameplay was
added. Optimization results require measured comparison or honest `unmeasured`.

Use one block per cycle:
`<!-- re-result {"kind":"cycle_result","cycle_id":"...","recorded_utc":"<system-generated UTC ISO 8601 timestamp>"} -->` ...
`<!-- /re-result -->`. Before append, check cycle ID. Completed duplicate is a no-op;
repair incomplete tail on retry, never append another copy. Initial bootstrap uses
`kind:"bootstrap_status",cycle_id:"BOOTSTRAP-946",recorded_utc:"<system-generated UTC ISO 8601 timestamp>"` and explicitly says it is excluded
from closed-cycle results. After verifying the completed block, default runs
`python tools/re_workflow.py reported --cycle <id>`. On failure keep pending marker
and immutable source archives; retry reporter, not review. Read the new plan and
slow handoff, update OMP iteration plan, and continue on the next permitted external
invocation. Setup must end without Iteration947 or `/loop`.
Every newly added `re-result` block (`cycle_result` and `bootstrap_status`) must
include `recorded_utc` in its opening JSON marker: UTC ISO 8601 with an explicit
timezone, obtained from the system clock at first insertion, not cycle finish.
The reporter has no clock tool: default parent must supply a fresh system-clock
value immediately before the reporter's single write operation; reporter uses it
verbatim. On retry, repair or re-confirmation, preserve the existing value
byte-for-byte; never regenerate it. Historical blocks without the field remain
valid and must not be backfilled.


Reporter preservation guard: use explicit ranged reads and fresh hash-anchored gap
edits, never a whole-file overwrite of existing results. The reporter definition
withholds the ordinary `write` tool. This is a scoped tool restriction, not a
filesystem ACL. Bootstrap caught a clarification overwriting the prior block;
the pending marker was retained and a fresh reporter restored its own logged text
by appending after the unchanged clarification. Parent verifies the actual prefix
and complete unique marker before acknowledgement, not the agent's success claim.

## Machine-readable headers

TASK_PLAN has one JSON comment `<!-- re-plan {"cycle_id":"RE-C001","revision":1,
"status":"active","type":"investigation+gameplay integration","global_milestone":"G...",
"baseline_iteration":946,"review_baseline":946,"N":5,"latest_review":"reviews/..."} -->`
(on one line). REPORTS begins `<!-- re-reports {"cycle_id":"RE-C001",
"revision":1,"review_baseline":946,"N":5} -->` on one line. The helper emits
start/report markers; cycle/baseline remain authoritative for accounting. `N` is the
budget for the current review interval and `review_baseline` is the factual high-water
already covered by a completed review, so `status` compares starts above
`review_baseline` with `N` and counts the whole cycle against `HARD_CYCLE_MAX` (10).
`reviews/workflow-status.json` stores active cycle, pending review agent/reason,
last transition, the resolved `last_review` decision and its authorized interval, and
pending results reporting. No token/time estimates are fabricated.

## Optimization restraint

Assess demonstrated expensive setup/context, duplicate scans/validation, unreliable
observation and overly broad tests. An optimization cycle may be1–2 iterations: name
observed bottleneck, bounded change, measured baseline or honest observable proxy,
acceptance/regressions, benefit and limits. No speculative optimization, weaker gates
or repeated infrastructure polishing. Workflow operations do not consume RE N, but
must not become the main workload. Optional user assistance never stops other work.

## Native continuation drivers

`docs/OMP_AUTONOMOUS.md` documents the existing OMP `/loop`;
`docs/OPENCODE_AUTONOMOUS.md` documents the isolated OpenCode native
`/ralph-loop`. These are peer drivers for the same shared lifecycle, not
environment-specific workflows. The current OpenCode profile remains
OpenCode 1.19.3 with official OmO 4.14.1; this installation fact does not make it
the exclusive driver. OMP model-role mappings remain operator-owned.

Both environments use the existing OMP specialist definitions and bridge:
`re-strategist` via `@slow`, `re-results-reporter` via `@task`. Never substitute
the primary/default agent or native subagents for these owners. The bridge verifies
the requested OMP role, definition identity, successful execution, actual child
usage and non-empty result. Observed provider/model metadata is provenance only;
no provider/model/thinking-level expectation gates dispatch. Independently inspect
the receipt and result before applying a review or acknowledging reporting.
Missing proof keeps the shared gate pending. Diagnostic checks do not start RE,
request reviews, acknowledge reporting or append results.

At each iteration boundary, apply shared STATE/NEXT, begin/finish, accounting,
review, reporting, ownership and STOP rules before continuing. `review_due` and
`cycle_hard_max_reached` are strategist decision points—extend, revise or
close-and-reselect—not stops or reasons to request new user permission. The native
driver does not perform these lifecycle checks. A STOP, explicit soft pause,
unresolved gate, user-only prerequisite or bounded unrecoverable infrastructure
failure pauses both modes and preserves pending state without retry spin. Only
the operator clears STOP. Switching drivers never resumes work automatically.

The helper accounts for RE starts but never starts a primary or dispatches
specialists. No automatic RE trigger, filesystem lock, hook-level ownership
enforcement or replacement orchestration framework is introduced. Do not load
retired project-specific loop/retry plugins, commands or headless RE runners from
`archive/opencode-v2-custom/`. Never run OMP and OpenCode primaries concurrently.

## Operator-issued bounded tasks

An operator message that states a task with an explicit result criterion and
budget runs in task mode (see `AGENTS.md`), not as cycle iterations: the task
is the unit of work. Within the budget, default self-fixes the harness,
rebinds pins, re-runs affected checks, and retries after a concrete fix;
internal failures need no separate cycle, review, or confirmation. No
per-attempt strategist, reporter, plan archive, transition, or administrative
pause; no `begin`/`finish` accounting. Records per task: one short goal/budget
entry, factual logs, and one final report with links under `runs/<task>/`.
Historical cycle records stay untouched, and this workflow still governs RE
iterations when the operator resumes them. STOP, ownership, input protection,
and safety rules are unchanged.
