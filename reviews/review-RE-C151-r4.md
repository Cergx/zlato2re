# RE-C151 r4 FINAL review — CLOSED PARTIAL at the hard ceiling

## Verdict and accounting

**close_partial; acceptance_met:false; cycle_closed:true; project_complete:false.** Final r4/G2, original baseline1648, final review baseline1657, interval1/1, full iteration range **[1649,1658]**, ten unique starts/10. All ten canonical outcomes remain COMPLETED; no failed, partial, research-only, interrupted or unfinished iteration is introduced. Iteration completion is not whole-cycle acceptance. No extension, safety-residual rename or retroactive C150 upgrade.

The assignment permits PARTIAL and requires closure here. Its claim that1658 closed every original requirement is contradicted by the current source and matrix driver. Preserve the original evidence/report bodies verbatim and record this correction separately.

## Supported actual behavior

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, live STATE/NEXT, LOOP, plans/reports/status/user actions, r3 review, final product evidence, retained consumer/shared boundaries/regressions/docs, refusal driver/results and positive lifecycle record. Viewed both1658 screenshots: the port viewer and changed actor position are visible; neither image is an exit screenshot. No game, debugger, harness, workflow CLI, tests, builds, formatter, specialist, staging or commit launched. Only file parsing, configured-root guards, archival comparison and hashing were performed. Suite834 is supplied parent evidence, not reviewer execution.

- Shared control_state enforces STOP absence, readable object-shaped active owner and supplied environment/session equality. The viewer now requires both explicit pin arguments. The1658 positive record contains non-null OMP/session pins, owner TID8672, LastInputInfo baseline319257437 and four control rereads.
- Viewer presses now supply expected HWND/PID/TID/title prefix to the shared gate. The positive run records four requested/four delivered keys, no refusals, actor[1029,1461] -> [1053,1449], alive_after:false before fallback destroy and viewer_returned:true. This supports short calculated PORT_ONLY movement and ordinary q exit, not native input/gameplay parity.
- Initial LastInputInfo failure no longer disables the check by assigning None. Default --intervene no longer explicitly restores foreground; restoration remains an opt-in probe. Prior1657 corrected-click return, one observed Button-1/wrong-PID refusal and key suppression after eligibility returns remain supported. No rerun was needed.
- The final matrix records13 negative helper cases and one admitted control. Those are genuine helper-level refusals, including isolated STOP/non-object/mismatched-owner and HWND/PID/TID/title/input-change cases. No real operator STOP was set and none is required for an isolated test.

## Original acceptance remains incomplete

1. **Workflow metadata is not the live operating mode.** tools/viewer_input_consumer.py:42-51 reads reviews/workflow-status.json and returns active_cycle/decision/revision; run_mainloop:89 merely stores it once after geometry/update. It never reads STATE's USER_AWAY_RUNTIME_ALLOWED versus USER_ACTIVE_BACKGROUND_ONLY, never evaluates a mode predicate and never refuses an error returned by _read_mode. Per-action control_state:34-86 reads no mode. Recorded null decision/revision are honest observations but do not satisfy allowed-mode admission before setup/every delivery. This is an implementation gap, not missing live STOP evidence.
2. **The matrix does not execute the retained consumer.** refusal_matrix.py imports only control_state/input_gate; each lambda calls a helper directly. It never invokes main/_run_viewer/press, observes focus/key/pointer sinks, exercises startup versus later consumer refusal, restores isolated eligibility or queues a later consumer action/cleanup. Its record_case expected parameter is unused. Disallowed/unreadable mode, missing required primary, observation failures and later control changes are not covered by these13 helper negatives. The assignment's SAME-consumer claim is therefore unsupported.
3. **Observation failures lack named terminal cleanup.** Initial last_input_tick runs before the local latch exists and can raise through run_mainloop after a root exists. During press, require_no_new_input can raise OSError from GetLastInputInfo while only ForegroundRefused is caught. Post-delivery baseline-refresh exceptions are swallowed at135-139. These are source-read failure paths, not observed failures. A snapshot read after root.update also cannot attribute every changed desktop tick specifically to owned injection; bounded ownership proof is absent. No actual unintended delivery is alleged.
4. **The operational regressions/docs remain unfinished.** tests/test_viewer_input_consumer.py unconditionally launches live Tk/focus/input modes; _owner_pins learns both expected values solely from owner.json rather than independent primary identity. The admitted-field-presence pseudo-order test remains at133-136. docs/INPUT_SAFETY.md still documents active-owner and HWND/PID-only admission, omits mandatory pins/TID/intervention details and presents an unpinned viewer command that now refuses. No per-action observed state/identity/decision trace was added: the final JSON retains one control snapshot and a reread count.
5. **Restoration proof remains key-only.** --restore-foreground still calls SetForegroundWindow after refusal at183-190. Removing it from the default intervention branch is a useful change, not proof that the consumer's complete supported interface forbids post-latch focus mutation. Restored eligibility should have been injected through observing isolated boundaries as already required.

