# Persistent autonomous RE cycle workflow

Lifecycle dispatch is instruction-driven at each RE iteration boundary, not an RE
scheduler, filesystem ACL or automatic model switch. OMP's existing interactive
`/loop` is the sole supported continuation driver. Standalone OpenCode/OmO
continuation support is suspended; retained installation/profile data is recovery
material, not another primary. This policy does not change STATE, plans,
accounting, review/reporting, STOP or specialist routing.
Each durable iteration remains one meaningful milestone with separate begin/finish,
verification, cleanup, commit and report. Setup/reviews/reporting are not RE starts.
STATE is factual authority and contains the only Current NEXT; plans define outcomes.
The current session's execution todos contain current-iteration work only.

## Scope of the next experiment

Plan around the observed player action and its consumer. Include a short
decision tree in the active plan. If the first sample, item pair or spell
cannot distinguish the rule, allow a different sample for the same consumer
when it can resolve the gap. Name the evidence that ends the branch. A failed
sample or an empty search alone does not complete that outcome. Use the
authorized alternatives before requesting early review. If the remaining
question serves the same outcome, prefer an in-cycle revision to a partial
close and immediate successor on that question. Preserve all required
checkpoints, safety stops, hard ceilings and genuine acceptance reviews.

After consecutive partial closes without a change reaching the player,
compare the proposed follow-up with a deliverable on another playable path.
Prefer the latter when the follow-up lacks a new distinguishing observation
or a route to integration. State the reason in the existing review.

At every review and plan revision, read the current operator instructions,
AGENTS.md and the live STATE mode. Choose the simplest observation that
distinguishes the remaining hypotheses. State the reason for any narrower
method or launch limit and where it ends. A planned count estimates work.
It does not set the operator's authorization. Never inherit a night-session
deadline, a fixture's zero launches, an old skill's session rules or a
hidden-window test's limits as project policy. Keep historical receipts intact.

When a retained comparison leaves a material contradiction, identify the
native observation that would discriminate. If the current item excludes
that observation, finish the comparison, report its limits and request early
review on acceptance or scope invalidation. The strategist should schedule
the measurement in the next eligible revision or successor under standing
runtime authority. If a concrete blocker remains, record it and choose a
useful alternative. Avoid repetitive tests of the same model. Keep STOP,
ownership, protected inputs, focus checks, cleanup and evidence accounting.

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

## OMP primary ownership

The explicit OMP continue instruction authorizes one primary under standing
authorization. No renewed RE permission is required. The operator runs one
primary per checkout. Check the owner record (`runs/opencode-control/owner.json`)
at handoff or recovery. Identify the session once at transfer. Continuing the
same loop requires no per-turn PID or session ID check. Keep the historical
STOP/owner paths unchanged; their names do not authorize another driver. After verified
native stop/exit, or after the bounded crash-exit recovery below, record current
inactivity evidence and mark the old owner `released`. A released record does not
claim that a historical native cancellation occurred. A legacy `idle` value,
missing session ID or stale PID alone is insufficient. This record is
instruction-driven coordination, not a filesystem lock.

Before any new OMP primary claims ownership:

1. Check `runs/opencode-control/STOP`; it blocks continuation. A soft pause also
   stops continuation. Only the operator may clear STOP; an explicit continue
   instruction does not remove it.
2. Verify the previous primary's native loop state, current request, child tasks,
   specialist tasks and owner/session/process identity. For normal owner release,
   confirm session-specific stop/exit evidence. If emergency/crash exit left no
   receipt, use the bounded recovery procedure below; process absence alone is not
   proof.
3. OMP `/loop` state is session-local. `Esc` may abort its current turn while the
   loop remains enabled; toggle `/loop` off and verify its state. Confirm no
   request or child remains active before releasing ownership.
4. A stale owner record must not block forever. For normal owner release, require
   verified native stop/exit. For a crash with no receipt, reconcile only under
   the bounded recovery procedure below. A live or ambiguous owner blocks a
   second primary.
