# RE-C254 r5 review — 2026-11-16, Iteration2047

## Decision

**REVISE_APPROACH; same cycle/outcome, r6/G6/N3.** Five COMPLETED starts
2043–2047 retained; late2043 begin disclosed; no failed/interrupted IDs.
Final r5 interval1/3, cycle5/10, five ceiling starts remain. Baseline2042;
review_baseline2047, next2048/review by2050 before2051. No close, reset or reporter.

One concrete remaining gap: complete the already-required ordinary acceptance
boundary, not more gameplay research. Source and real trial now cover the HUD,
Player key, clock observation and reached nonempty control preparation. Do not
redo those fixes or demand a general fault matrix. Acceptance1/2 supported at
finite PORT_ONLY scope;3/4 remain partial for the specific observations below.

## Independent assessment

1. **Supported, bounded caller scope.** Test171–205 invokes the real inventory
   sink/HUD callback, W consumer and waits0.25s with stable parent clock identity
   and no timer. Boundary records inventory false, old Player2088,1566, no clock
   timer. D/V and prior source cutover retained. Inert old objects are not a
   second exposed gameplay authority; deleting them is not required. This is
   callback testing, not physical/native input or a full parent-world census.
2. **Supported PORT_ONLY.** Reviewer viewed r7 control-refusal, priest5224 and
   localized Journal pixels. Detached r7 earned/arrival/priest-close owner,
   scalars, ordered requests, root and rows equal mechanically. Exit installs
  3714,463; listing-derived priest offers568. Inventory/Journal remain text
   readouts. Source fields in boundary are expected literals, not consumed bytes.
3. **Restart/early-compose supported; control refusal only partly proved.**
   r7 now visibly reaches Button construction with old NONEMPTY choices.
   prepare_journey_panel destroys staged frame before publishing on failure
   (input_play.py:5188–5208). Test237–241 checks visible refusal/photo/widget ids.
   However fail_button (:228–232) merely disarms; tkinter.Button stays mocked
   during the caught refusal, restored only when the context exits at:236.
   Unlike compose (:269–280), exact callable is NOT restored before raise.
   No model/player snapshot brackets this fault. Retry (:244–245) redraws page
  16546 and replaces old choices BEFORE later reply play; it does not exercise
   the retained old offered callback. Do not claim full preserved-model/callback
   or pre-raise restoration proof from photo/widget-id equality alone.
   Finish this SAME one fault: restore actual constructor before raising,
   bracket affected model/player, assert exact callable at refusal, and exercise
   retained offered play before replacing those controls. Keep identical redraw
   retry and existing post-commit exit recovery, no arbitrary Tk failure matrix.
4. **PARTIAL: pre-root gate improved; root-to-cleanup envelope unfinished.**
   gated_tk (:339–341) checks before creating the real root, but returns it
   without registering cleanup. Cleanup still starts only at fake_mainloop
   (:117–119), after all play widget construction and root.focus_force
   (input_play.py:5651). Any exception before mainloop leaves owned UI outside
   cleanup; focus has no fresh gate after that setup. Root.state('zoomed')
   (:1083) also precedes mainloop. Register cleanup immediately after real root
   creation; gate actual activation/focus after waits, not just root creation.
   Entry mutation and action/capture gates are now supported. The report openly
   says deterministic gate refusal was not observed; successful admission is
   not refusal/terminal-cleanup evidence. Retain one deterministic pre-effect
   refusal (no UI/focus/action/capture), and one bounded post-create setup-failure
   cleanup observation; no actual operator-activity trial or retry loop needed.

## Corrections and operating cost

Evidence2047/report overstate immediate root cleanup and control-fault model
preservation; append corrections without rewriting canonical bodies. Evidence
11:55Z is not acquisition time; r7 boundary is05:11:56Z. R7 is a genuinely new
retained directory; preserve it and current r3, never reuse either for new runs.
Parent reports Tk1/1 21.143s and combined10/10 73.883s/default UI skip; reviewer
ran status and read-only source/artifact/hash/join checks, no game/tests/build/
research/agents/git mutation. Full suite unrun. Optimization UNMEASURED: test
runtimes are operational cost, not a performance baseline/comparison.

Repeated optimistic completion claims, not a missing producer, remain the
bottleneck. Default may fix local harness issues without another review; finish
this bounded boundary and narrow checks in one coherent iteration if possible.
No new quest/edge/schema/frontend/evaluator/driver or full-state framework.

## Executable handoff

R5 plan/REPORTS/global/actions archived verbatim before edits under
reviews/archive/RE-C254/; revision5-closure.json says cycle_closed:false.
R6 keeps original acceptance1–4, all five starts/reports and baseline2042.
Ready revision receipt LAST: reviews/transitions/RE-C254-r5-to-r6.json.
Parent verifies bridge role/definition/success/actual usage/nonempty result and
verify-revision, appends STATE/evidence corrections, aligns sole NEXT to r6/G6/N3
next2048/review by2050 before2051, then revise NOT activate. STATE remains2047;
full history/lesson high-water preserved. No closed-cycle reporter input.

C248 PARTIAL1/3,UNMET2; C252 COMPLETED PORT_ONLY; C253 BLOCKED unchanged.
Native input/landing/collision/timing/audio/world-save UNKNOWN; PORT_ONLY;
project_complete:false. No user-only prerequisite; UA-C023-ATTACH optional,
UA-OMO-VERSION fulfilled. LOOP unchanged. STOP/mode/owner/roles/sole OMP driver
unchanged; only operator clears STOP. No routing/execution claim from this label.
