# RE-C151 r2 review — real consumer progressed; original safety acceptance remains incomplete

## Decision and accounting

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.** Preserve RE-C151, original baseline1648 and every canonical COMPLETED start/body1649–1654. Six unique starts/10; r2 interval3/3. No partial/failed/interrupted/research-only/unfinished starts. Select **r3/G2/N3**, review baseline1654, new interval0/3, next1655, mandatory review by1657 (then9/10) or early on achieved outcome. No cycle rename, REPORTS reset, activation or reporter.

The assignment says every r1 gap is closed. The inspected source contradicts that assertion on requirements explicitly retained in r2 sections Required inputs and Observable acceptance. Closing COMPLETED would silently narrow the selected outcome. Remaining work is a bounded extension of the same consumer, not a new subsystem or user-only prerequisite.

## Independently supported behavior

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly, live STATE/NEXT, LOOP, plans/REPORTS/status/user actions, r1 review/receipt and assigned evidence1652–1654. Inspected current shared boundaries, retained consumer/tests/docs, affected click return, historical viewer harness and the prescribed1413 identity/intervention pattern. Read both gate JSON records and visually inspected both1653 frames. No game, debugger, harness, tests, builds, formatter, workflow CLI, agent, staging or commit launched. File parsing, protected-root checks, archival byte comparisons and hashes only.

- The retained tool now really calls input_play.main(['--play','l93_4','--scale','2']). Its press() rereads controls before each delivered/requested key and terminally latches ControlRefused/ForegroundRefused. This fixes the blank-window-only positive route and missing foreground-refusal latch.
- runs/iteration1652-c151/gate-viewer.json records3 requested/2 delivered, three control rereads, a genuine owned-secondary-window foreground refusal on Up and suppressed q. alive_after:true is expected before owned non-input cleanup in this refusal run. This proves foreground-loss suppression, not real user-input detection or suppression after eligibility recovery: the tool never restores eligibility before the queued q.
- runs/iteration1653-c151/gate-viewer.json records4 requested/4 delivered, four rereads, positions[1029,1461]→[1053,1449], no refusal, alive_after:false and viewer_returned:true. The frame pair visibly changes the actor at the lower-left. The reported9582-pixel thresholded diff is evidence-reported, not recomputed here. Frames are before/after movement, not after exit. q delivery plus the pre-cleanup root-death observation supports ordinary exit; viewer_returned alone would not, since SystemExit is also accepted and root.destroy runs unconditionally afterward.
- automation/render_capture.py:228–229 now returns game_pid rather than the deleted owner.value. Both input callers still share require_foreground. The historical viewer_short.py initializes done/flush before its startup refusal block. These are source-confirmed repairs; no isolated execution of the affected click return/startup refusal is supplied in the assigned evidence, and the selected tests search yielded no click-caller coverage. Do not promote suite822 into that proof.
- docs/INPUT_SAFETY.md usefully distinguishes PORT viewer from native game and throwaway STOP probes from a live operator STOP. Reported suite822/focused5 are parent results, not reviewer-run results. No native gameplay or new gameplay capability is established by this safety cycle.

## Material acceptance gaps — unchanged requirements, not new scope

1. **Mode and selected-primary binding are still absent.** automation/control_state.py:34–68 reads only STOP and owner file/status/session/environment, then admits any readable active owner. It reads no STATE mode and compares neither session nor environment to an independently supplied actual primary identity. Re-reading that predicate four times cannot reject a foreign active owner or USER_ACTIVE_BACKGROUND_ONLY. Current tools/viewer_input_consumer.py supplies no expected primary context. This directly misses r2 required inputs2 and acceptance1.
2. **Malformed owner shape still escapes the refusal boundary.** json.loads is caught, but owner.get at control_state.py:50–52 is outside that catch and has no object-shape check. [INFERENCE from source: valid JSON null/list/scalar raises instead of recording a named ControlRefused and owned cleanup.] The r2 plan explicitly required this case. No unsafe runtime reproduction is needed to justify repair.
3. **Target/intervention identity remains HWND/PID only.** input_gate.py:31–54 checks foreground HWND and optional PID; it does not compare expected TID/title. The retained viewer has no LastInputInfo read, no owned-input baseline and no detection of unowned input while the same viewer remains foreground. An owned secondary-window focus loss is not evidence for these absent checks. Reuse the already prescribed1413 pattern; no new permission layer is required.
4. **The required same-consumer isolated refusal matrix is not delivered.** Current tests launch live subprocesses with actual desktop mutation; they do not inject startup/later STOP, missing/unreadable/inactive/foreign owner, disallowed mode, identity changes or unowned input through the retained consumer with observing focus/input sinks. The method named control-before-window only asserts that an admitted record contains owner and has no refusal; it cannot establish order. The1650 helper-only probe remains intermediate. The live latch test suppresses q while foreground stays foreign, not after eligibility returns. Correctly refusing all of these without changing real operator records remains necessary acceptance2.
5. **Pre-foreground observations and evidence are incomplete.** main() checks the narrow control predicate before viewer creation, but _run_viewer.run_mainloop() performs root.geometry/root.update before its next control read; the press path retains only a reread count, not each observed control value/decision. No complete mode/primary/intervention gate guards the setup. Do not treat absence of an explicit SetForegroundWindow call in positive viewer mode as proof that creating/updating the Tk window cannot change foreground.

