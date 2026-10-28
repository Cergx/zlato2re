# RE-C078 r1 review — revise the acceptance approach, keep the cycle open

## Verdict and accounting

**revise_approach; cycle_closed:false; acceptance_met:false; project_complete:false.**
Keep the same clock capability/outcome in RE-C078/G1. The implementation reuses
the supported clock operations; the submitted proof does not yet establish the
named intended-consumer gates. Correct the proof route now rather than repeat
C077's private-method/selected-projection acceptance substitutions. No new native
research, replacement consumer, whole subsystem or user intervention is needed.

Original baseline1329; r1 review baseline1329/N3. Offline canonical-marker
inspection finds exactly **two starts1330,1331 and two COMPLETED milestone
reports**, no unfinished/failed/partial/interrupted/research-only IDs. Cycle2/10,
interval2/3. **1332 has not started.** The pending reason calls this an interval
boundary, but N3 is not exhausted at1331. Do not manufacture a third start or
claim three consumed starts. This already-dispatched review makes a prospective
approach correction, not an achieved-outcome verdict or an N-exhaustion finding.
Pending review still blocks substantive work until the revision is materialized,
verified and applied.

Authorize **r2/N3, review baseline1331, next1332, review by1334**: three finite
additional starts at most, five cycle starts at that bound, not a quota or an
accounting reset. Earlier review only under the protocol's actual criteria.

## Independent assessment

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md before work;
read STATE/sole NEXT, LOOP, active plans/REPORTS/status, USER_ACTIONS, the assigned
C077 final review, both product evidence files, terminal clock/close/dispatch,
GameClock, the new tests and Kotar README sections. Ran read-only workflow status
and offline JSON/AST/accounting/hash inspection. Status is review_pending,
reporting null. No RE, product execution, tests, builds, native runtime, debugger,
input, delegation, staging or commit was performed by this reviewer.

Supported implementation, not independently rerun execution:

- `replay/kotar_terminal.py:214–250,579–584` dispatches `clock`, `clock hold`
  and `clock resume` through the existing loop. Status prints the STORED eight
  calendar words plus active/held, without updating the clock. There is no timer
  and no continuously advancing status projection. Running time is accounted on
  an advancing action, not on every input or inspection.
- Hold computes `self.clock.hold_at(_tick_ms())` before assigning the replacement;
  resume computes `start(_tick_ms())` before assigning. Existing frozen
  `GameClock` returns replacement values. Duplicate commands return before
  sampling/updating. Caught computation failures therefore have a credible
  no-publication route; that is not yet the required injected recovery proof.
- `_close` passes the current clock through the existing preparation/drain seam;
  save uses the strict active-clock checkpoint contract. No new arithmetic,
  clock thread, schema or native-pause model was introduced.
- Test961–989 launches the actual CLI. Test990–1033 directly exercises one session
  through hold, short generated earn, refused held save, resume, retained repeat
  and final save. The latter gives useful API-level evidence, not a real stdin
  consumer run. Both milestone reports remain COMPLETED as recorded.

All behavior is calculated CAPTURED/ADMITTED/PORT_ONLY. Native pause, scheduling,
GUI/world/save parity and general actor admission remain unproven. C077 remains
CLOSED PARTIAL and parked; C053 and other prior verdicts are unchanged. Whole
project incomplete. Optimization **UNMEASURED**; test totals prove no speedup.

## Evidence corrections and remaining gates

1. **1330's test does not prove its named uncharged-resume property.** Its five
   records are running-before, held-after-hold, held-status, running-after-resume,
   running-status. Line988 compares records3 and4, not held record2 with resumed
   record3 after normalizing the active label. No delay or actual tick record
   establishes meaningful held elapsed; there is no full gameplay snapshot.
   Useful output/duplicate-command observations stand. The evidence's separate
   CLI-smoke claim is reported, not a retained transcript independently inspected
   here. Do not call these assertions full preservation or uncharged-time proof.
2. **1331's “in-loop/end-to-end” wording overstates the supplied regression.**
   It never calls `run()` or dispatch: it invokes `_clock_hold`, `_choose`,
   `_save_checkpoint`, `_clock_resume` and `_start_repeat` directly. It checks the
   eight clock words, active flag, absent checkpoint, final item1019 amount1 and
   root key482. It does not inspect through ordinary commands, compare dated
   root482/child483 registrations across resume/repeat, observe the whole clock
   including last_tick/bias, or establish post-resume advancement. Final root keys
   are not a dated-Journal continuity join. Preserve the narrower API result;
   correct factual summaries/evidence prospectively, not canonical report bytes.