5. If status reports an unfinished iteration, resume its existing begin and
   retained artifacts; do not create another begin or advance to a new ID. Pending
   review, accounting, transition or required closed-cycle reporting blocks work
   until resolved.

Ownership recovery does not consume an RE start, change cycle/reporting state, or
alter model/role routing. If checks pass, the explicitly authorized OMP primary
may claim ownership without another user question. A live or ambiguous previous
primary blocks a new one; never run concurrent primaries. Do not add a loop,
scheduler, watcher or adapter.

### Emergency/crash exit without native cancellation receipt

Missing historical cancellation is a history gap, not by itself evidence of a
currently executing primary. Normal owner release still requires native
stop verification. After an emergency/crash exit, default may release the
stale owner only when the exact owner is bound to its session/invocation and
process identity; native session/events and the last known loop/turn are inspected
with unknown history stated; a current inventory accounts for all possible
executors, requests, server processes, children and specialist tasks; no live or
unmapped execution channel can continue; and fresh STOP, pause, STATE, plan and
workflow/accounting gates pass.

Record timestamped sources, observed current inactivity, the missing cancellation
receipt and the basis for concluding current non-executability. Never label the
old loop `cancelled`, invent a receipt, kill an unverified process, or resume the
old session as part of recovery. Preserve an unfinished begin and artifacts. An
incomplete inventory, uncertain identity, surviving/unmapped executor or active
request/child keeps ownership blocked and requires that exact uncertainty to be
resolved. Recheck before claim if evidence aged or state changed.

This release records operational state only: it does not prove when or how the
old process exited, change accounting, select a new primary, or start RE.

---

## Before substantive work

1. Read LOOP, factual STATE/compact handoff, `AUTONOMOUS_RE_GLOBAL_PLAN.md`
   (compact current strategy/milestones), active TASK_PLAN, REPORTS and
   `reviews/workflow-status.json`; run `python tools/re_workflow.py status`.
   Read `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` only when historical cycle
   context or recovery requires it; history is not a mandatory entry read.
   For STATE, stop at the sole Current NEXT line (locate it by heading).
   Include any current operator addendum and the active iteration if recovering.
   Reuse unchanged instructions already read in this context. On each turn
   refresh live controls, status, STATE header and changed plan/report sections.
   After compaction reload missing context from these sources. A fresh specialist
   reads its own required sources. Use paths and line ranges across handoffs.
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
   RE. Run begin alone and inspect the JSON before edits, probes or tests.
   Proceed on `start_recorded` for the intended ID. On `already_started`
   reconcile that ID with live status for accounting and cleanup only.
   Further RE requires a fresh authorized start.
   Otherwise follow the current workflow decision. Never chain work behind
   begin based solely on process exit status. Routine choices
   within the active target/boundaries need no strategic consultation: default may
   fix local query/harness errors, follow new dependencies and change methods.
   A missing input, failed query or local contradiction is not automatically a
   materially invalidated route. Pivot after equivalent failures when a useful
   in-plan alternative remains; do not review every iteration/local obstacle.
   Group related changes for one observable outcome through source/caller analysis,
   actual required-input producers, supported implementation and actual intended-
   consumer verification. Checkpoints are not one-query tasks. Standalone fixtures
   are intermediate unless explicitly independently useful. Never manufacture N steps.

## Original-runtime evidence trigger

When launch fails, trace the failing call site before changing a harness.
Check the manifest or traceback to see whether the modified handler actually
ran. For focus failures use the owned launcher and verified window checks.
Do not send global unlock keys, minimize unrelated windows or close unrelated
applications. Separate delivery failures from negative observations in game.
Record materially different attempts together. When none remains, apply the
plan's failure branch and settle the start instead of looping on the blocker.

