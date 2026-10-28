# RE-C080 r1 — retain restart; revise the remaining acceptance method

## Verdict and accounting

**Decision: `revise_approach`, same cycle RE-C080, revision2/G1/N3. Acceptance remains unmet; project incomplete.** The explicit terminal action is useful. Complete its bounded publication contract and execute the already-required ordinary-command observation envelope; do not substitute another pair of reduced private-method tests.

Canonical REPORTS contains exactly two starts, **1348 and1349**, both with COMPLETED milestone reports, none unfinished/failed/interrupted/research-only. Original/review baseline1347, actual r1 interval **2/3**, cycle **2/10**. Iteration1350 has not started. The pending reason's “interval boundary at1350” is not exhaustion at1349. Neither evidence document claims achieved acceptance or a materially invalidated route. This dispatch is premature under the recorded early-review criteria. Preserve that fact, resolve this pending review once, and do not create another review of the same state.

Authorize r2 with **review_baseline1349, N3, next1350, review by1352** or earlier only on a genuine protocol criterion. Preserve both consumed starts and all canonical bodies; this is not a new cycle, cycle closure, report reset, or reporting event. The next interval may consume up to three more starts, reaching at most5/10, not three required microtasks.

## Independent assessment

Explicitly read AGENTS.md and the cycle workflow before work; then assignment, STATE/sole NEXT, LOOP, active plan/REPORTS/status, selected GLOBAL_PLAN/USER_ACTIONS, C079r4 review, both assigned evidence documents, terminal construction/publication/dispatch/save/repeat paths, checkpoint test helpers and restart tests, and relevant README sections. Read-only `python -B tools/re_workflow.py status` returned `review_pending`, reporting null. Offline AST/accounting/path/hash inspection confirmed35 `test_` methods and the two canonical starts/outcomes. No product execution, tests/builds, RE experiment, native game/debugger/Tk/input, delegation, staging or commit by this reviewer. Supplied test/smoke claims below are not reviewer reruns.

Observed source hashes at review:

| Input | SHA-256 |
|---|---|
| active TASK_PLAN r1 | `f682e8f8563b134e6d005531eec722387b40a21b3eb4f5d05aeffb93ac66d44d` |
| active REPORTS | `d4104262edf970b34138353b2b854110d7e9d8b75dffb724160faaca6510b40b` |
| `replay/kotar_terminal.py` | `9f5b9515f8bee7d89c34dc75fb393cb3f19aa7f44f9613dceb94cc9054eb4b15` |
| `tests/test_kotar_terminal_checkpoint.py` | `8611d3b5793fe91105d1e22c3d0bbb513bb54831daf59cca3293e7ef653217c5` |
| `replay/README.md` | `148a735c8d9e13ff2b5a34d6425e4257bb9e56686bd17793ff122cec730b6dd0` |

### Real behavior and limits

- `kotar_terminal.py98–160,681–682` implements explicit `restart`, prepares replacement owner/clock/quest/diary/script/page/delivery before those fields are published, admits closed_initial/closed_repeat with no active page, resets admission/phase/resumed, and prints the fresh page. Preparation catches OSError/ValueError/KeyError, including ConnectionError through OSError. There is no restart checkpoint-write call. Eligibility is a page/phase predicate, not an independently demonstrated full settled-state check.
- The actual-subprocess regression at test1441–1469 runs earn/save/restart/inspect/re-earn/save/quit, checks two one-bracelet output occurrences and a final closed_initial document with one1019. This is useful consumer behavior coverage. It does not independently observe the fresh live page/owner/quest/diary/calendar state, compare checkpoint bytes immediately around restart, or join each printed boundary to a passive snapshot. A second explicit save cannot prove that the preceding restart left the first file untouched.
- Active-page refusal at1471–1494 compares only phase, person name and1019 count around a direct `_restart` call, plus no file created. It does not compare the full page/script/clock/delivery/admission/resources or an existing earned checkpoint.
- The connection regression at1495–1551 correctly disconnects `_fresh_candidate` once, restores the exact class callable, compares prior checkpoint bytes, and retries on the same session. It compares only phase/name/item count. Both attempts directly call `_restart`; the comment “ordinary restart ... SAME loop” does not establish stdin dispatch or execution of `run()`.
- The guarded regression at1552–1618 creates owned configured copies, removes levels.pak, calls `_restart` directly after private earn/save setup, restores the same path and verifies its SHA-256 before retry. Refusal compares only phase/name plus checkpoint bytes; successful retry checks phase, not the fresh semantic state or post-retry checkpoint bytes. This is a same-session regression, not an ordinary same-process command-loop capture.
- Evidence1348 reports a real CLI smoke and33 passing tests; evidence1349 reports35 passing tests and explicitly leaves the full suite/envelope open. Neither JSON names a retained restart observer/runner/finalizer result. The two assigned iteration run directories currently contain only `iteration-report.md`. No joined final-current-revision envelope was supplied there.
- Help documents the command. README has the old viewer restart documentation and terminal load/clock documentation, but no terminal restart operator contract. Do not describe the README as already updated for C080.

