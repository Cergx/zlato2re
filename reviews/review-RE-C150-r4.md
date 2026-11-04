# RE-C150 r4 review — visible effect repaired; existing input safety still incomplete

## Executable decision and accounting

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.** Select **RE-C150 r5/G2/N1**, original baseline1638, review baseline1647, next1648. Preserve all nine starts1639–1647 and canonical outcomes COMPLETED/PARTIAL/COMPLETED/COMPLETED/COMPLETED/PARTIAL/COMPLETED/COMPLETED/COMPLETED. No failed, interrupted, research-only or unfinished starts. The r4 interval consumed **two of N3**, not three; this is an early achieved-outcome review request, not an exhausted interval. Exactly one start remains before the hard ceiling10. Review after1648 must close honestly and select the next useful outcome; no further extension or renamed residual.

The assignment's assertion that every r3 demand is met is contradicted by the retained input harness and startup record. Two real product repairs are useful and remain accepted as progress. Neither a suite result nor the visible status repair removes the already-written safety boundary.

## Independent assessment

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly; read live STATE/NEXT, LOOP, plans, REPORTS/status/user actions, r3 review, evidence1646/1647, both retained harnesses and JSONs. Inspected actual product startup/layout/placed-entry code and synchronous Player.step. Visually inspected1646 window-walk_mid.png, window-after_p.png and window-after_reply.png. No runtime, input, game, debugger, test, build, formatter, workflow CLI, agent, staging or commit launched. Owner-artifact operations are parsing, guarded file writes and hashing only.

1. **The named effect is now visibly present.** window-after_reply.png displays `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2` across its top. status.json joins it to mapped bbox[20,43,1444,21] and the live placed_close/state_writes[['soul_povtor',2.0]]. after_p visibly offers two replies and records current keys[10086,568]; real key2 selects current568. Product input_play.py:1190–1209 now packs the existing status before the scene when they share a parent, otherwise within its own details parent. This is a genuine layout correction, not an overlay or replacement consumer. The historical measurement establishes the reported off-screen configuration, not a universal claim about every possible screen/window size.

2. **Movement and continuation remain genuine calculated PORT_ONLY behavior.** The harness observes Player and sends Win32 keybd_event rather than assigning position or calling movement directly. walk_mid is cell[85,137], arrival[103,122] at pixels[1245,1101]; later page/reply phases retain those pixels. Player.step changes coordinates synchronously and has no asynchronous route/settled flag. Stable arrival across later samples plus successful current-position page entry supports settled debug-player arrival; do not invent an RL_5 movement-state requirement for this path. The screenshots show actor displacement and dialogue. Reopen/dismiss, root-alive true->false and failure:null are durable. The exit flag is now set after input_play.main returns (or SystemExit), not unconditionally in finally; strictly it records top-level normal/SystemExit completion, not a separately instrumented old_mainloop return. No additional exit-only iteration is justified.

3. **Configured level/scale is now explicit; actual startup position is still absent.** The retained invocation passes --play l93_4 --scale2, and startup metadata records those choices. player_now's scale is an environment/default echo, not an independently read local, but the explicit invocation supports the declared configuration. There is no phase before the first key; the first cell is still[85,162], and walk_mid begins at tick20. A final metadata object named startup does not observe configured player coordinates before input. Record the actual configured start and initial live player/pixels once in the joined route; do not relocate the actor to satisfy a historical coordinate.

4. **The existing input-safety contract remains incomplete.** live_status_capture.py:83–127 checks foreground and STOP, and no longer reacquires focus after a failed foreground comparison. However, first setup_foreground runs at106–108 **before** STOP at109–113. The complete script has no live mode, owner/session or user-intervention checks. Further, press() never checks its latched aborted flag: walk_tick checks it, but step_p/step_two/step_reopen/step_quit can call press again after a refusal. A foreign foreground can therefore be temporarily refused and a later action delivered if that foreground returns. errors:[] proves only that the two implemented refusal conditions did not record a failure; it proves neither the missing gates nor abort-on-intervention. No intervention or foreign-window delivery is claimed to have occurred. Reuse the existing fully gated driver before any next foreground action, including initial setup; latch refusal across all phases, then perform owned non-input cleanup without focus recovery.