For a measurement that decides a product change, identify the input, the
observed output and a control that would expose stale or misattributed data.
For example, compare the actual save destination immediately before and after
the action and verify a distinguishing marker of the loaded state. Two reads
of one load establish repeatability within that load only. For contradictory
observations, replay the original input when available before varying one
factor. Record this in the existing evidence, with limitations if inconclusive.
Keep setup, correction, measurement and consumer verification in the same
start whenever feasible. No separate preparation or audit milestone is needed.

When a hypothesis requires original runtime evidence and a supported automated
route exists, use that acquisition path and retain its fixture before claiming
native/port parity. A static or port result alone is not parity. If no supported
route exists, record the behavior as unobserved rather than inventing a scenario.
The Kotar route is one supported method, not universal dialogue automation.

## Iteration close

Verify the changed surface, preserve evidence, clean verified owned runtime and
instrumentation, and update factual STATE/NEXT. For any full game copy created for
the check, list it first with `automation.disposable.prune_reproducible_game_files`
(dry run), then pass explicit `accounted` entries with `finished: True` for that
check and only then apply; unaccounted or active copies stay. Keep reports, logs,
screenshots, manifests, saves, unique fixtures and modified resources, and record
the copy source/digests. Append exactly one compact report:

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
STATE/NEXT on the next native prompt and begin the next iteration without
another user command. Each response covers one iteration or one pending
review/recovery/reporting handoff per docs/OMP_AUTONOMOUS.md. Do not stop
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

The bridge supplies role-specific workflow ranges resolved from the current
headings. Use these for the required read and follow applicable references.
Read additional sections for the decision at hand. Avoid reloading unchanged
sections via multiple tools. The receipt's optional `session_tokens` sums
reported assistant usage from session messages only. Missing counters are
unknown. Cache reads, input and output are separate, not a billing estimate.

Project definitions: `.omp/agents/re-strategist.md` (`model: "@slow"`) and
`.omp/agents/re-results-reporter.md` (`model: "@task"`). The existing specialist
bridge invokes these OMP roles directly using the operator's settings.
The bridge reads the configured role afresh for each launch, records its route
and verifies the role argument, definition identity,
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

One interval review includes the decision and all strategist-owned transition
work. Assign the reviewer both branches up front: either prepare the in-cycle
revision or close and prepare the successor. Include prior receipt paths,
current counts, remaining starts and the authorized scope. Require a ready
receipt last. Do not routinely split the verdict and preparation across two
sessions. On interruption, verify existing artifacts and resume only the missing
work under the recovery rules. The primary still verifies and applies the
receipt, and the reporter still runs separately after a genuine close.

For strategic review, supply a short decision question, the acceptance criteria,
changed paths with relevant ranges, a result table or manifest path, and the
strongest unresolved risk. Keep raw logs on disk. Include any topic-specific
skill by its exact `skill://name` in the assignment. The bridge limits discovery
for the strategist to review skills plus these names. Use `--all-skills` for
an exceptional review requiring open-ended discovery. The reporter is unchanged.
Read mandatory sources once per revision, rechecking changes and discrepancies.
Verify decisive evidence independently even when the assignment gives a verdict.
Point the reviewer to the smallest raw input/output pair and the relevant
consumer. Check one decisive claim against those artifacts during this review.
If the evidence cannot distinguish the alternatives, narrow the claim and
identify the observation that would change the decision.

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
3. Reconcile current strategy, milestone status and completion criteria in the
   compact `AUTONOMOUS_RE_GLOBAL_PLAN.md`; prepend the full dated cycle entry to
   `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` (newest first), preserving existing
   historical bytes. Never regrow the active plan with full cycle history or make
   history a mandatory entry read. Write the next TASK_PLAN with N<=10 and
   refresh Russian USER_ACTIONS. For future ordinary intervals, including
   extensions, default to N = min(6, 10 minus all starts in this cycle).
   At zero remaining starts close the cycle. Shorten the interval for a
   specific risk and explain it in the plan. Preserve already approved N
   until a verified transition. Plan the working feature, relevant refusal
   and consumer acceptance together when they serve one outcome. Never delay
   early review after achieving it or append unrelated scope to fill N.
   The hard maximum remains 10. Bounded optimization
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
STATE/LOOP, experiments, new direction or further agents. Normally 60–120 Russian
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
and immutable source archives; use only the bounded editorial recovery below,
not another strategic review or an unrestricted reporter retry. Read the new plan and
slow handoff, update OMP iteration plan, and continue on the next permitted external
invocation. Setup must end without Iteration947 or `/loop`.