3. **Held-save coverage is only the initially absent destination.** It proves
   refusal and no new file, not preservation of existing checkpoint bytes or full
   live state. The active-clock refusal is intentional; do not change the codec
   to make held save succeed. The required resumed-save/fresh-startup continuity
   and bounded replacement of a held closed session with an active checkpoint
   remain unverified for this capability. Do not reopen C077's parked matrix.
4. **Recovery and execution provenance are still open.** Neither submitted
   milestone supplies the same-child ordinary hold/resume computation-fault retry,
   real guarded-source startup refusal/restoration followed by held earn, or one
   final finite pinned/supervised envelope. The two assigned run directories each
   list only `iteration-report.md`; no recorded child streams/acceptance envelope
   are present there. Their absence is not evidence of a product defect or an
   authoritative-input mutation. The reported15/16 passing tests were not rerun.
5. **Player documentation is unfinished.** The read Kotar README sections describe
   checkpoint continuity but do not document the new clock commands, stored-status
   semantics or held save/load interaction. Finish this bounded documentation with
   the capability; do not represent old checkpoint prose as C078 acceptance.

Operational bottleneck: proof is being split into small private-method assertions
and narrated as consumer behavior. No missing input or free-desktop gate explains
this. Reuse the current product; build one gate-to-command-to-observation map
before the next execution, not another implementation milestone without a defect.

## r2 executable work and acceptance

The outcome and original gates remain unchanged. Dependent work below is NOT a
mandatory one-item-per-start schedule; default may repair local harnesses and
follow in-scope dependencies without another review.

- Drive the EXISTING `main()`/`run()` with real stdin/stdout children using actual
  configured sources. Choose one supported generated initial earn route; record
  its actual reply keys rather than infer them from row numbers. Hold, separate
  stable held boundaries with real elapsed monotonic samples, earn, then ordinary
  `inspect`, `inspect 1019` and `journal` as relevant to owner and dated-row joins.
  Resume, prove unchanged earned registrations/no charged held elapsed, then an
  advancing ordinary action and retained321A to closed_repeat without duplicate
  items/registrations or redating. `clock` observes stored state: sleeping followed
  only by `clock` is NOT an advancement proof. Do not add a wait command or fake
  tick source to make acceptance convenient.
- Passive command-boundary observation must retain the entire supported state:
  owner/items, script/page/phase/admission/delivery, quests/diary with full dated
  registrations, and all clock fields including active,last_tick,weekday_bias.
  Compare unrelated gameplay unchanged across clock commands; account explicitly
  for legitimate clock-field changes. Keep strong identities for preservation
  claims. The active-only checkpoint encoder cannot be the snapshot mechanism for
  a held live session; use read-only live observation, not an altered codec.
- At one reached real hold/resume computation edge, withhold only that call once
  with a connection failure. Observe full immediate old-state preservation;
  restore the exact callable/descriptor, then retry the IDENTICAL ordinary command
  immediately in the SAME child/loop and continue. Do not bypass dispatch or
  substitute a success result. Duplicate/malformed commands and inspections keep
  supported state and checkpoint bytes unchanged.
- Separately remove one required source at its configured owned project-copy path
  for actual startup refusal before admission; restore exact bytes at the SAME
  path, verify the populated copy map and immutable input integrity, and run the
  ordinary held-earn route freshly under that configuration. Do not replace the
  resolver, reset caches or touch protected originals.
- Check existing checkpoint interactions narrowly: held save preserves live state
  and prior bytes (or creates no bytes for an absent destination); resumed explicit
  save/fresh startup resume retains represented calendar and earned dated rows;
  ordinary load at a held closed boundary replaces it with the checkpoint's active
  clock. No held persistence/schema change, autosave, exhaustive load variants or
  resurrection of C077's acceptance campaign.
- Freeze ONE final finite product/observer revision joining these observations,
  command streams, real child PIDs/exits and actual consumed product/observer/
  configuration/admission/resource pins before FIRST and after LAST child. Include
  the actual Kotar anchor dependencies read by the producer, not the unrelated
  RL_5 name input or only the two fixtures named by the old README. Retain unique
  failed attempts. Use the existing supervised runner/independent-finalizer
  convention, bind their streams/exits and final record; no framework or quota.
  Parent runs relevant checks after owner work. Unit totals alone cannot accept.