5. **1647 fixes a real affected-branch startup defect.** Product code builds the audio backend before state and now assigns it only after the dict exists; the previous write ordering is removed. The reported l1_3 startup failure and successful repair are accepted observations. Both-branch success is reported in the canonical body/evidence; retained smoke.json contains only the last l93_4 result (opened:true, exception:null,19 children), because smoke_branches.py overwrites one filename per invocation. Distinguish that retention limit from a failed l1_3 run; do not demand old-cycle checkpoint/resume recertification. Future multi-branch observations should use separate outputs within their same useful run, not a new capture-only start.

## Remaining coherent work and operational assessment

One joined1648 completion of the SAME original outcome: correct/reuse the live gates before foreground setup and every action; make refusal terminal for input; capture pre-input configured/live start; retain intermediate/stable arrival, current10082/568, the already-repaired visible named effect, reopen/dismiss and durable clean exit. Keep passive observation passive and the existing product controls. No new controller, pathfinder, second anchor, subsystem, corpus census, extra scale or suite-only start. Product changes only for a demonstrated failure encountered on that path.

The bottleneck is repeated partial integration of the observer and safety contract, not an established locomotion/evaluator defect.1646/1647 also show why actual viewer startup matters: suite805 and --slice did not reach either live product defect. Preserve those reported checks without rerunning them here. Caching gc inspection and reducing focus setup have no matched performance baseline: **optimization UNMEASURED**. Native locomotion/input/RNG/session/save/world parity, other live anchors and whole-project completion remain unclaimed. Seed12345 is PORT_ONLY. No user-only prerequisite; UA-C023-ATTACH remains optional/deferred. LOOP and operator STOP policy remain unchanged.

## Owner artifacts and parent application

Every created/modified path:

- reviews/review-RE-C150-r4.md
- reviews/archive/RE-C150/task-plan-r4.md — byte-identical final r4 plan.
- reviews/archive/RE-C150/iteration-reports-before-r5.md — byte-identical full REPORTS, all nine canonical starts/bodies.
- reviews/archive/RE-C150/revision4-closure.json — superseded revision only, cycle_closed:false.
- reviews/transitions/RE-C150-r4-to-r5.pre-revision.json — verified archive recovery before replacement.
- AUTONOMOUS_RE_TASK_PLAN.md — r5/N1, same outcome and original acceptance.
- AUTONOMOUS_RE_GLOBAL_PLAN.md — current decision prepended; history retained.
- AUTONOMOUS_RE_USER_ACTIONS.md — concise Russian advice and unresolved IDs.
- AUTONOMOUS_RE_REPORTS.md — metadata/interpretation only, no canonical body change or reset.
- reviews/transitions/RE-C150-r4-to-r5.json — ready revision receipt LAST.

The protocol-required owner surfaces supplement the assignment's narrow write enumeration, as in the prior revision; otherwise the executable decision cannot be applied. STATE/status/RESULTS_RU/LOOP/product/tests/evidence and older archives remain unchanged. No genuine cycle closure or closed-cycle reporter input is produced.

Parent independently verifies the completed bridge role/identity/usage/result, then verify-revision/revise with reviews/transitions/RE-C150-r4-to-r5.json, **not activate**. Align the sole STATE/NEXT at Iteration1647 to RE-C150 r5/G2/N1, original baseline1638/review1647, nine starts/10, interval0/1, next1648/review after1648 at10/10. Correct stale r1 and interval3/3 labels, retain both new product repairs and the visible effect, and state the remaining safety/pre-input-start limits rather than full acceptance. Preserve every outcome/history/lesson and C149 acknowledged reporting. No reporter on this in-cycle revision. Application remains parent-owned and pending until verified.
