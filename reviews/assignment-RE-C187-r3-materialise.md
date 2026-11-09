# Assignment — RE-C187 r2 → r3 materialisation (the decision is already made)

You are `re-strategist` for zlato2re. Read `AGENTS.md` and `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` in full
first. This dispatch **does not re-decide** the review and **does not start RE work**.

## The decision that already exists

`reviews/review-RE-C187-r2.md` (13 926 bytes) is complete: **`revise_approach`**, `acceptance_met:false`,
`project_complete:false`, preserve the six completed starts 1875–1880, cycle 6/10, spent interval 1878–1880, and
select **r3 / G3 / N3** with review baseline **1880**, next iteration **1881**, review after **1883**. Its
independent audit is `reviews/audit-RE-C187-r2.json`. Read both; do not redo the review, do not overwrite either
file, and do not re-examine the product evidence beyond what materialisation needs.

That review states plainly that its dispatch was decision-only because its assignment forbade plan edits, so the
**ready revision receipt is missing** and must now be produced ("Ready revision receipt: none (materialisation
pending)").

## What you must produce (this is the whole job)

1. `reviews/archive/RE-C187/task-plan-r2.md` — archive the current active task plan as it stands now.
2. Update `AUTONOMOUS_RE_TASK_PLAN.md` to the r3 plan: goal unchanged, budget `N=3`, baseline 1874, review
   baseline 1880, next 1881, review after 1883, and the r3 items that finish the review's finding 1 — the
   **original detail-recovery/lifecycle consumer contract**: an ordinary route with the live detail fault, the
   **identical `item 0 532` retry**, and the lifecycle `restart` → unavailable — plus finding 2's independent
   reader resource join. Keep every previous lesson and every unspent remainder honest; do not renumber or drop a
   consumed start.
3. Update `AUTONOMOUS_RE_GLOBAL_PLAN.md` only as the workflow requires for a same-cycle revision (no cycle change,
   no success claim).
4. Write `reviews/transitions/RE-C187-r2-to-r3.json` as a **ready** revision receipt for
   `verify-revision`/`revise`, following the shape of `reviews/transitions/RE-C187-r1-to-r2.json`:
   `schema 1`, `status: ready`, `kind: in_cycle_plan_revision`, `transition_id: RE-C187-r2-to-r3`,
   `cycle_id`/`next_cycle: RE-C187`, `decision: revise_approach`, `cycle_remains_open: true`,
   `cycle_closed: false`, `acceptance_met: false`, `project_complete: false`, `current_revision: 2`,
   `next_revision: 3`, `baseline_iteration: 1874`, `old_review_baseline: 1877`, `review_baseline: 1880`,
   `review_budget: 3`, `old_review_budget: 3`, `cycle_hard_max: 10`, `preserved_iterations: [1875,1876,1877,1878,
   1879,1880]`, `cycle_started_iterations: 6`, `remaining_ceiling_starts: 4`, `next_iteration: 1881`,
   `review_after_iteration: 1883`, and the review/audit/archive paths **with their real sha256 values**.
5. Write the pre-revision recovery copy `reviews/transitions/RE-C187-r2-to-r3.pre-revision.json` and, if the
   revision r1→r2 receipt has a preservation record, the matching preservation file for r2→r3.
6. Leave `AUTONOMOUS_RE_STATE.md`, `AUTONOMOUS_RE_REPORTS.md`, `RESULTS_RU`, `reviews/workflow-status.json` and
   every `replay/` file untouched — default owns them and applies your receipt.

## Rules

- Everything you write stays inside this checkout; no game, no runtime, no tests, no desktop.
- Do not claim the dispatcher was universally unavailable; if you mention infrastructure, use the recorded facts
  (`runs/opencode-migration/re-strategist-review-blocker.json`).
- Verify your receipt with `python tools/re_workflow.py verify-revision --receipt <path>` if that command exists
  and is read-only; report its output. Do not run `revise` or `activate` — default applies them.
- End with one short paragraph listing the files you wrote and the verification you ran.
