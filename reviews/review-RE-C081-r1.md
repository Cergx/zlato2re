# RE-C081 r1 — retain the readout; revise consumer verification in the same cycle

## Verdict and accounting

**Decision: `revise_approach`, RE-C081 r2/G3/N3, review baseline1356, first1357, review by1359 or earlier on achieved outcome.** The carried-total readout is implemented; original intended-consumer acceptance is **not met**. Keep the same outcome, cycle ID, original baseline1354 and both completed milestone reports. No cycle close, successor cycle, REPORTS reset or reporter.

Canonical REPORTS contains exactly two unique starts1355/1356, both reported COMPLETED, no unfinished/failed/interrupted/research-only IDs. Actual r1 consumption is **2/3 interval, 2/10 cycle**, not an exhausted interval. No1357 start exists. The pending reason's “interval boundary at1357” is premature at factual Iteration1356; neither an achieved outcome nor a materially invalidated product route is demonstrated. Resolve this already-pending review once through the revision protocol; do not fabricate a third start, call the cycle complete, or redispatch review for these same inputs. Future local harness/dependency repairs remain within default's execution authority.

The method correction is to finish the existing ordinary-command contract in one joined consumer envelope, rather than treating direct private-method regressions as completed consumer gates. Three further starts are a finite maximum, not a quota or prescribed one-gate-per-iteration split. Both consumed starts remain counted; hard maximum10 unchanged.

## Independent inspection and present behavior

Explicitly read AGENTS.md and the cycle workflow, assignment, STATE/sole NEXT, LOOP, active TASK_PLAN/REPORTS/status, relevant GLOBAL_PLAN/USER_ACTIONS, preceding C080r4 review, evidence1355/1356, both retained iteration reports, terminal startup/inspection/dispatch, carried-weight producer, subprocess helpers and new regressions, and relevant README sections. Read-only `python -B tools/re_workflow.py status` returned `review_pending`, reporting null. Offline AST inspection counted43 test methods in `tests/test_kotar_terminal_checkpoint.py`; marker parsing confirmed starts/reports1355/1356. The supplied43/43 pass and CLI smoke are recorded parent evidence, not reviewer reruns. No tests, builds, game/debugger/Tk/input, RE experiment, delegation, staging or commit were performed here.

Observed input SHA-256:

| Input | SHA-256 |
|---|---|
| active TASK_PLAN r1 | `b8949fcb29369a4aaa44b2301b77548c96cd92a6d20a65813103d5d555ed11bc` |
| active REPORTS | `222232b826e372b10d86bdee56d892d5e31f8f9710a3b07868174d6ea169c0cb` |
| `replay/kotar_terminal.py` | `e2c32b3f0eeab004035f4403f04477a5075af7f76bdfc7580f87c5a1e24f0b53` |
| `tests/test_kotar_terminal_checkpoint.py` | `83669fea76387046087e7722361bbd37aa158c57a2cb2288a0ce56c6ce24d800` |
| `replay/README.md` | `3ad4dfdb601f348287751f67dc01d0b3601ae4878b9be7363035159815adf22f` |
| evidence1355 | `7c044ad30e9bc4df4652dc8da019006309a6cafedf7c46d26bfa34c58f533127` |
| evidence1356 | `34b6e50532328262fe99319c3c0be156f66db0fe5f718fa45008f7be449174bf` |

### Useful implemented behavior

`replay/kotar_terminal.py409–446` retains owner identity, money, raw kind/reference/amount rows and guarded names, then calls the existing `inventory.carried_weight(current, self.items)`. Ordinary `inspect` at660–662 calls this readout and the existing Journal. The producer at `replay/inventory.py47–80` resolves every owned record and sums raw units times amount; an unresolved weight raises rather than silently dropping that record. The terminal prints numeric kg with an unsupported maximum on success, or explicit unknown for the handled source/type failures. The money-only zero and one-bracelet total are distinct from unknown. This review adds no new native/binary claim.

`test_inspect_shows_carried_total_from_live_rows` at1850–1871 uses `_run_terminal`, which launches the real module with stdin/stdout. It inspects fresh, earns via three ordinary row selections, inspects, completes retained repeat, inspects, saves and quits. Assertions require exit0/empty stderr, one0.0kg output, two0.1kg outputs, no unknown text and a closed_repeat checkpoint. This is useful ordinary-process regression coverage, not merely a private-method exercise.

### Recovery evidence is narrower than the reported gate

