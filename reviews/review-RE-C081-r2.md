# RE-C081 r2 — finish the joined consumer proof, not another test-only interval

## Verdict and accounting

**Decision: `revise_approach`, same RE-C081 outcome, r3/G3/N3, review baseline1358, next1359, review by1361 or earlier on achieved outcome. Acceptance remains unmet; the cycle remains open.** Preserve original baseline1354 and all four canonical starts/reports1355–1358, each COMPLETED. No successor cycle, REPORTS reset, activation or closed-cycle reporter.

The factual population is four unique C081 start markers and four matching final reports, with no unfinished/failed/interrupted/research-only IDs: **4/10 cycle consumed; r2 used2/3 interval starts1357–1358**. Iteration1359 has not started. The pending reason again calls a future review-by bound an interval boundary: at Iteration1358, N3 from review baseline1356 is not exhausted. Neither achieved acceptance nor a materially invalidated product route is established. Resolve this already-pending review once; do not manufacture another start or redispatch a review for these inputs. Future local harness repairs belong to default and do not independently require review.

A method correction is warranted: two additional tests improved coverage, but the r1 review's retained ordinary-process/semantic-envelope requirements still have no supplied execution artifacts. Keep the useful implementation and regression results. Spend the next interval on one joined actual-consumer envelope rather than on a succession of separately counted string assertions. N3 is a finite maximum, not three mandatory tasks; the cycle's hard maximum10 remains unchanged.

## Independent inspection and real behavior

Explicitly read AGENTS.md and the cycle workflow, assignment, STATE/sole NEXT, LOOP, active TASK_PLAN/REPORTS/status, relevant GLOBAL_PLAN/USER_ACTIONS, r1 review, evidence1357/1358 and their retained reports, terminal readout/dispatch, carried-weight producer and packaged-weight resolver, relevant test helpers/new regressions and README sections, and the supplied prior C079 acceptance/finalizer records. Read-only `python -B tools/re_workflow.py status` returned `review_pending`, reporting null. Offline AST/marker inspection confirmed45 test methods and the four paired start/report markers above. Parent-recorded44/44 and45/45 passes were not rerun. No tests, builds, game/debugger/Tk/input, RE experiment, delegation, staging or commit was performed.

### Supported implementation

`replay/kotar_terminal.py409–446` prints the current owner, money, raw item rows and guarded names, then calls the existing `inventory.carried_weight(current, self.items)`. Ordinary `inspect` at660–662 calls this readout and Journal. `replay/inventory.py47–80` resolves each owned record and sums packaged raw units times amount; resolution failure does not silently omit a record. The handled aggregate failure prints explicit unknown; successful output states maximum unsupported. `item_catalog.resolve_item_weight` reads the real item member, checks supported member identity and parses its weight field. This review adds no native/binary claim and does not establish the consumed numerical inputs independently.

The feature remains a bounded calculated CAPTURED/ADMITTED/PORT_ONLY terminal readout. It is not native inventory UI/capacity parity, generic actor admission, equipment/encumbrance consequences, natural dialogue, native save/world restore or a complete playable game. Parked C039/C040, C079 and C080 acceptance is unchanged.

### What1357 actually proves

`test_ordinary_inspect_fault_recovers_with_file_kept` at1979–2025 now enters unchanged `session.run(stdin=StringIO('inspect\ninspect\n'))`, unlike1356's direct `_print_owner` arm. It constructs/earns/saves the session in the test process, injects one `inventory.carried_weight` ConnectionError, restores the exact callable inside the injected function before raising, and asserts restoration identity and one injection hit. Assertions require one unknown line, one0.1kg line, two bracelet raw/name rows and end-of-run checkpoint bytes equal to the pre-run file.

This is useful ordinary-dispatch regression coverage. It is **not** a separately launched ordinary consumer child; setup still calls `_choose` and `_save_checkpoint` directly. It records neither the full live supported snapshot nor literal checkpoint equality immediately after the failed command and again after retry. End-of-run file equality does not prove the report/comment's stronger “throughout” preservation description. In particular it does not observe owner/script/quest/diary/clock/delivery/page/phase/admission/resource invariants at those two boundaries. The assignment's claimed full-state gate is therefore still open. Preserve the report; add an explicit factual qualification under default ownership rather than rewriting history.

### What1358 actually proves

`test_weight_inspections_preserve_bytes_and_reader_joins` at2026–2056 launches a real writer and a distinct fresh `--resume-checkpoint` child through `_run_terminal`. The writer uses ordinary inspect/earn/repeat/save/quit commands; the fresh reader runs three ordinary inspections and quits. Assertions require both exits0/empty stderr, three0.1kg lines, three bracelet named raw rows, three item1019 count1 lines and checkpoint equality before/after the reader process.