Original acceptance1/2/4 is incomplete; positive clause3 is substantially supported but lacks the complete admission/observation join. Do not label the current retained tool generally safe or use errors:[]/suite834 as certification. Real STOP, owner, mode, primary mappings and runtime inputs were left unchanged.

## Strategic decision and successor

C151 spent ten starts across shared extraction, positive probes, documentation and individual guard additions; r2/r3/r4 repeatedly supplied helper evidence or field presence instead of the required observing consumer boundary. Another cycle named for safety completion would evade the hard ceiling. **Defer the exact residual above without changing its failed acceptance. Do not use this consumer, its focus-restoration probe or its live-desktop tests as a safe unattended driver.** A future real product dependency must account for these gaps explicitly; no new blanket authorization or user gate is introduced.

Select **RE-C152 r1/G2/N3**, baseline/review1658, next1659/review by1661, distinct outcome: a foreground-free ordinary placed-dialogue line consumer for the packaged l93_4 guardian, reusing the shared source/session/evaluator/view/delivery boundaries and existing terminal conventions. The user can read packaged phrase/replies, choose authored568, inspect carried soul_povtor=2, close/reenter/dismiss and quit in one stdin/stdout process. Explicit source-target selection is not actor admission or locomotion; no screenshot/Win32/Tk/audio/native process is required. This advances independently executable dialogue consumption, not safety recertification, guardian locomotion replay or a fixture-only substitute for C151 acceptance. Required producer and first actual subprocess use belong in the same start; candidate-before-publication and refusal/retry/state-continuity checks are dependent work, not starts per field. See the new plan's unchanged coherent acceptance.

No measured optimization baseline/proxy exists: **UNMEASURED**. Native actor/locomotion/input/RNG/session/save/world parity, G2 and the whole game remain incomplete. C150 remains CLOSED PARTIAL and its reporting acknowledged. UA-C023-ATTACH stays optional/deferred; no user-only prerequisite. LOOP, safety/ownership/STOP and model routes are unchanged.

## Modified paths — complete enumeration

- reviews/review-RE-C151-r4.md
- reviews/archive/RE-C151/task-plan-r4.md
- reviews/archive/RE-C151/iteration-reports.md
- reviews/archive/RE-C151/iteration1649-report.md
- reviews/archive/RE-C151/iteration1650-report.md
- reviews/archive/RE-C151/iteration1651-report.md
- reviews/archive/RE-C151/iteration1652-report.md
- reviews/archive/RE-C151/iteration1653-report.md
- reviews/archive/RE-C151/iteration1654-report.md
- reviews/archive/RE-C151/iteration1655-report.md
- reviews/archive/RE-C151/iteration1656-report.md
- reviews/archive/RE-C151/iteration1657-report.md
- reviews/archive/RE-C151/iteration1658-report.md
- reviews/transitions/RE-C151-r4-to-RE-C152.json — closure
- reviews/archive/RE-C151/closure.json — identical closure archive
- reviews/archive/RE-C151/reporter-inputs.json
- reviews/transitions/RE-C151-r4-to-RE-C152.pre-transition.json
- AUTONOMOUS_RE_TASK_PLAN.md
- AUTONOMOUS_RE_GLOBAL_PLAN.md — scoped prepend; prior history preserved
- AUTONOMOUS_RE_USER_ACTIONS.md
- AUTONOMOUS_RE_REPORTS.md — empty C152 header only after verified archival
- reviews/transitions/RE-C151-r4-to-RE-C152.receipt.json — ready receipt LAST

Protocol-required owner metadata/archive/reset/recovery supplements the assignment's abbreviated file allowance. No STATE, LOOP, workflow-status, RESULTS_RU, implementation, tests, evidence or run artifacts modified.

## Parent application and sole STATE/NEXT

Independently verify the actual completed bridge's role/definition/execution/usage/nonempty result; this review cannot self-certify routing. Run verify-transition with reviews/transitions/RE-C151-r4-to-RE-C152.receipt.json (not the closure JSON), align sole STATE/NEXT at Iteration1658 to C151 CLOSED PARTIAL finalr4/full1649-1658/10 starts with the corrections above, then activate C152 r1/G2/N3, baseline/review1658, cycle0/10, interval0/3, next1659/review by1661. Preserve all ten canonical COMPLETED bodies, prior cycle acknowledgements, history and136 lessons. Do not rewrite1658 evidence as though the reviewer ran a failure.

After activation, dispatch exactly one verified existing re-results-reporter @task for closed C151 using reviews/archive/RE-C151/reporter-inputs.json, supplying fresh parent-clock recorded_utc; verify the unique complete Russian block and acknowledge it before1659. No reporter for prior in-cycle revisions. Pending bridge/transition/reporting are parent gates, not requests for user assistance. No external blocker.