`test_carried_weight_fault_withholds_then_retries` at1872–1914 constructs a session in the test process, earns by three direct `_choose` calls, injects one `inventory.carried_weight` ConnectionError, and calls `_print_owner` directly twice. The exact callable is restored, the unknown marker and bracelet raw row are asserted, and the bracelet count remains1 before the retry produces0.1kg. **It never enters `run()`, dispatches ordinary `inspect`, or creates an existing good checkpoint.** It checks one inventory count, not full supported live-state equality or checkpoint-byte preservation. The report's “same loop” and test comment's “ordinary inspect” are therefore unsupported descriptions of this regression. Keep the milestone/report immutable; default must append an explicit factual correction rather than rewrite history. Same-child ordinary-command recovery remains OPEN.

`test_guarded_items_pak_refuses_weight_route_then_restore` at1915–1976 does use actual CLI children with a project-owned input copy and environment redirect. It removes only copied items.pak, requires exit2/empty stdout and refusal text, restores from source in finally, compares restored SHA-256, then launches a fresh child that prints0.0kg and0.1kg. No resolver replacement/private-cache reset appears in this test. This supports a real-file startup-refusal/restored-route regression. Its assertion checks the basename `items.pak`, **not the exact missing path** claimed in the report; retained raw stderr is needed for that stronger acceptance claim. The temporary directory and captured streams are not retained by this test.

### Acceptance still open

The named1355 and1356 run directories each contain only `iteration-report.md`; no joined raw-process envelope is supplied there. Evidence1355/1356 is compact claim/verification text, not command-local observations, literal checkpoint boundaries, process/PID records or semantic finalization.

The new positive regression counts output strings rather than independently joining each inspect to live rows/amounts and consumed packaged raw units. It does not check inspection-state equality, good-file preservation or a distinct weight-aware fresh reader. The older `test_named_overview_survives_repeat_and_fresh_reader` at1977–2010 checks names and item counts across a fresh reader, not the weight total/producer join. Reuse that route; do not retroactively upgrade it.

Finite consumed product/observer/configuration/resource pins, independent raw-record semantic finalization and the supervised runner/finalizer envelope remain OPEN. The relevant README operator sections do not yet describe this terminal aggregate/unknown contract; its hash is unchanged from C080r4. The parent-recorded full-suite rerun is also explicitly open in evidence1356. Passing43 tests is not acceptance and does not prove those missing gates.

All current behavior is bounded calculated CAPTURED/ADMITTED/PORT_ONLY terminal behavior, not native capacity/UI parity, natural actor admission, generic inventory/equipment, combat/trade/travel or end-to-end game completion. C039/C040, C079 and C080 parked acceptance stays parked. Operational proxy: **two starts, three added regressions, one direct-method fault arm, no retained joined envelope in the named run directories**. The demonstrated bottleneck is command-local observation/verification and premature review dispatch, not a missing native subsystem or user input. Performance/time/cost optimization is **UNMEASURED**.

## Revised execution — original acceptance unchanged

Finish one coherent gate→ordinary-command→independent-observation map before execution. Use existing Python terminal, observer patterns, current owner, carried-weight producer, resolver, configured source admission and checkpoint codec; no new generic framework, parser/cache, CLI or checkpoint schema. Do not reopen restart/load or native capacity work.

1. **Positive writer/fresh-reader join.** On the final revision, actual configured stdin/stdout writer inspects money-only, earns through offered rows, inspects one bracelet, completes retained repeat, inspects without accumulation and explicitly saves. A distinct supported fresh reader resumes and inspects. Retain command-local output and passive before/after live rows/amounts, source-derived raw units and relevant supported state. Recompute each total from consumed packaged units times those observed amounts, including money's supported zero. Join writer/checkpoint/reader represented inventory and Journal, with no accumulation. Account for documented process-local clock rebasing rather than requiring identical monotonic internals across PIDs. Every inspect is read-only; retain literal existing checkpoint bytes and prove preservation, not only a digest or output count.
2. **Actual ordinary-loop aggregate fault.** In an earned child with a good checkpoint, disconnect only the real aggregate call edge once. Feed ordinary `inspect` through unchanged run()/dispatch. Observe unknown with raw rows retained and numeric aggregate withheld; compare the full supported live snapshot and literal good-file bytes immediately before/after. Restore the exact callable and retry identical `inspect` in the same child, observing the source-derived total and unchanged state/file. A passive boundary observer may record state; it must not replace dispatch or manufacture the result. Keep the direct-method regression as intermediate coverage, not acceptance.
3. **Joined required-input refusal/restoration and finalization.** On owned project copies exercise the real configured items.pak loader refusal, retain actual argv/environment/PID/exits/raw streams and exact missing-path stderr, restore byte-exactly at the same path and run a fresh ordinary weight route under the same configuration. Do not invalidate a retained Pak object by assumption, replace the resolver or reset caches. Pin the finite consumed product/observer/configuration/resources before the first and after the last child on the final revision. Retain a supervised runner/finalizer envelope with actual process exits. Independent finalization must read raw command outputs, live observations, packaged-unit records and literal checkpoint artifacts to recompute positive/read-only/fault/refusal/restoration joins; runner booleans, sidecar existence and matching pins alone are insufficient. Document the terminal readout and limits in the existing README. Parent runs relevant checks and consumer verification after owner work.