All of this remains calculated CAPTURED/ADMITTED/PORT_ONLY. No native New Game/world reset, native identity/inventory/save/GUI parity, generic VM, travel, equipment, or whole-game playability is established. C079/C078/C077/C058 and other parked verdicts remain unchanged. Optimization is **UNMEASURED**; PAK re-reading is an input-validity behavior, not a demonstrated speedup.

### Publication details the remaining work must settle

These are source observations, not newly executed user-visible failures:

1. `_fresh_candidate` reopens four PAKs and derives fresh nodes locally, but returns only seven scenario fields. `_prepare_page` still accesses the live object's retained anchors and, in its farewell path, retained levels/sdb/nodes/items. Later choices, repeat, inspection, Journal and save also use retained readers/nodes/catalog. Thus “per-restart PAK reads” does not mean publication of one newly prepared resource context. Keep preparation and subsequent consumption coherent using the existing producers: carry/publish the required resource dependencies with the candidate, or explicitly establish and enforce their identity with the retained context before publication. Do not add a second parser, resolver cache or arbitrary changed-source campaign. Missing required files must still fail real preparation.
2. `_apply_checkpoint` creates `presentation_cached_id` and `presentation_mirror_id` at189–190. `_restart` neither replaces nor removes them; fresh construction creates neither. A restarted resumed/loaded object can therefore retain old optional presentation attributes while delivery is fresh. Snapshot presence separately from value; align the successful restart to the supported fresh-construction contract. The save writer derives its counters from delivery, so this is a static residue qualification, not a demonstrated bad saved document. Do not reopen C077 load acceptance.
3. Prove the supported closed_repeat restart and absence of old retained-repeat capability through ordinary commands. The four new restart tests cover only restart from closed_initial and an active initial page. No impossible/corrupted-state defense or whole-subsystem implementation is requested.

## Same outcome, executable remaining method

Before execution, write ONE restart-specific gate → ordinary-command → passive-observation map. Reuse existing input-boundary/richer snapshot patterns; do not build a new CLI framework or use private progression calls as consumer acceptance. The passive observer may record before a command and after it returns at the next input boundary; it must not replace dispatch, loader, resource resolution, page rendering or effect application.

| Gate | Ordinary action in actual configured stdin/stdout child | Independent observation |
|---|---|---|
| Earned checkpoint → fresh → genuine re-earn | Select currently offered rows; inspect/journal; explicit save; restart; inspect/journal/clock; attempt unavailable old repeat; select fresh offered rows and earn again | Segment the command streams. Join output to full live records; initial money/owner, zero1019, empty registrations/diary, fresh script/calendar/delivery/admission and actual page keys/text. After re-earn: exactly one1019 and one dated Journal root482/child483, no old accumulation. Keep the original checkpoint byte-for-byte until another explicit save. |
| Both eligible phases and active refusal | Reach closed_initial and closed_repeat by ordinary choices/repeat; restart at each; issue restart during an active page | Record settled invariants and phase. Refusal preserves complete snapshot and any existing checkpoint. Success removes old repeat capability and matches fresh optional-field presence, including after a supported resume/load history. This is restart verification, not a replay of parked load acceptance. |
| Preparation connection fault → retry | In an earned saved child, arm one ConnectionError at the real `_fresh_candidate` edge; issue restart; restore exact callable; issue identical restart in that SAME child | One actual hit, full immediate before/after equality and literal checkpoint equality on refusal; exact callable identity before retry; retry publishes fresh state and supports genuine re-earn without checkpoint writes. Do not fault a renderer or suppress broader errors. |
| Real packaged-source refusal → retry | Start normally on owned configured copies and earn/save; withhold required levels.pak before restart; issue restart; restore exact bytes at the SAME path; retry the identical command in the SAME child | Actual preparation refuses, not merely startup. Full state and file equality; observed absence and byte-exact restoration; fresh publication/re-earn after retry. No authoritative mutation, loader replacement or private-cache reset. |
| Joined final revision | Execute all required arms on the frozen final product/observer/configuration/input revision with supervised runner and finalizer | Retain command streams, sidecars, PID/exits, literal checkpoint boundaries and finite pre-first/post-last consumed-file pins. Finalizer reads raw field values/streams/checkpoint records and recomputes semantic joins, not runner booleans, file existence or aggregate output counts alone. |

Whole-command snapshots must retain full owner/items, script state, full quest/diary records and pending values, clock including `last_tick/active/weekday_bias`, full delivery, page/source/presented text and keys, admission/phase/resumed, checkpoint destination, optional presentation presence/values, and consumed resource identity/context. Object identities may support replacement checks, but do not replace value comparisons. Do not use `clock.snapshot()` alone, a checkpoint encoder alone, or synthesized delivery IDs as a complete live-state observer. Record only actually consumed dependencies; Kotar does not acquire a native-save requirement because a generic copy helper copies Saves.

