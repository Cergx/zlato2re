# RE-C150 r5 FINAL review — route supported; safety acceptance incomplete at 10/10

## Decision and preserved accounting

**close_partial; acceptance_met:false; cycle_closed:true; project_complete:false.** Full cycle1639–1648, original baseline1638, final revision5/review baseline1647, ten unique starts/10, final interval1/1. COMPLETED1639/1641/1642/1643/1645/1646/1647/1648; PARTIAL1640/1644. No failed, interrupted, research-only or unfinished starts. Canonical outcomes and bodies are preserved, not retrospectively downgraded. R1–r4 were superseded revisions, not separate cycle closes. No extension is permitted.

Select **RE-C151 r1/G2/N3**, baseline/review1648, next1649, review by1651 or early on achieved outcome. This deliberately replaces the movement-to-guardian outcome with one independently useful operational capability: the retained viewer-input consumer must use the existing fail-closed safety boundary with executable refusal behavior. It does not reissue C150's guardian route under a fresh budget or claim to complete C150 later. The successful route remains evidence; C150's unmet safety acceptance remains permanently recorded.

## Independent assessment

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md; read live STATE/NEXT, LOOP, active plans/REPORTS/status/user actions, r4 review, evidence1648, retained1648 harness/status and the existing1413 intervention-gate implementation. Visually inspected1648 initial, intermediate, after_p and after_reply window screenshots. No game, debugger, foreground/input, research probe, test, build, formatter, workflow CLI, child agent, staging or commit launched. File parsing, guarded owner-artifact writes, archive byte comparisons and SHA256 verification only.

1. **Playable calculated route is supported.** Initial pre-key live Player is pixels[1029,1461]/cell[85,162], then walk_mid[85,137], stable arrival[103,122]/pixels[1245,1101]. Retained code sends Win32 keybd_event, reads Player passively and neither assigns position nor invokes movement. Invocation explicitly selects --play l93_4 --scale2; player_now's scale field itself is only an environment/default echo. Initial and intermediate images show the displayed port actor displaced. Correct the earlier status-text estimate83,162 rather than manufacture that start. Synchronous debug Player needs no invented asynchronous settled flag.

2. **The named close is visibly joined to the live reply.** after_p records page10082/current replies[10086,568]; key2 selects568. after_reply records placed_close/state_writes[['soul_povtor',2.0]], mapped status bbox[20,43,1444,21], and the window screenshot visibly displays `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2`. Reopen/dismiss continue in the same run. root-alive true->false, mainloop_returned:true and failure:null are durable; the return flag is set after main returns, not unconditionally in finally. These support the positive route and lifecycle, not missing safety branches.

3. **R5 adds useful but incomplete safeguards.** control_before_input precedes explicit lift/SetForegroundWindow and records STOP absent plus active OMP owner/session. press() now honors latched aborted/done, and foreground loss is terminal for later keys without silent reacquisition. No refusal was exercised; errors:[] does not establish refusal correctness or absence of unobserved intervention.

4. **The assignment/evidence overstates mode/owner/session enforcement.** In the complete retained live_status_capture.py:80–107, control_state reads owner/session/environment once, but only status is tested. `owner_status not in (None,'active')` accepts missing/unreadable records; session/environment are never compared to the current primary. No STATE mode read or user-intervention/LastInputInfo check exists. Later press() rereads only STOP and foreground, not owner/session/mode. The existing1413 retained driver demonstrates HWND/PID/TID/title and unowned-input checks; that source is a reuse lead, not certification of its current live-control behavior. No intervention or wrong-owner action is alleged.

5. **The unexercised startup refusal branches contain a code-order defect, not merely missing coverage.** Lines100/105 access local done before its assignment at134; flush is likewise defined only at261. [INFERENCE from the retained source] STOP-present or non-active-owner entry raises UnboundLocalError rather than recording and returning through the intended refusal/cleanup path. No branch was run by this reviewer. The startup check also does not remove the interval before first press's focus setup: press performs setup_foreground at145 before its fresh STOP read at148. All initial and later focus/input actions must use current gates, not a one-time active-owner snapshot.

6. **Preserve genuine product repairs.** 1646 fixed the off-screen/unmapped existing status label;1647 fixed affected l1_3 audio-backend/state initialization and parent-aware pack. Prior review distinguishes reported two-branch success from retained smoke.json holding only l93_4. Do not demand old checkpoint/resume recertification. Suite805 OK is the parent's last reported product verification;1648 did not rerun it and neither did this reviewer. --slice/splits are reported unchanged, not recounted here.

