# RE-C078 r2 review — keep the outcome, repair the incomplete acceptance joins

## Verdict and accounting

**revise_approach; cycle_closed:false; acceptance_met:false; project_complete:false.**
The real stdin consumer and supervised execution chain are now demonstrated.
The named full-state, measured held-time, startup-source recovery and checkpoint
interaction gates are not. Keep this capability in **RE-C078/G1**; no new cycle,
consumer, schema, native research or user prerequisite is justified.

Canonical REPORTS inspection finds exactly five unique starts **1330–1334**, all
with COMPLETED milestone reports; no unfinished, partial, failed, interrupted or
research-only IDs. Original baseline1329; reviewed r2 baseline1331/N3; r2 consumed
1332–1334 = **3/3**, cycle **5/10**. The interval is exhausted. Milestone report
outcomes are preserved; they do not mean full-cycle acceptance.

Authorize **r3/N3, review baseline1334, next1335, review by1337**, at most eight
cycle starts at that bound. This is a maximum interval, not a three-task quota.
Review earlier only on achieved outcome or the protocol's material-route/safety
criteria. Five starts remain before the hard ceiling; none is reset or renamed.

## Independent inspection and real behavior

Explicitly read `AGENTS.md` and `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` before
review work; read STATE/NEXT, LOOP, active plan/REPORTS/status, relevant GLOBAL_PLAN
and USER_ACTIONS, prior review, assigned evidence, terminal clock/dispatch/close/
checkpoint paths, clock implementation, tests, README, runner/observer/finalizer/
supervisor and selected retained records. Ran read-only workflow status and
offline JSON/AST/accounting/hash inspection. Status is `review_pending`, reporting
null. No game, debugger, RE experiment, product execution, tests, builds,
delegation, staging or commit was performed by this reviewer.

Supported by the inspected retained execution, not a reviewer rerun:

- Runner PID2908 and independent finalizer PID23440 both exited0 under supervisor
  PID20800. Acceptance has **66/66** passing checks; finalizer **50/50** verdicts.
  Six child PIDs are distinct: held23356, edge10052, reader13148, guarded22812,
  corrupt1124, refusals7228. Five exit0; corrupt startup-resume exits2.
- All **22** enumerated pre-first/post-last pins match each other and current
  files, including the retained launcher, product, test, host config, four PAKs
  and two anchor fixtures. Recomputed child stdout/stderr hashes match. These
  facts establish that finite revision and stream integrity, not gate completeness
  or an exhaustive transitive module manifest.
- The held child genuinely dispatches `clock hold`, source replies
  `3551,3AAD,3583`, status, resume, retained `321A`, inspection, Journal and save
  through `main()`/`run()`. Held calendar words stay at
  `1124-05-11 06:12:02.520`; resume preserves those words. The repeat close then
  reaches `06:12:05.040`, save `06:12:05.280`. Thus the retained observations DO
  show post-resume advancement at ordinary advancing actions, even though the
  runner does not assert that comparison. Status alone never advances time.
- Owner1019 count1 and Journal482/child483 are present. The pre-reader document
  retains full quest/diary root records dated `[1124,5,11]`; a distinct ordinary
  startup reader restores `closed_repeat`, inspects and saves.
- The hold edge is actually reached once, raises only ConnectionError, restores
  the original `GameClock.hold_at` by assignment before raising, and the next
  identical stdin command succeeds in the SAME child. The selected observation
  dictionary and its six recorded identity fields are unchanged at failure.
- The guarded child actually removes/restores its copied `scripts.pak` during
  in-process candidate loading, refuses the first ordinary `load`, and succeeds
  on the next. Its populated fourteen-file PAK/save copy map is checked before
  and after. That is useful load-path evidence, not the required startup leg.

All behavior remains calculated CAPTURED/ADMITTED/PORT_ONLY. Native pause,
frame/timer scheduling, GUI/world/save parity, natural actor admission and general
VM behavior are unclaimed. C077 remains CLOSED PARTIAL and parked; C053 and all
prior verdicts stand. Optimization **UNMEASURED**; check totals imply no speedup.
The reported full suite626 and focused19 passes were not rerun here; AST inspection
confirms nineteen test methods, not their execution result.

## Why acceptance remains open

1. **The observer is not the promised full supported state.**
   `wrap_observe.py:21–45` stores `clock.snapshot()` (eight calendar words) plus
   active, omitting actual `last_tick` and `weekday_bias`. It reduces owner to
   name/money/item1019 count, quests to root keys, diary to key/children, page to
   a boolean and delivery to generation/active. Full inventory records, dated
   registration fields and active page contents are absent. Consequently
   `edge-full-dict-equality` and `guarded-full-dict-equality` are honest equality
   of that projection, NOT full-state preservation. Strong references help
   identity evidence; they cannot supply omitted values. `_print_owner`,
   `_print_owned_item` and `_print_journal` are not wrapped, despite the claim
   that every supported command has boundary observation.