This supports fresh-process output and endpoint good-file preservation. It does **not** independently join command-local totals to live rows/amounts and the consumed packaged weight units; it matches fixed output strings. It does not compare full before/after live state at each inspect, inspect-by-inspect file bytes, reader Journal to the literal writer document, or independent pre/post consumed-input pins. The temporary test directory/streams are not retained as a consumer envelope. Keep it as useful regression, not completed semantic acceptance.

### Guarded loader and retained-envelope limits

The corrected `test_guarded_items_pak_refuses_weight_route_then_restore` at1915–1978 asserts the exact normalized missing copied path, not just the basename. It exercises actual CLI startup refusal, byte-hash restoration at the same path and a fresh ordinary weight route. This repairs the r1 exact-path assertion gap. It still uses temporary artifacts, without the retained raw-command/state/pin envelope required by the active plan. No resolver replacement or private-cache reset appears in that test.

Both supplied current run directories, `runs/iteration1357-c081-weight-loop/` and `runs/iteration1358-c081-weight-preserve/`, contain only `iteration-report.md`. Their evidence files explicitly leave the envelope and full-suite rerun open. No joined raw-process acceptance record, passive per-command observations, literal checkpoint boundary artifacts, finite final-revision pin set or independent semantic finalization is supplied there.

The prior `runs/iteration1343-c079-named-envelope/acceptance.json` records seven children, runner PID22240 and equal pre/post pins; `finalizer.json` records separate PID10584 and59 passing verdicts. Those verdicts cover schema, records, exits, hashes, sidecars, supervisor and pin checks. They do not provide the required C081 raw-unit/amount/output and per-inspect preservation recomputation. Its terminal pin is `5cd81802…f9b5b2`, whereas the current terminal is `e2c32b3f…4f0b53`; it is also explicitly a C079 record. Reuse its process/observation structure, not its historical verdict or unchanged structural finalizer as C081 acceptance. C079 remains parked.

The README's Kotar overview/checkpoint sections describe names, read-only state and continuity but still do not document this terminal's aggregate/unknown/unsupported-maximum contract. Its hash is unchanged from r1. Documentation and parent full-suite verification remain work, not demonstrated results.

Operational proxy: **two further completed starts, two added regression methods, no product change and no retained joined envelope in either named current run directory**. The repeated bottleneck is verification fragmentation/premature review dispatch, not lack of a native subsystem or user action. Performance/time/cost optimization is **UNMEASURED**.

## Revised approach — original acceptance unchanged

Produce one gate → ordinary command → independent observation map before execution. Reuse the existing Python terminal, configured admission, carried-weight/item resolver, checkpoint codec and passive observer/supervisor pattern. No new generic framework, parser/cache, CLI, checkpoint schema, restart/load campaign or native capacity research is required.

1. **Positive writer and fresh reader.** On the final revision, run configured real stdin/stdout children. Inspect money-only; earn through offered rows; inspect earned owner; complete retained repeat; inspect; explicitly save; resume in a distinct fresh reader and inspect. Capture each command's raw output and passive live rows/amounts, full relevant state and real packaged weight-source records/units. Independently recompute `sum(raw_units * amount) / 10`, joining zero money contribution and single-bracelet contribution rather than trusting output constants. Join writer document and reader owner/Journal/represented calendar; account for documented process-local tick rebasing. Compare full supported state and existing checkpoint bytes around every inspection. Before a first explicit save, assert absence rather than inventing a good file.
2. **Aggregate fault in a real ordinary-loop child.** After ordinary earning and explicit save, disconnect only the aggregate call edge once; feed `inspect` through unchanged run()/dispatch. Passively record immediate before/after full supported snapshots and literal good-file bytes, raw rows retained, numeric total withheld and unknown shown. Restore the exact callable and retry the identical ordinary inspect in the SAME child; prove source-derived total and state/file preservation again. Do not replace run(), dispatch, resolver or the aggregate implementation to manufacture observations.
3. **Joined real-file refusal and semantic finalization.** Using guarded project-owned copies, retain argv/configuration/environment/PID/exits/raw streams for real missing-items.pak startup refusal with exact path. Restore identical bytes at the same path and run a fresh ordinary weight route. Do not assume removal invalidates an already-retained Pak object. Pin the finite consumed product/observer/configuration/resources before first/after last child. Retain actual supervisor/runner/finalizer exits. Extend finalization only as needed to read raw commands, passive snapshots, source-unit records and literal checkpoint artifacts and independently recompute the numerical and preservation joins, not merely accept runner booleans/hashes. Update the operator documentation; parent runs relevant checks after owners finish.

These dependencies may be completed together. Another test-only microstart is not the intended outcome; no extra test quota, child count or full native subsystem is required. Default may repair local observer/query issues without returning for review. Review on achieved original acceptance or genuine material-route/safety criteria, otherwise by1361.

## Ownership and mechanical materialization