Every newly added `re-result` block (`cycle_result` and `bootstrap_status`) must
include `recorded_utc` in its opening JSON marker: UTC ISO 8601 with an explicit
UTC timezone. It records the default parent's system-clock sample taken immediately
before invoking the single OMP bridge dispatch for that result, not exact insertion
time or cycle finish. The reporter has no clock tool: parent supplies the value
before dispatch in the current assignment's structured `recorded_utc` field;
reporter uses it verbatim, not an immutable archive's timestamp placeholder.
Do not reject the value merely because it precedes bridge start or file editing.
If the assignment lacks a valid value for a new block, leave reporting pending;
never invent a timestamp or substitute cycle-close time. On retry, repair or
re-confirmation of an existing block, preserve its timestamp byte-for-byte; never
regenerate it. Historical blocks without the field remain valid and must not be
backfilled.

Reporter preservation guard: use explicit ranged reads and fresh hash-anchored gap
edits, never a whole-file overwrite of existing results. The reporter definition
withholds the ordinary `write` tool. This is a scoped tool restriction, not a
filesystem ACL. Bootstrap caught a clarification overwriting the prior block;
the pending marker was retained and a fresh reporter restored its own logged text
by appending after the unchanged clarification. Parent verifies the actual prefix
and complete unique marker before acknowledgement, not the agent's success claim.

### Bounded editorial recovery

Standing operator authorization permits at most TWO corrective reporter dispatches
per documented semantic findings set while the closed-cycle report is pending and
unacknowledged. This is editorial recovery, not RE, strategic review, cycle revision,
new reporting identity or permission to continue. It changes neither model/role
mappings nor acceptance criteria. The C042 one-time exception and its detailed
preservation rules remain historical and unchanged; do not recharge it implicitly.

1. Default records the findings set, cycle/block identity, explicit omitted or
   incorrect archive requirements and both allowed attempt slots in a durable
   project-local recovery record. Preserve the original full results/status
   preimages and hashes, metadata/timestamp, prior dispatch assignments,
   receipts/results and rejection reasons. Verify archive hashes. Do not erase or
   reinterpret earlier failures, including failures under exhausted exceptions.
2. Before each launch, verify no earlier reporter/corrector remains active and
   that a slot remains. Parent preserves and hashes the full current results
   preimage separately from the original, verifies all source hashes and binds the
   assignment to that exact current hash. Supply the preserved inputs and a durable
   parent verification record; full-file hashes and exact byte comparisons are
   parent-only checks, not reporter tool prerequisites. Reporter has only
   read/grep/glob/edit: it reads the candidate, sources, current body and preserved
   body using explicit ranges, checks textual/semantic consistency and uses a fresh
   edit anchor. It must stop on an observed mismatch or missing parent proof, but
   must not calculate full-file hashes with unavailable tools or attest parent-only
   byte checks. Supply a checklist mapping EVERY required_report_content item to
   explicit proposed coverage. Repeated omissions require changed preparation:
   a complete source-backed candidate body with item-to-sentence mapping, not the
   same compact request. The normal word guideline never overrides completeness.
3. Durably reserve the numbered attempt and assignment identity before launching
   the existing tools/omp_specialist_bridge.py with re-results-reporter / `@task`;
   bind the actual run ID, receipt/result and outcome afterward. Launch consumes
   the slot even if no edit occurs or receipt verification fails. Never duplicate
   an active or ambiguously completed dispatch, retry-spin, use default as reporter
   or reset the same findings set by renaming/rephrasing it.