2. **There is no measured held interval or tick-baseline join.**
   `run_child` sends the whole script with `communicate()`; no monotonic samples
   or separated driver pacing are retained. Equal printed timestamps prove
   frozen represented words across those actions, not the named measured exclusion
   of held elapsed. The sidecar's omitted last_tick prevents independently joining
   resume's refreshed baseline to the real action sample. The observed ordinary
   post-resume advance above is valid but cannot repair this missing join.
3. **The final guarded arm changes the required failure stage.**
   Its script resumes and saves before `load,load`; source hiding is inside
   `_checkpoint_candidate`, after successful admission. It never tests absent
   required-source startup refusal before admission or a fresh restored held-earn
   route. Test1113–1171 does test startup refusal/restoration, but its restored
   script is only hold/status/resume/quit, not held earn. The final joined envelope
   does not include that startup child. Do not substitute C077 load coverage for
   the C078 gate or reset resolver caches.
4. **Clock/checkpoint interactions from r1 are still not joined.**
   The six-arm scripts contain no held `save`, no successful `load` while the live
   closed session is held, and no malformed-clock command. The focused held-save
   test uses an absent file and private calls. It does not establish preservation
   of existing bytes and complete live state. Fresh-reader checks compare selected
   labels/phase, not every represented calendar/owner/registration field against
   the saved document. `reader-pre-artifact-stable` tests inequality of old/new
   checkpoint hashes, not preservation or a complete semantic join. Duplicate
   resume is printed but its preservation is not asserted; only duplicate hold's
   selected dictionary is compared, with initially absent file hashes.
5. **The product documentation correction was not made.**
   README1190–1207 lists terminal commands without the clock commands; the terminal
   checkpoint section lacks stored-status, held-save refusal and held-load
   replacement semantics. The runtime help exposes the commands, so this is a
   documentation gap, not missing dispatch. Evidence1334's
   `new_executable_behavior:true` conflicts with its own no-product-change statement:
   the new deliverable is an acceptance harness, not new player behavior.

The finalizer independently validates execution records and listed pins, but
mostly trusts runner booleans and checks sidecar existence. A separate PID and
50 passing verdicts cannot establish fields or routes never observed. Preserve
this green finite run as narrower evidence; do not relabel it failed execution.
The original 1330 assertion still compares two post-resume status records, and
1333's computation test still drives `_clock_hold` directly; correct misleading
comments/claims or replace inadequate assertions with consumer-visible checks,
without rewriting canonical report bodies or adding incidental wiring tests.

Operational bottleneck: five starts, one r1 correction and an expanded nineteen-
test file still leave the same named joins open. This is an observed acceptance-
planning/rework proxy, not a performance measurement. Useful progress is real
ordinary dispatch plus supervised provenance. The remaining work should be ONE
coherent gate-to-command-to-independent-observation map and execution, not more
private-method micro-milestones, fixed child/check quotas or a general framework.

## Executable remaining approach

Reuse the current terminal and GameClock; no demonstrated product defect requires
new arithmetic, timers, wait commands, date setters, schema changes or UI work.

- Before execution, map every outstanding r2 gate to an ordinary stdin command,
  exact independently observed fields, expected allowed changes, file boundary
  and refusal/retry stage. Keep the successful source route and repeat above.
  Serialize all actual supported live values, including complete immutable clock
  fields, owner items, page/delivery/script/admission and full dated quest/diary
  registrations. Retain strong identities where preservation is asserted; record
  absence of terminal presentation attributes explicitly rather than inventing
  GUI state. Do not use the active-only checkpoint codec to snapshot held state.
- Drive real stdin/stdout children with externally separated held observations
  and actual monotonic action samples. Prove hold-through-action, a nonzero held
  interval, resume rebasing without charging it, then an advancing ordinary
  close/save. Compare the complete earned registration records through resume,
  repeat and fresh resume; no duplication or redating. Observers remain passive;
  do not replace dispatch or call private methods to progress the run.
- Keep one reached computation-only fail-once edge and identical immediate
  SAME-child command retry, now with complete old-state/file equality and exact
  callable restoration observation. Exercise duplicate/malformed clock commands
  and read-only inspection without claiming that unobserved labels prove state.
- Use a real required-source absence at its owned configured path BEFORE startup;
  observe exit2/no admission, restore exact SAME-path bytes, verify copied-input
  integrity, and launch the fresh ordinary held-earn route under that config.
  No resolver replacement/cache reset; protected originals stay immutable.
- Narrowly exercise held save against existing checkpoint bytes, resumed explicit
  save and fresh startup field joins, and ordinary load replacing a held closed
  session with the checkpoint's active clock. No held persistence, autosave or
  C077 exhaustive load campaign. Document these commands and limitations.
