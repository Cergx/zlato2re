# RE-C454 r1 final review — CLOSED COMPLETED for the narrow same-Toplevel post-Restart lifecycle; select RE-C455

**Decision: `close_completed` → RE-C455 r1/G5/N2.**
`acceptance_met:true` only for the assigned production-Tk same-Toplevel
Restart→re-admit→Load lifecycle on schema26 branches7634/7635;
`gameplay_target_met:true` only in that PORT_ONLY scope;
`strict_harness_acceptance_met:false`,
`full_identity_state_resource_equality_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline/review baseline2578; starts2579–2581,
3/3 interval and3/10 cycle. All canonical outcomes are `completed`; no failed,
interrupted or unfinished ID exists. Seven unused ceiling starts do not
transfer. One C454 reporter is required after verified C455 activation.

## Actual behavior retained

Iteration2579 reproduced the exact defect on both branches: Restart cleared the
earned owner in the surviving inventory Toplevel, the existing panel launcher
returned early, and both valid and altered Loads refused at the post-8390
capital-provenance guard. Recorded focused result: `1 OK13.512s`.

Iteration2580 added `journey_readmit_post_8390` and the gated in-panel
`Re-admit post-8390 capital` control in `replay/input_play.py`. It constructs a
fresh `l10_1` capital session and calls the existing strict
`walk_load_post_8390_position(..., startup=True)` reader before replacing the
panel session; the reached-or-fresh guard and schema26 validators are unchanged.
The existing inventory Toplevel and Entry/Load controls remain in place.
Recorded focused/shared results: `1 OK10.415s`, `2 OK25.953s`.

Iteration2581 joined both branches. Held children17988/2476 and distinct fresh
children21224/24252, all under parent7644, retained:

- one Toplevel identity across Restart, re-admission and valid Load;
- exact rows `1. Деньги  x995`, `2. Качественный стальной меч  x2`,
  sole P543 MON5 recipient and `Carried total: 40 native units (4 kg) from 2
  owned row(s)`;
- packaged sword532 detail, including `SWR_1_02_1`, name, description and
  20-native-unit per-item weight;
- named wrong-branch refusal with rows/detail/session/document preservation,
  followed by exact same-control retry;
- Close/reopen producing a new Toplevel by design, with the same rows;
- page-free fresh restore, zero `choose` calls, unchanged branch bytes and
  Commander7644 reopen without owner/committed/request/ledger regrant.

Branch7635's fresh artifact also captures complete rows/recipients/detail/total,
and reviewer JSON comparison confirms equality with its held artifact.
Branch7634's fresh artifact captures the complete declared owner and no-regrant
state but does not open/capture the inventory widget. Recorded checks, not
rerun: C454 `2 OK44.561s`; shared C450+C453 `2 OK28.773s`; evidence validator
`failures:0`.

## Verifier and provenance limits

The narrow lifecycle is accepted; the broader original plan predicates are not
all claimed:

- The final top-level `runs/iteration2581-c454/manifest.json` is the focused
  post-readmit manifest for child5852, not the joined two-branch manifest. The
  branch subdirectories retain both held/fresh artifacts, but there is no
  single top-level joined jobs/return-code record. This is an artifact collision,
  not evidence that either branch failed.
- The manifest records post-run hashes for `input_play` and the test only. A
  prelaunch full source/resource/document hash set is absent.
- Branch7634 fresh inventory rows/recipients/detail/total are not captured.
- The retained child exercises altered-branch refusal, not the plan's separate
  unrelated-context refusal. No injected fallible re-admission preparation
  failure was run; atomicity is accepted only for the observed wrong-branch
  Load refusal and successful retry, not every preparation failure.
- Same-Toplevel identity applies to Restart/Load only. Close/reopen intentionally
  creates a new Toplevel.

All behavior remains production-Tk PORT_ONLY with real widgets, programmatic
events and mocked mainloop. No physical pointer/screenshot, native/captured
parity, equipment/use/drop/transfer, P251 child55/Diary, P333, P382/P618 or
whole-game completion is claimed. The three starts formed one coherent
reproduce→implement→accept outcome; no repeated equivalent failure or measured
performance bottleneck occurred. Optimization is UNMEASURED; timings are
correctness results, not benchmarks.

## RE-C455 r1/G5/N2 — post-Restart Save and independent resume round-trip

C454 makes the re-admitted session usable but does not prove a new user-visible
Save after Restart or independent readers of that newly written document.
Select one connected save/load outcome, not another isolated verifier tail.
Baseline/review baseline2581; **N2: starts2582–2583; review by2583**:

1. **2582 — real post-Restart writer.** In one production-Tk child per exact
   branch7634/branch7635 input, open the earned inventory, Restart, re-admit,
   Load through the same control, inspect sword532 and use visible Save As to a
   distinct new path. Require strict schema26 with the same branch/owner/
   committed/ordered-request/ledger/walker identity, exact complete inventory
   rows/recipients/detail/40-unit total, and unchanged input bytes. If the real
   Save dispatch or profile selection refuses, implement only that reached gap.
   Use distinct per-method artifact paths and capture prelaunch source/resource/
   document hashes plus parent/child argv/cwd/return/raw streams.
2. **2583 — independent intended readers.** Resume each newly written document
   in a distinct fresh graphical child and an ordinary CLI child. Require
   page-free zero-`choose` restore, complete owner and inventory equality,
   unchanged saved bytes, and Commander7644 reopen without regrant/progression.
   Exercise one wrong-document refusal with exact preservation and unchanged
   valid retry. Check in complete held/fresh predicates for both branches,
   including branch7634 inventory capture; do not substitute reviewer-only JSON
   comparison or a fixture-only save.

Reuse C454's real controls, strict post-8390 reader/writer, C450/C453 earned
inputs and existing `tests/test_c386_schema27_journey.py` child harness. No new
save schema, launcher/viewer/owner model, manual reward, equipment/transfer,
full-route substitute, native/captured/physical parity, aggregate suite or
optimization claim. Authoritative, legacy and base roots remain immutable.
No user action is required. G3/G5 and `project_complete:false` remain
PARTIAL/incomplete. Unrelated-context and injected-preparation refusal tails
remain parked unless this real Save path reaches them.

## Archives and default handoff

Verbatim final plan and pre-reset reports are
`reviews/archive/RE-C454/task-plan-r1.md` SHA-256
`bfc76477427c390fbba2d440874dcd28854c39c58391f1ee9cdd44a965ac074a`
and `reviews/archive/RE-C454/iteration-reports.md` SHA-256
`ef453ef7c276305908b25f2214f8169e626d35ca7440c88dae3d6a4f93d1f830`.
`reviews/archive/RE-C454/closure.json` records the completed narrow outcome,
range2579–2581 and count3/10. Recovery preimage:
`reviews/transitions/RE-C454-to-RE-C455.pre-transition.json`. Reviewer
verification: `reviews/archive/RE-C454/review-verification-r1.json`.
Reporter inputs: `reviews/archive/RE-C454/reporter-inputs.json`. Ready close
receipt LAST: `reviews/transitions/RE-C454-to-RE-C455.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs `verify-transition`, aligns sole STATE/NEXT without
rewriting owner edits, then runs `activate`. Dispatch and acknowledge one C454
reporter before begin2582. Preserve starts2579–2581, all outcomes completed,
immutable finish/evidence bytes and all archives. This review ran no test,
build, formatter, game, debugger, input, capture, activation, reporter, agent
or git mutation.

Recommended sole Current NEXT: **RE-C455 r1/G5/N2 (baseline/review baseline2581;
next2582, review by2583): after real Restart/re-admission/Load, visibly Save As
strict schema26 from both earned branches and resume those exact new bytes in
distinct graphical and CLI children with complete inventory/state equality and
no regrant. PORT_ONLY. RE-C454 CLOSED COMPLETED at3/10 for the narrow
same-Toplevel post-Restart lifecycle; activation/reporter gate before2582.**