4. Reporter uses fresh ranged reads and a hash-anchored replacement of ONLY the
   identified existing body from verified archived sources. For this bounded
   method, ordinary completed-entry/exact-prefix, reporter-authored-recovery-input
   and completed-duplicate no-op restrictions yield only within that body. Preserve
   opening metadata including recorded_utc, closing marker, every outside byte and
   exactly one complete cycle block. No append, whole-file write, historical
   rewrite, timestamp regeneration, acceptance promotion or unrelated changes.
5. After EACH attempt, default independently verifies all six bridge fields
   (role, definition identity, execution, actual usage, result and overall execution
   verification), readable nonempty result, archive hashes and semantic coverage
   of EVERY requirement. Compare exact prefix/suffix, metadata/timestamp and closing
   marker against the preserved preimage; parse unique complete markers. Record
   findings even when bridge execution succeeded. Only default may acknowledge via
   the existing reported command after every gate passes.
6. A remaining slot permits a second dispatch ONLY after a documented semantic-only
   rejection, verified completed/inactive prior execution, newly pinned current
   preimage and corrected assignment preparation. Technical/infrastructure or
   receipt-verification failure, uncertain activity, missing proof, preimage mismatch
   or exhaustion stops recovery with reporting pending and no successor RE.
   No automatic new findings set for the same unresolved omissions. Beyond the
   allowance requires a separately recorded operator exception, not another
   strategist review to renew the budget. Success resolves only the reporting gate;
   STOP/pause, ownership and continuation authorization still apply.

C060-specific additional authorization after two historical content rejections:
`runs/c060-report-recovery-v2/c060-report-repair-authorization.md`. It pins the
findings set and preimages without deleting or renewing the consumed v1 exception.
Operator clarification for its remaining slot 2:
`runs/c060-report-recovery-v3/c060-report-repair-authorization.md`. That authorization
supersedes only the contradictory v2 semantic-only/edited-candidate slot-2 gate:
slot 1's verified completed no-edit decline remains consumed, and slot 2 may proceed
after the documented parent preflight and changed preparation. It grants no third
slot, new findings set, technical-failure waiver or RE continuation. All semantic,
source, bridge, preservation and parent-only acknowledgement gates still apply.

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

## OMP continuation

`docs/OMP_AUTONOMOUS.md` documents OMP's existing `/loop`, the sole supported
continuation driver. OMP model-role mappings remain operator-owned.

Use the existing OMP specialist definitions and bridge:
`re-strategist` via `@slow`, `re-results-reporter` via `@task`. Never substitute
the primary/default agent or native subagents for these owners. The bridge verifies
the requested OMP role, definition identity, successful execution, actual child
usage and non-empty result. Observed provider/model metadata is provenance only.
Independently inspect
the receipt and result before applying a review or acknowledging reporting.
Missing proof keeps the shared gate pending. Diagnostic checks do not start RE,
request reviews, acknowledge reporting or append results.

At each iteration boundary, apply shared STATE/NEXT, begin/finish, accounting,
review, reporting, ownership and STOP rules before continuing. `review_due` and
`cycle_hard_max_reached` are strategist decision points—extend, revise or
close-and-reselect—not stops or reasons to request new user permission. The native
driver does not perform these lifecycle checks. A STOP, explicit soft pause,
unresolved gate, user-only prerequisite or bounded unrecoverable infrastructure
failure pauses continuation and preserves pending state without retry spin. Only
the operator clears STOP. No ownership recovery resumes work automatically.

The helper accounts for RE starts but never starts a primary or dispatches
specialists. No automatic RE trigger, filesystem lock, hook-level ownership
enforcement or replacement orchestration framework is introduced. Do not load
retired project-specific loop/retry plugins, commands or headless RE runners from
`archive/opencode-v2-custom/`. Never run concurrent primaries.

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