- Produce one NEW uniquely retained finite supervised envelope joining the actual
  remaining gates, commands, full observations, file artifacts and consumed
  product/observer/config/admission/resource pins. Retain prior/failed attempts
  without overwriting. Independently recompute meaningful field comparisons and
  bind runner/finalizer exits; passing boolean counts alone are not acceptance.
  Parent runs relevant checks after owner work. Review early once achieved.

No user-only blocker. Сейчас помощь пользователя не требуется.
UA-C023-ATTACH remains optional/dormant; UA-OMO-VERSION fulfilled. STOP/pause,
protected inputs, role routes and single native primary remain unchanged.

## Owner materialization and factual alignment

This assignment writes ONLY this review: no plans, STATE, REPORTS, archives,
status, receipts, reporter inputs or implementation were modified. Parent must
verify the bridge's actual role/definition/success/usage/result independently.

Owning strategist materializes THIS decision, not a duplicate review: archive
verbatim r2 plan and pre-r3 REPORTS before replacement; record r2 supersession
with cycle_closed:false and all five starts/reports preserved; finalize r3 plan
and scoped global/user guidance, changing REPORTS metadata only. Verify recovery
hashes/accounting; write the ready in-cycle revision receipt LAST. No genuine
cycle close, REPORTS reset, activation or closed-cycle reporter.

Default retains factual Iteration1334 and lesson history/counters. Replace stale
Current NEXT counts and the obsolete C077-successor fragment with ONE factual
NEXT: RE-C078r3/G1/N3, original1329/review1334, cycle5/10, interval0/3, next1335,
reviewby1337, acceptance open, calculated PORT_ONLY only. Qualify1332's in-memory
StringIO route and1333's private computation test; record1334's real supervised
consumer proof at its narrower scope. Do not clear pending until owner
materialization and bridge/revision verification succeed.

Offline input SHA-256 anchors:
- r2 plan: `9e1aa8490154579c68311513b456e823c35ddd21c555f0304e32966c82d43bb8`.
- REPORTS: `5dbaf7c23c7df91de86b84daeaa35234d1b11ea5ed92a5fc2ada0160b6caa76e`.
- Terminal: `0f6570d7741052c88640d8f7618bf6ba1ee86031309962fe0376228d462dbbd8`.
- Acceptance: `e1e5e395e4c0dc5624105f76d91e0ebe3887f52beb515cc572b8a2cc36de9136`.
- Finalizer: `bdf1b282d888aca343625c0e7d9dee073b4f598e4cbc6f266712d6cd1f8cc220`.
- Supervisor: `1bd6c06207e1c89cd6bd0bebdb029cd781cb7ae2f45ae0bf0f84abf60c6281d6`.

## Executable decision

```json
{
  "cycle_id": "RE-C078",
  "decision": "revise_approach",
  "cycle_closed": false,
  "cycle_remains_open": true,
  "acceptance_met": false,
  "project_complete": false,
  "previous_revision": 2,
  "next_revision": 3,
  "global_milestone": "G1",
  "type": "Explicit calculated clock hold/resume in the existing foreground-free Kotar terminal with enqueue-time Journal dating",
  "baseline_iteration": 1329,
  "previous_review_baseline": 1331,
  "reviewed_interval_consumed": 3,
  "reviewed_interval_budget": 3,
  "interval_budget_exhausted": true,
  "preserved_iterations": [1330, 1331, 1332, 1333, 1334],
  "completed_iteration_ids": [1330, 1331, 1332, 1333, 1334],
  "counted_iterations": 5,
  "unfinished_iterations": [],
  "partial_iteration_ids": [],
  "failed_iteration_ids": [],
  "interrupted_iteration_ids": [],
  "research_only_iteration_ids": [],
  "cycle_hard_max": 10,
  "review_baseline": 1334,
  "review_budget": 3,
  "N": 3,
  "next_iteration": 1335,
  "review_by_iteration": 1337,
  "cycle_starts_at_review_bound": 8,
  "review_path": "reviews/review-RE-C078-r2.md",
  "required_archives": {
    "task_plan": "reviews/archive/RE-C078/task-plan-r2.md",
    "reports": "reviews/archive/RE-C078/iteration-reports-pre-r3.md",
    "revision_disposition": "reviews/archive/RE-C078/revision2-closure.json"
  },
  "required_recovery_record": "reviews/transitions/RE-C078-r2-to-r3.pre-revision.json",
  "required_revision_receipt": "reviews/transitions/RE-C078-r2-to-r3.json",
  "receipt_created": false,
  "closed_cycle_reporter_required": false,
  "reporter_input_path": null,
  "reset_reports": false,
  "preserve_canonical_report_bodies_verbatim": true,
  "ready_revision_receipt_written_last": true,
  "apply_only_after_owner_materialization_and_bridge_verification": [
    "python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C078-r2-to-r3.json",
    "python tools/re_workflow.py revise --receipt reviews/transitions/RE-C078-r2-to-r3.json"
  ],
  "new_start_blocked_until_verified_revision": true,
  "user_only_blocker": null
}
```