## Limits, bottleneck and replacement outcome

Original acceptance22/26 requires live STOP/mode/owner/session/intervention checks and exercised refusal, not just the successful guardian action. Thus full acceptance is false even though movement, visible effect and ordinary exit are supported. This is stricter than the assignment's stated gap: some gates remain absent and startup refusal is structurally broken. Do not edit evidence/history to conceal it; parent records a factual correction separately.

The repeated bottleneck is run-local input-policy drift: successful-route captures were refined across revisions while control refusal remained unexecuted. Second-anchor detours1640/1644 did not advance the selected acceptance. C151 should reuse/extract the existing gate behavior into the current retained viewer consumer, prove no-foreground/no-key refusal before any live experiment, then run one short ordinary viewer movement/visible exit with the same boundary. No controller, scheduler, new native driver, repeated full guardian walk, extra scale or corpus census. Fixtures alone are not acceptance; the actual retained consumer must use the exercised path.

Seed12345, movement/proximity and the displayed actor remain calculated PORT_ONLY, not native locomotion/input/RNG/actor-identity/session/save/world parity. Other anchors remain unproved; G2 and the whole game are incomplete. Optimization **UNMEASURED**: no matched baseline supports the earlier caching/focus-cost improvements. No user-only prerequisite; UA-C023-ATTACH remains optional/deferred. Only the operator clears the real STOP. Synthetic control observations for isolated no-input refusal checks must not create/clear the live STOP or alter live owner/mode.

## Owner artifacts and parent application

Created/modified paths (complete enumeration):

- reviews/review-RE-C150-r5.md
- reviews/archive/RE-C150/task-plan-r5.md
- reviews/archive/RE-C150/iteration-reports.md
- reviews/archive/RE-C150/iteration-reports-before-close.md
- reviews/archive/RE-C150/iteration1639-report.md
- reviews/archive/RE-C150/iteration1640-report.md
- reviews/archive/RE-C150/iteration1641-report.md
- reviews/archive/RE-C150/iteration1642-report.md
- reviews/archive/RE-C150/iteration1643-report.md
- reviews/archive/RE-C150/iteration1644-report.md
- reviews/archive/RE-C150/iteration1645-report.md
- reviews/archive/RE-C150/iteration1646-report.md
- reviews/archive/RE-C150/iteration1647-report.md
- reviews/archive/RE-C150/iteration1648-report.md
- reviews/archive/RE-C150/closure.json
- reviews/archive/RE-C150/reporter-inputs.json
- reviews/transitions/RE-C150-r5-to-RE-C151.json — closure copy, not activation receipt.
- reviews/transitions/RE-C150-r5-to-RE-C151.pre-transition.json
- AUTONOMOUS_RE_TASK_PLAN.md
- AUTONOMOUS_RE_GLOBAL_PLAN.md
- AUTONOMOUS_RE_USER_ACTIONS.md
- AUTONOMOUS_RE_REPORTS.md — reset only after verified final-plan/full-report/canonical archives.
- reviews/transitions/RE-C150-r5-to-RE-C151.receipt.json — ready receipt written LAST.

Protocol-required GLOBAL_PLAN/USER_ACTIONS/REPORTS/recovery/closure artifacts supplement the assignment's narrow enumeration; omitting them would leave the decision inapplicable. LOOP, STATE, status, RESULTS_RU, implementation, tests, evidence and earlier archives remain untouched.

Parent independently verifies the completed specialist bridge role/identity/success/usage/result, then verify-transition/activate using reviews/transitions/RE-C150-r5-to-RE-C151.receipt.json, NOT the closure JSON. Align sole STATE/NEXT at Iteration1648 to C151 r1/G2/N3, baseline/review1648,0/10,interval0/3,next1649/review by1651; remove stale current r1/N3 C150 labels. Record C150 CLOSED PARTIAL finalr5 at10/10 with the exact safety limits above, retaining all canonical COMPLETED/PARTIAL bodies and136 lessons. Preserve C149 acknowledged reporting. Dispatch exactly one verified existing @task C150 reporter with reviews/archive/RE-C150/reporter-inputs.json and fresh parent-clock recorded_utc; acknowledge before1649. Reviewer does not activate, dispatch or acknowledge. No new user authorization gate; the implementation/safety correction is autonomous work under unchanged standing boundaries.