No new desktop/runtime/approval prerequisite. Сейчас помощь пользователя не
требуется. Preserve optional/dormant UA-C023-ATTACH and fulfilled UA-OMO-VERSION.
STOP/pause/ownership/input protection/role mappings/native driver stay unchanged;
only the operator clears STOP.

## Owner materialization and factual handoff

This bounded assignment writes **ONLY this review**. It creates no plan revision,
archives, ready receipt or reporter inputs; does not edit STATE/status/REPORTS.
Parent verifies actual bridge role/identity/success/usage/result independently.

Owning strategist materializes THIS decision, without re-reviewing the same state:
archive verbatim r1 plan and pre-r2 REPORTS before replacing owner files; record
r1 supersession with cycle_closed:false and both starts preserved, plus recovery
hashes. Finalize r2 plan/global direction/short Russian USER_ACTIONS; alter REPORTS
metadata only, retaining EVERY start/report body verbatim. Verify archives,
accounting and hashes, then write the ready revision receipt LAST. Never overwrite
differing immutable archives. No cycle close, REPORTS reset, activate or reporter.

Default keeps factual Iteration1331. Replace stale zero-count/1330-next/C077-successor
fragments in Current NEXT with ONE factual NEXT: C078r2/G1/N3, original baseline1329,
review1331, cycle2/10, interval0/3, next1332/by1334, acceptance open, calculated
PORT_ONLY only. Qualify1331 as direct API proof,1330 as the narrower CLI assertions;
preserve canonical reports and lesson counters/history. Verify materialized
revision and actual bridge before `revise`, then re-read live status/STOP/ownership
gates before1332. Do not clear pending just because this review file exists.

Offline input anchors at review time:
- r1 plan SHA-256 `3a4708c5f0e6d3255449de0916e54e94e0428b027ef5f4dddb90631e80f37484`.
- Active REPORTS SHA-256 `c0e0f47ce778914f13852c413b17357ae38f786245a6023e85b933f6afd9dfe5`.
- Terminal SHA-256 `0f6570d7741052c88640d8f7618bf6ba1ee86031309962fe0376228d462dbbd8`.
- Checkpoint tests SHA-256 `5b3f602bf1053b304ba5fad8e77b3744fcea967e505abfc5b38135fdccfd7b09`;
  AST contains16 test methods. This is source inspection, not a test run.

## Executable decision

```json
{
  "cycle_id": "RE-C078",
  "decision": "revise_approach",
  "cycle_closed": false,
  "cycle_remains_open": true,
  "acceptance_met": false,
  "project_complete": false,
  "previous_revision": 1,
  "next_revision": 2,
  "global_milestone": "G1",
  "type": "Explicit calculated clock hold/resume in the existing foreground-free Kotar terminal with enqueue-time Journal dating",
  "baseline_iteration": 1329,
  "previous_review_baseline": 1329,
  "reviewed_interval_consumed": 2,
  "reviewed_interval_budget": 3,
  "interval_budget_exhausted": false,
  "preserved_iterations": [1330, 1331],
  "completed_iteration_ids": [1330, 1331],
  "counted_iterations": 2,
  "unfinished_iterations": [],
  "partial_iteration_ids": [],
  "failed_iteration_ids": [],
  "interrupted_iteration_ids": [],
  "research_only_iteration_ids": [],
  "cycle_hard_max": 10,
  "review_baseline": 1331,
  "review_budget": 3,
  "N": 3,
  "next_iteration": 1332,
  "review_by_iteration": 1334,
  "cycle_starts_at_review_bound": 5,
  "review_path": "reviews/review-RE-C078-r1.md",
  "required_archives": {
    "task_plan": "reviews/archive/RE-C078/task-plan-r1.md",
    "reports": "reviews/archive/RE-C078/iteration-reports-pre-r2.md",
    "revision_disposition": "reviews/archive/RE-C078/revision1-closure.json"
  },
  "required_recovery_record": "reviews/transitions/RE-C078-r1-to-r2.pre-revision.json",
  "required_revision_receipt": "reviews/transitions/RE-C078-r1-to-r2.json",
  "receipt_created": false,
  "closed_cycle_reporter_required": false,
  "reporter_input_path": null,
  "reset_reports": false,
  "preserve_canonical_report_bodies_verbatim": true,
  "ready_revision_receipt_written_last": true,
  "apply_only_after_owner_materialization_and_bridge_verification": [
    "python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C078-r1-to-r2.json",
    "python tools/re_workflow.py revise --receipt reviews/transitions/RE-C078-r1-to-r2.json"
  ],
  "new_start_blocked_until_verified_revision": true,
  "user_only_blocker": null
}
```
