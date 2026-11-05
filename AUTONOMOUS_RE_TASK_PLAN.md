<!-- re-plan {"cycle_id":"RE-C154","revision":2,"status":"active","type":"foreground-free whole ordinary suite admission and truthful skipped execution reporting","global_milestone":"G6","baseline_iteration":1678,"review_baseline":1681,"N":3,"latest_review":"reviews/review-RE-C154-r1.md"} -->

# RE-C154 r2 — finish the same foreground-free ordinary verification route

## Coherent outcome and accounting

The ordinary `python tests/run_all.py` route, without explicit live-desktop opt-in, must execute its deterministic checks without creating Tk windows, focusing windows, injecting input, capturing the desktop or changing shared STOP/owner/mode state. Preserve useful offline control-refusal coverage. Live-desktop acceptance remains explicitly opt-in and is never reported as passed when skipped or refused.

RE-C154 r2/G6/N3; original baseline1678, review baseline1681; preserve three canonical COMPLETED starts1679–1681, cycle3/10, new interval0/3, next1682, mandatory review by1684 or early on achieved outcome. N is a checkpoint ceiling, not a quota. All failed/interrupted starts count; hard maximum10. No cycle close, successor cycle, REPORTS reset, activation or closed-cycle reporter.

C150/C151/C152/C153 remain CLOSED PARTIAL with their prior reporting/history intact. C153's checkpoint identity/source-restoration/child-fault/finite-envelope obligations remain deferred and unaccepted, not renamed successor tasks. This cycle adds independently useful verification safety, not whole-game or live-input fidelity.

## Demonstrated dependency and necessary reuse

R1 replaced the unguarded consumer `_run('refuse')` case, added isolated behavioral refusals and an admitted-looking failing-Tk positive control, and measured six pre-spawn skips through the direct module and `run_all.run('test_viewer_input_consumer.py')`. Opt-in selection and STOP refusal are supported. Preserve these results, all starts and canonical report bodies.

The declared outcome is the WHOLE ordinary command, not just that module. Known remaining dependency: `tests/test_save_r2_legs.py` unconditionally creates `tkinter.Tk()` before withdrawing it; the ordinary runner discovers it. The narrow observer never invokes the full runner loop, patches only one separate WinDLL instance, lacks a capture sink and mode/config pins, and records its wrapper PID rather than the inner runner child. `run_all.py` normally suppresses skip details and counts skips in its green total. Do not rerun the known unguarded path to reproduce these facts.

Reuse `ZLATO2RE_LIVE_DESKTOP`, existing unittest/subprocess output conventions, `automation.control_state`, `automation.input_gate`, host-path guards and the retained narrow observer. Keep real-widget checks opt-in before setup and preserve deterministic offline source/refusal coverage. No second runner, controller, permission API or generic interception framework.

## Dependent work and actual intended-consumer verification

1. Contain all known ordinary-suite Tk setup before any unguarded full run: separate deterministic source/refusal checks from real-widget Treeview checks; the latter opt in and skip before root creation. Inspect remaining discovered modules for the same side-effect boundary, repairing only demonstrated leaks in their owning layer. Preserve useful offline coverage; remove redundant copied/wiring assertions rather than turning them into purported GUI proof. Do not lower floors to hide lost checks.
2. Repair the existing run-local observer at the actual process-local Tk/focus/input/capture boundaries. Patching one WinDLL object's attributes does not establish interception of separately constructed consumer objects. Use failing sinks and independently effective positive controls for each observed boundary, stopping before any real operation. Record attempts independently of caught exceptions. Exercise isolated admitted-looking and missing/malformed/refused controls without touching real STOP/owner/mode; no product interception framework.
3. In the same connected implementation/verification stage, make ordinary runner output distinguish executed passes from skips while preserving failure propagation. Exercise the actual `python tests/run_all.py` discovery/main-loop/subprocess route with opt-in absent under the safe observer; retain actual child identities/argv/environment/stdout/stderr/exits and executed/skipped totals. Verify result propagation, finite pre/post real owner/STOP/mode/config/product pins and meaningful offline work. Update affected docs/regressions in that stage. Do not replace whole-command verification with another `run_all.run(one_file)` wrapper, aggregate green count, floor assertion or source-text test.

Local observer/query repair stays in-plan. Bundle producer/consumer repair with immediate actual command use; no start solely for a field, floor, opt-in recount or suite total. Review early once the unchanged outcome is achieved.

## Observable acceptance

1. Without `ZLATO2RE_LIVE_DESKTOP=1`, the affected ordinary module and its actual suite-runner child perform no Tk-window creation, focus, injected input or desktop capture, including when isolated controls look admissible. Desktop skips occur before live child/setup; skipped cases are not passes.
2. Offline controls exercise meaningful refusal behavior for missing/malformed/refused controls with isolated files and zero real desktop operations; they remain deterministic regardless of the current real primary owner or foreground. No shared control record, STOP marker or operating mode is rewritten.
3. The ordinary runner's observed child execution and result agree with the module run; deterministic checks still execute, subprocess failures propagate, and output distinguishes live skips from executed passes. The proof observes actual attempted side effects, not source text, field presence, a mocked successful consumer or test-count floors.
4. Explicit live opt-in is still recognized at the existing admission boundary, but it does not bypass runtime mode/STOP/owner/foreground/intervention checks. Exercise this selection only with isolated/failing desktop sinks in this cycle. No real-input safety recertification, movement or native behavior claim is required or permitted by a green background suite.

## Full-command interpretation, boundaries and review

The four original numbered acceptance groups above remain verbatim. They are necessary but not a waiver of the coherent whole-command outcome: a withdrawn Tk root still violates it; the ordinary command must visibly distinguish skipped live checks from executed passes. Deliberate failing-sink positive controls are recorded separately from the zero REAL window/focus/input/capture claim. Do not report skipped/refused live acceptance as passed.

Foreground-free work only: no real Tk window, SetForegroundWindow, injected input, desktop capture, game/DXWnd/debugger/audio launch, native-memory change or unrelated termination. Use isolated project-local fixtures and existing root guards; authoritative/legacy roots immutable. No owner transfer, STOP clearing, workflow-policy or specialist-route change, new driver, C151 real-input recertification, C153 checkpoint completion or new game subsystem.

Review by1684 or early on achieved outcome, materially invalidated scope, necessary protected-policy edit or repeated equivalent failures without useful in-plan alternatives. Shared STOP/pause/ownership/accounting/reporting gates unchanged; only operator clears STOP. No user-only prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled. Optimization UNMEASURED; whole project incomplete.

## Handoff

Review `reviews/review-RE-C154-r1.md`: revise_approach, acceptance_met:false, cycle_closed:false. Verbatim r1 plan/pre-revision REPORTS and revision-only disposition `reviews/archive/RE-C154/`; recovery `reviews/transitions/RE-C154-r1-to-r2.pre-revision.json`; ready REVISION receipt LAST `reviews/transitions/RE-C154-r1-to-r2.json`. No closed-cycle reporter inputs.

Parent independently verifies completed authentic bridge role/identity/success/usage/result, then verify-revision/revise with that receipt (NOT verify-transition/activate). Align sole STATE/NEXT at1681 to RE-C154 r2/G6/N3, original baseline1678/review1681, cycle3/10, interval0/3, next1682/by1684; remove the stale leading C153 r1 checkpoint target while preserving factual history/all136 lessons. Correct overclaims separately from canonical COMPLETED reports. Run begin1682 only after revision/common gates pass. Reviewer does not alter STATE/status, activate, start RE, run tests or commit. LOOP unchanged.