This assignment writes **ONLY `reviews/review-RE-C081-r2.md`**. It changes no plan, STATE, REPORTS/status, archive, receipt, implementation, evidence or RESULTS_RU. No receipt or reporter input is created here. The parent verifies the actual bridge role/definition/success/usage/result; this document's role label does not establish routing.

Observed SHA-256 inputs for owning-strategist materialization:

| Input | SHA-256 |
|---|---|
| active TASK_PLAN r2 | `c7120bbe0cc36b207ffe1eda877077a7ffe1652a7f2bf055e7d0861286f4547c` |
| active REPORTS | `28cae0989ffdb76401d7aada9ffef87db789ce4bd1a0f0ee1ef9abd5483c6252` |
| `replay/kotar_terminal.py` | `e2c32b3f0eeab004035f4403f04477a5075af7f76bdfc7580f87c5a1e24f0b53` |
| `tests/test_kotar_terminal_checkpoint.py` | `51f3967cde1ec44427695df3d44bd7301a8d399446106db341f3177d84e3a1f3` |
| `replay/README.md` | `3ad4dfdb601f348287751f67dc01d0b3601ae4878b9be7363035159815adf22f` |
| evidence1357 | `f5153f08429169016d476b90915cde5267cb70aca124bf9d01346124ec7cd12f` |
| evidence1358 | `c66587cfaa9f890e7296c5ce7d5900b0ac242f26ffdcd32d85fc38921e63d362` |

A designated owning strategist must materialize this decision without re-reviewing these inputs: archive verbatim r2 plan and pre-revision reports/hash plus recovery record; write a cycle-open revision disposition preserving all four starts/bodies and actual2/3 r2 consumption; write same-outcome r3/G3/N3 with review baseline1358/next1359/by1361. Update GLOBAL_PLAN and short Russian USER_ACTIONS to remove stale r1/zero-start/await-C080-reporting instructions. REPORTS metadata/header may advance, but no canonical start/body is reset or rewritten. Preserve earlier immutable archives. Verify preservation/hashes, then write ready in-cycle revision receipt LAST at `reviews/transitions/RE-C081-r2-to-r3.json`. Parent verifies bridge and `verify-revision`, aligns factual STATE/ONE NEXT, then applies `revise`; no closed-cycle activation/reporting.

Recommended STATE alignment: keep Iteration1358 and lesson count135/high-water136. Replace the stale2/10 and0/3 NEXT accounting and obsolete C077/C075 successor fragments with one precise NEXT: verify/materialize/apply C081r2→r3, original baseline1354/review1358, preserved4/10, new interval0/3, next1359/by1361, joined ordinary-process source-weight/preservation/refusal envelope. State that1357 adds run()/stdin dispatch regression with end-of-run file equality, not full immediate live-state proof;1358 adds distinct-reader output/end-file regression, not independent semantic joins. Do not claim revision application already occurred.

No user-only blocker, desktop gate or new permission. **Сейчас помощь пользователя не требуется.** UA-C023-ATTACH stays optional/dormant; UA-OMO-VERSION fulfilled. STOP/pause/mode/single-primary, selected native driver, specialist routes and immutable-input protections are unchanged; only the operator clears STOP. Whole project incomplete.

## Executable decision

```json
{
  "cycle_id": "RE-C081",
  "reviewed_revision": 2,
  "decision": "revise_approach",
  "acceptance_met": false,
  "project_complete": false,
  "closed_cycle": null,
  "cycle_closed": false,
  "cycle_remains_open": true,
  "baseline_iteration": 1354,
  "previous_review_baseline": 1356,
  "previous_review_budget": 3,
  "previous_interval_consumed": 2,
  "counted_iterations": 4,
  "preserved_iterations": [1355, 1356, 1357, 1358],
  "preserved_outcomes": {
    "1355": "completed",
    "1356": "completed",
    "1357": "completed",
    "1358": "completed"
  },
  "unfinished_iterations": [],
  "failed_iterations": [],
  "interrupted_iterations": [],
  "research_only_iterations": [],
  "cycle_hard_max": 10,
  "next_cycle": "RE-C081",
  "next_revision": 3,
  "type": "Read-only carried-weight total from the live earned owner in the existing Kotar terminal",
  "global_milestone": "G3",
  "review_baseline": 1358,
  "review_budget": 3,
  "N": 3,
  "next_iteration": 1359,
  "review_by_iteration": 1361,
  "review_path": "reviews/review-RE-C081-r2.md",
  "revision_receipt_path": "reviews/transitions/RE-C081-r2-to-r3.json",
  "archive_plan_path": "reviews/archive/RE-C081/task-plan-r2.md",
  "archive_reports_path": "reviews/archive/RE-C081/iteration-reports-through-r2.md",
  "disposition_path": "reviews/archive/RE-C081/revision2-closure.json",
  "materialization_required": true,
  "reset_reports": false,
  "reporter_required": false,
  "reporter_input_path": null,
  "user_only_blocker": null
}
```