The safety risk is concrete: same-HWND user activity or a changed active primary/mode can pass the current predicate. No unintended delivery is alleged; successful positive runs cannot prove an absent guard.

## Executable approach and proportional verification

Finish this SAME retained consumer and shared boundary, using the actual current primary as required input and1413's HWND/PID/TID/title plus LastInputInfo pattern. Initialize cleanup/latch before admission, guard setup and every action, catch malformed observations, record per-action values/reasons and update owned-input baseline only for owned delivery. Isolate real observation/input adapters just enough to exercise the current consumer without desktop side effects; no second policy/controller.

In one grouped verification pass execute startup and later refusal cases with sinks that observe any attempted focus/key/pointer action, then restore eligibility and queue another action to prove terminal suppression. Retain consumer-visible behavioral regressions; delete the admitted-field-presence test rather than re-pin it. Live-desktop subprocess scenarios belong to an explicitly gated smoke, not a full-suite path that can steal foreground during background-only work. Exercise the corrected click caller with isolated Win32 sinks and observe its coordinates/owner_pid return; no native launch. Then one short real viewer walk/q through the finished boundary with state/pixels, root death and successful return, only after live gates permit it. No guardian recapture, second scale, corpus sweep or documentation-only start.

R2's first start integrated real behavior;1653 added useful missing pixels;1654 separately documented an already incomplete contract. Avoid consuming another start per field/document. Bundle required-input producers, caller repair, supported implementation and observing verification into coherent milestones. Optimization UNMEASURED: no matched baseline. C150 remains CLOSED PARTIAL and acknowledged; native parity, G2 and whole game remain incomplete. UA-C023-ATTACH stays optional/deferred; no user-only blocker.

## Modified paths — complete enumeration

- reviews/review-RE-C151-r2.md
- reviews/archive/RE-C151/task-plan-r2.md
- reviews/archive/RE-C151/iteration-reports-before-r3.md
- reviews/archive/RE-C151/revision2-closure.json
- reviews/transitions/RE-C151-r2-to-r3.pre-revision.json
- AUTONOMOUS_RE_TASK_PLAN.md
- AUTONOMOUS_RE_GLOBAL_PLAN.md — scoped prepend, prior history preserved
- AUTONOMOUS_RE_USER_ACTIONS.md
- AUTONOMOUS_RE_REPORTS.md — metadata/correction only; six canonical starts/bodies unchanged
- reviews/transitions/RE-C151-r2-to-r3.json — ready revision receipt written LAST

Protocol-required owner metadata, archives and recovery supplement the assignment's abbreviated r3-plan/receipt allowance. No product, tests, evidence, STATE, LOOP, status or RESULTS_RU edits. No cycle closure or closed-cycle reporter inputs.

## Parent application and precise STATE/NEXT alignment

Verify authentic completed bridge role/definition/success/actual usage/nonempty result independently; this review does not self-certify role execution. Run verify-revision on reviews/transitions/RE-C151-r2-to-r3.json, align the sole STATE/NEXT at Iteration1654 to RE-C151 r3/G2/N3, baseline1648/review1654, cycle6/10, interval0/3, next1655/review by1657, then revise. Preserve all six canonical COMPLETED outcomes,136 lessons/history and prior reporting acknowledgements. Correct factual claims of full safety closure using the exact remaining gaps above, without rewriting historical evidence/reports. Do not activate/reset/dispatch reporter. No external blocker; parent verification/application remains required before continuation.