Default may complete these dependencies together, repair local harness errors and follow in-plan inputs without another review. Review on achieved outcome or the normal material-route/safety criteria, otherwise no later than the new finite interval bound. No check count or child-process quota substitutes for the gates above.

## Ownership, materialization and factual handoff

This assignment writes **ONLY `reviews/review-RE-C081-r1.md`**. No plans, STATE, REPORTS, status, archives, receipts, product, evidence or RESULTS_RU were changed. No receipt/reporter input is created here. Parent verifies actual bridge role/definition/success/usage/nonempty result; this review's label is not proof of routing.

A designated owning strategist must materialize this decision without re-reviewing the same state:

- Archive verbatim r1 TASK_PLAN and pre-revision REPORTS with the hashes above, plus a pre-revision recovery record, before replacement. Write a revision disposition recording r1 superseded, cycle_closed:false, original baseline1354, actual interval2/3, starts1355/1356 both completed, cycle2/10 and the premature-boundary/fault-claim corrections. Preserve both canonical starts/bodies and any existing immutable archives.
- Write r2/G3/N3 for the SAME carried-weight outcome, original baseline1354/review baseline1356, first1357/by1359, all acceptance gates retained. Align GLOBAL_PLAN and short Russian USER_ACTIONS. Update REPORTS metadata/header only; do not reset or rewrite either start/report. LOOP and role/driver mappings need no change.
- Verify archive/current hashes, preservation and accounting, then write ready **in-cycle revision** receipt LAST at `reviews/transitions/RE-C081-r1-to-r2.json`, closed_cycle:null/cycle_remains_open:true. No genuine-cycle closure, activation or reporter inputs. Parent verifies bridge and `verify-revision`, aligns factual STATE/ONE NEXT, then applies `revise`; pending review remains until verified application.

Recommended default STATE alignment: retain **Iteration1356**, lesson count135/high-water136. Replace stale zero-accounting and obsolete C077/C075 successor fragments in the sole NEXT with: materialize/verify/apply C081r1→r2, G3/N3, original baseline1354/review1356, preserved2/10, new interval0/3, next1357/by1359; finish positive/fresh-reader, actual ordinary-loop fault and joined semantic envelope. Record carried readout and guarded real-loader regression as useful, but qualify1356 fault as direct-method coverage, exact-path assertion as basename-only, and original acceptance as open. Append factual report/evidence corrections under default ownership; do not rewrite the original reports. Do not claim revision application already occurred.

No user-only prerequisite, desktop gate or new permission. **Сейчас помощь пользователя не требуется.** UA-C023-ATTACH remains optional/dormant; UA-OMO-VERSION fulfilled. STOP/pause/mode/single-primary, selected native driver, specialist routes and immutable-input protections remain unchanged; only the operator clears STOP. Whole project incomplete.

## Executable decision

```json
{
  "cycle_id": "RE-C081",
  "reviewed_revision": 1,
  "decision": "revise_approach",
  "acceptance_met": false,
  "project_complete": false,
  "closed_cycle": null,
  "cycle_closed": false,
  "cycle_remains_open": true,
  "baseline_iteration": 1354,
  "previous_review_baseline": 1354,
  "previous_review_budget": 3,
  "previous_interval_consumed": 2,
  "counted_iterations": 2,
  "preserved_iterations": [1355, 1356],
  "preserved_outcomes": {"1355": "completed", "1356": "completed"},
  "unfinished_iterations": [],
  "failed_iterations": [],
  "interrupted_iterations": [],
  "research_only_iterations": [],
  "cycle_hard_max": 10,
  "next_cycle": "RE-C081",
  "next_revision": 2,
  "type": "Read-only carried-weight total from the live earned owner in the existing Kotar terminal",
  "global_milestone": "G3",
  "review_baseline": 1356,
  "review_budget": 3,
  "N": 3,
  "next_iteration": 1357,
  "review_by_iteration": 1359,
  "review_path": "reviews/review-RE-C081-r1.md",
  "revision_receipt_path": "reviews/transitions/RE-C081-r1-to-r2.json",
  "archive_plan_path": "reviews/archive/RE-C081/task-plan-r1.md",
  "archive_reports_path": "reviews/archive/RE-C081/iteration-reports-through-r1.md",
  "disposition_path": "reviews/archive/RE-C081/revision1-closure.json",
  "materialization_required": true,
  "reset_reports": false,
  "reporter_required": false,
  "reporter_input_path": null,
  "user_only_blocker": null
}
```
