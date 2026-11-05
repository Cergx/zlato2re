<!-- re-plan {"cycle_id":"RE-C154","revision":1,"status":"active","type":"foreground-free ordinary suite admission and isolated desktop-test refusal coverage","global_milestone":"G6","baseline_iteration":1678,"review_baseline":1678,"N":3,"latest_review":"reviews/review-RE-C153-r4.md"} -->

# RE-C154 r1 — make the ordinary verification route safe without desktop admission

## Coherent outcome and accounting

The ordinary `python tests/run_all.py` route, without explicit live-desktop opt-in, must execute its deterministic checks without creating Tk windows, focusing windows, injecting input, capturing the desktop or changing shared STOP/owner/mode state. Preserve useful offline control-refusal coverage. Live-desktop acceptance remains explicitly opt-in and is never reported as passed when skipped or refused.

RE-C154 r1/G6/N3; baseline and review baseline1678; cycle0/10, interval0/3, first1679, mandatory review by1681 or early on achieved outcome. N is a checkpoint budget, not three manufactured starts. Hard maximum10 includes failed/interrupted starts. This is a bounded verification-admission repair enabling safe integration work, not whole-game fidelity completion.

RE-C153 is CLOSED PARTIAL finalr4 at10/10 starts1669–1678. Its ten canonical COMPLETED outcomes, raw REPORTS, final plan and body hashes are archived. Do not reopen it, add an eleventh start or rename its unaccepted checkpoint identity/source-recovery/child-fault obligations. C150/C151/C152 remain CLOSED PARTIAL. C153 reporting must be verified and acknowledged before1679.

## Demonstrated dependency and necessary reuse

`tests/test_viewer_input_consumer.py` gates six live cases with `_requires_live_desktop`, but `test_the_control_state_is_read_before_any_window_is_created` still calls `_run('refuse')` without the gate. Its assertions inspect owner fields, not ordering or absence of desktop work. `tests/run_all.py` discovers and launches that module in an ordinary child. An active owner can therefore admit this path; six skips do not establish background safety.

Reuse the existing `ZLATO2RE_LIVE_DESKTOP` opt-in, `automation.control_state`, `automation.input_gate`, retained consumer and existing unittest/subprocess conventions. Read the actual side-effect entrypoints before editing. Keep test-output paths inside resolved project_root; isolate control fixtures from the real STOP/owner/mode. Do not build another runner, controller, permission API or generic interception framework.

## Dependent work and actual intended-consumer verification

1. Follow the ordinary runner through the affected module to the actual Tk/focus/input/capture entrypoints and their required control producers. Replace the field-presence/order-named test with meaningful isolated refusal behavior or remove it if redundant. Ensure all genuinely desktop-dependent cases skip BEFORE spawning their live child or doing desktop setup; preserve deterministic offline refusal checks.
2. In the same implementation stage, run the affected module through its real unittest entrypoint with live opt-in absent and independently supplied isolated controls covering admitted-looking, missing/malformed and refused states. Observe attempted desktop boundaries with failing sinks before any real operation, not after a window appears. Require zero window/focus/input/capture operations, named skips/refusals, and unchanged real control files. A narrow run-local observation/ablation may show the old unguarded call is detected without ever executing it on the desktop; do not run the known unsafe original path to reproduce it.
3. Exercise the actual `tests/run_all.py` subprocess route without live opt-in, after the affected module is safe. Retain argv/PIDs/environment selection/stdout/stderr/exits, skipped versus executed counts and finite pre/post shared-control/product pins. Prove the guard reaches the module in its child process, rather than inspecting decorator text or relying on a green aggregate. Update affected docs and behavioral regressions; do not change floor counts just to produce a green total.

These are connected dependencies, not separate field/test/floor/suite milestones. Local query/harness repair stays in-plan without a review. Do not run the existing unsafe unconditional suite before its actual side-effect boundary is contained.

## Observable acceptance

1. Without `ZLATO2RE_LIVE_DESKTOP=1`, the affected ordinary module and its actual suite-runner child perform no Tk-window creation, focus, injected input or desktop capture, including when isolated controls look admissible. Desktop skips occur before live child/setup; skipped cases are not passes.
2. Offline controls exercise meaningful refusal behavior for missing/malformed/refused controls with isolated files and zero real desktop operations; they remain deterministic regardless of the current real primary owner or foreground. No shared control record, STOP marker or operating mode is rewritten.
3. The ordinary runner's observed child execution and result agree with the module run; deterministic checks still execute, subprocess failures propagate, and output distinguishes live skips from executed passes. The proof observes actual attempted side effects, not source text, field presence, a mocked successful consumer or test-count floors.
4. Explicit live opt-in is still recognized at the existing admission boundary, but it does not bypass runtime mode/STOP/owner/foreground/intervention checks. Exercise this selection only with isolated/failing desktop sinks in this cycle. No real-input safety recertification, movement or native behavior claim is required or permitted by a green background suite.

## Boundaries and review

Foreground-free work only: no real Tk window, SetForegroundWindow, SendInput, capture, game/DXWnd/debugger/audio launch, native memory change or unrelated termination. Use project-local isolated controls/run outputs and existing root guards; authoritative/legacy roots remain immutable. No owner transfer, STOP clearing, workflow-policy change, new driver or specialist-route changes. If a test requires the actual desktop, leave it explicitly opt-in/skipped rather than acquiring the desktop for this cycle.

C153 persistence, fifteen-dimensional comparison, module path guard, guardian admission, in-process handler fault and joined writer/reader record are inherited, not recertified. Its consumed-snapshot completeness, actual game-source restoration, child fault and immutable input/product envelope remain deferred and explicitly unaccepted. Do not expand to viewer checkpoint UI, arbitrary NPCs, active-page continuation or native saves/world parity. Optimization UNMEASURED.

Review by1681 or early on achieved outcome, materially invalidated scope, necessary protected-policy edit or repeated equivalent failures without a useful in-plan alternative. Shared STOP/pause/ownership/accounting/reporting gates remain unchanged; only the operator clears STOP. No user-only prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.

## Handoff

Latest review `reviews/review-RE-C153-r4.md`: close_partial, acceptance_met:false, cycle_closed:true, project_complete:false. Closure `reviews/transitions/RE-C153-r4-to-RE-C154.json`; ready receipt LAST `reviews/transitions/RE-C153-r4-to-RE-C154.receipt.json`; recovery `.pre-transition.json`; archives and closed-cycle reporter inputs `reviews/archive/RE-C153/`.

Parent verifies authentic completed bridge role/identity/success/usage/result, then verify-transition/activate using the `.receipt.json`, not the closure. Align sole STATE/NEXT at1678 to RE-C154 r1/G6/N3 baseline/review1678, cycle0/10, interval0/3, next1679/review by1681. Dispatch exactly one verified C153 `@task` reporter after activation with fresh parent-clock recorded_utc and acknowledge it before1679. Preserve all canonical bodies/history/136 lessons; use `accounting-recovery.json` for the raw1677/1678 marker anomaly. Reviewer does not alter STATE/status, activate, start RE, run tests or commit.