Parent runs relevant existing checks after owner work and verifies the actual consumer path. Add/repair only regressions for concrete uncertain behavior such as restart after loaded presentation state; do not inflate a test quota, test command strings/source wiring, or declare a suite pass to be acceptance. Update the existing README with terminal restart boundaries, explicit-save-only persistence and PORT_ONLY limits. Preserve failed harness attempts honestly; local observer/command/query fixes within this outcome do not trigger another early review.

Operational proxy: two useful implementation starts, four additional regressions, zero supplied retained restart acceptance envelopes, and another premature two-start review after C079's four such reviews. The actionable bottleneck is execution of the already-specified whole-command method, not a missing native subsystem or user action. The bounded remaining dependencies are reachable; closing now or renaming the missing envelope would fragment the same outcome. Do not claim measured performance/cost improvement.

## Owner materialization and STATE handoff

This assignment writes **ONLY `reviews/review-RE-C080-r1.md`**. No plans, STATE, reports, archives, receipts, status, product, evidence or RESULTS_RU are modified; no ready receipt or reporter input is created. The review does not self-prove its model route. Parent independently verifies the actual bridge receipt/role/definition/success/usage/result.

A designated owning strategist must materialize this decision without reviewing this same state again:

1. Archive the verbatim r1 plan and pre-revision REPORTS with hashes above; retain both starts/reports and any recovery records. Write revision disposition `cycle_closed:false`, superseded r1 → r2, actual r1 interval2/3, cycle2/10, no unfinished IDs. Do not fabricate a cycle closure or replace different immutable archives.
2. Finalize r2 for the same outcome/type/G1, original baseline1347, new review_baseline1349/N3, next1350/by1352. Align selected GLOBAL_PLAN and short Russian USER_ACTIONS; preserve useful UA IDs. Change REPORTS metadata/header only, keeping every canonical start/body verbatim and no reset. LOOP needs no change.
3. Verify materialized files/hashes/accounting, then write ready in-cycle receipt LAST at `reviews/transitions/RE-C080-r1-to-r2.json`. This is prospective, not a created receipt. `closed_cycle:null`, cycle remains open, no reporter. Do not use closed-cycle activate/verify-transition.
4. Parent verifies bridge and `verify-revision`, aligns factual STATE/ONE NEXT, and applies `revise` with that receipt before substantive1350. Keep pending review until those gates pass. No reporter is required or permitted for this revision.

STATE alignment for default: keep Iteration1349 and lesson count135/high-water136. Replace stale zero-count NEXT and obsolete C077/C075 successor fragments with ONE NEXT: verify/materialize/apply C080r2/G1/N3, original baseline1347, review1349, preserved1348–1349=2/10, new interval0/3, next1350/by1352; finish coherent resource/presentation publication and execute the joined restart envelope. Record the r1 interval correction2/3 and qualify1349 as direct-method same-session regressions, not proven ordinary-loop/full-state acceptance. Preserve canonical reports and historical qualifications, including C079 PARTIAL.

No user-only blocker or new permission/free-desktop gate. Сейчас помощь пользователя не требуется. UA-C023-ATTACH remains optional/dormant; UA-OMO-VERSION fulfilled. STOP/pause/mode/single-primary, selected native driver, role routes and immutable-input protections remain unchanged; only the operator clears STOP.

## Executable decision

```json
{
  "cycle_id": "RE-C080",
  "reviewed_revision": 1,
  "decision": "revise_approach",
  "next_revision": 2,
  "type": "Atomic explicit fresh-scenario restart in the existing foreground-free Kotar terminal",
  "global_milestone": "G1",
  "closed_cycle": null,
  "cycle_closed": false,
  "cycle_remains_open": true,
  "acceptance_met": false,
  "project_complete": false,
  "baseline_iteration": 1347,
  "previous_review_baseline": 1347,
  "previous_review_budget": 3,
  "previous_interval_consumed": 2,
  "review_baseline": 1349,
  "review_budget": 3,
  "N": 3,
  "counted_iterations": 2,
  "preserved_iterations": [1348, 1349],
  "preserved_outcomes": {"1348": "completed", "1349": "completed"},
  "unfinished_iterations": [],
  "failed_iterations": [],
  "interrupted_iterations": [],
  "research_only_iterations": [],
  "cycle_hard_max": 10,
  "next_iteration": 1350,
  "review_by_iteration": 1352,
  "review_path": "reviews/review-RE-C080-r1.md",
  "revision_receipt_path": "reviews/transitions/RE-C080-r1-to-r2.json",
  "archive_plan_path": "reviews/archive/RE-C080/task-plan-r1.md",
  "archive_reports_path": "reviews/archive/RE-C080/revision1-reports.md",
  "revision_disposition_path": "reviews/archive/RE-C080/revision1-closure.json",
  "materialization_required": true,
  "reset_reports": false,
  "reporter_required": false,
  "reporter_input_path": null,
  "user_only_blocker": null
}
```
