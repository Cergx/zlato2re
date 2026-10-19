---
description: One explicitly authorized RE milestone using the existing durable lifecycle
agent: Sisyphus - ultraworker
---

Read AGENTS.md, docs/OPENCODE_AUTONOMOUS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md.
Read factual AUTONOMOUS_RE_STATE.md, active AUTONOMOUS_RE_TASK_PLAN.md,
AUTONOMOUS_RE_REPORTS.md and reviews/workflow-status.json. Do not read the historical
corpus. Check for runs/opencode-control/STOP first; if present, invoke native
skill(name="stop-continuation"), report the operator pause and STOP without clearing
the marker. Resolve machine paths through automation.host_paths.

Run python tools/re_workflow.py status. Reconcile unfinished/pending work and due or
early review conditions before substantive RE. Use the existing Sol/Luna specialist
transport and independently verified receipts from the guide, never a DeepSeek
substitute or paid API. Preserve cycle IDs, spent starts, failed attempts and evidence.

Expected iteration argument: $ARGUMENTS
If supplied, require an integer equal to status.next_iteration before durable begin.
On mismatch STOP without starting; do not force or relabel an iteration.

Official OmO todo-continuation may resume this invocation's unfinished work, not
another RE iteration. Use a fresh session for this command, not an unrelated latest
session. Read the active cycle/N from the authoritative plan/status, not a copied
constant. After the Nth counted start, finish/report that iteration and invoke
the real Sol review before any further substantive start.
The reviewer decides closure/continuation without erasing starts; if it genuinely
closes/archives the cycle and activates a successor, run the real Luna reporter once.
Do not manufacture closure or extend N yourself; retain pending work if a specialist fails.

Create only a current-invocation execution todo. Follow the single live Current NEXT;
record the durable start before substantive work. Perform ONE meaningful milestone
within the active plan, supported integration and actual consumer verification.
Preserve safety gates; change method after equivalent failures without inventing
semantics. Stop for genuine safety/authorization boundaries. Never start another
iteration to satisfy a todo reminder.

Verify, preserve evidence, clean up owned processes/instrumentation, append exactly
one idempotent report, update factual STATE and its single Current NEXT, complete
current todos and commit only coherent owned changes. Preserve unrelated work.
Dispatch required review/reporting with archive-before-reset and recovery intact.
After all required current-invocation review/reporting and cleanup, complete all
current todos and invoke the official `skill` tool with `name: "stop-continuation"`.
Then return one final result and STOP. This cancels OmO continuation timers and
sets the session stop guard. No goal, start-work, custom loop, next RE invocation,
future-iteration todo, or automatic removal of the operator STOP marker.
