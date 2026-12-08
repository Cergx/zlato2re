<!-- re-plan {"cycle_id":"RE-C399","revision":1,"status":"active","type":"Real production p344 action, current-Player movement and committed close write","global_milestone":"G2","baseline_iteration":2416,"review_baseline":2416,"N":2,"latest_review":"reviews/review-RE-C398-r1.md"} -->
# RE-C399 r1 — Real production p344 action, current-Player movement and committed close write

## Outcome and accounting

RE-C398 final r1 is CLOSED PARTIAL at3/10. Canonical partial starts/reports
2414–2416, the final plan, closure and review are preserved under
`reviews/archive/RE-C398/` and `reviews/review-RE-C398-r1.md`. The seven unused
C398 ceiling starts do not transfer. Its bounded BFS and observer callback are
retained, but the ordinary production control, current-Player movement,
committed close write, full fault matrix and complete provenance remain absent.

Select RE-C399 r1/G2/N2: baseline/review baseline2416, next2417, review by2418;
cycle0/10. No failed, interrupted or unfinished start remains. Default verifies
`reviews/transitions/RE-C398-to-RE-C399.json`, aligns STATE, activates RE-C399,
then dispatches and acknowledges one C398 reporter before begin2417. Recheck
STOP/owner/workflow/reporting gates before substantive work.

## One coherent playable outcome

C395 retains the exact-T38 production handoff and installed L3_2 Player at
`L3_2_e_L3_1 (24,154,7)`. C396 retains the source-backed current-area reader for
p344 `L3_2.P344_Marvian_Podstrekatel` at `(110,85)`, page16871 and reply2803.
C398 adds `l32_target_path` and an observer-only callback, but the real Run
button/Return/R path still invokes `run_port_only_approach`; the callback resets
the Player to `path[0]` and directly assigns coordinates; reply close metadata
`podstrekatel_povtor=3.0` is not committed.

Complete one actual PORT_ONLY interaction through the real production control:
plan from the current Player, walk with ordinary steps to p344, publish the
authored page, execute reply2803 and atomically commit its exact close write.
Do not reopen the native actor tail or build a detached fixture consumer.

1. **2417 — production action, movement and effect commit.** Bind the
   target-aware action to the real Run button/Return/R path only for the exact
   installed L3_2 context. Plan from the actual current Player position, never
   overwrite it with `path[0]`, and move with `Player.step` plus blocked
   rechecks. Source-bind the close-write semantics and atomically commit exact
   `podstrekatel_povtor=3.0` in the same current-area state before publishing
   close. Preserve `item=1.0` as evaluator state unless a native contract proves
   an inventory effect. Add focused observing tests for wrong current position,
   blocked step and commit failure/rollback.
2. **2418 — actual production-widget child acceptance.** In a distinct
   background-safe mocked-mainloop OS child, invoke exact T38 and the real
   production control, walk the same current Player to p344, publish page16871,
   select reply2803 and observe the committed close write. Inject wrong
   scene/entry/current position/target/seed/text/session identity and
   missing-input faults; prove pre-mutation refusal, exact declared preservation
   and same-action valid retry. Retain before/refusal/retry/arrival snapshots,
   actual PID/argv/actions/stdout/stderr and pre/post product/test/resource
   hashes. Gate before root/Toplevel creation and every pump/wait; no foreground
   activation or physical pointer.
3. **Review by2418.** Close COMPLETED only for the real production control,
   ordinary current-Player movement, committed authored close write and complete
   refusal/retry/provenance acceptance. Otherwise close PARTIAL at the first
   absent predicate. N is a maximum, not a quota.

## Observable acceptance

- The real Run button and Return/R action invoke the target-aware path for the
  exact installed `L3_2_e_L3_1 (24,154,7)` context; unrelated contexts retain the
  existing helper or refuse.
- The path starts at the actual current Player position and targets only p344
  `(110,85)` under the existing footprint. No reset, teleport, hand-picked anchor,
  synthetic position/route/seed/save/page or native-cell-to-pixel guess.
- Movement uses `Player.step` with blocked rechecks; pan changes only the
  viewport. Wrong current position or unavailable path refuses before mutation.
- Production open publishes p344/page16871; one real widget reply selects2803
  and atomically commits exact `podstrekatel_povtor=3.0` before close publication.
  `item=1.0` is not claimed as an inventory delta.
- Wrong scene/entry/current position/target/seed/text/session identity and
  missing required inputs preserve exact declared key sets; valid same-action
  retry succeeds. A published page survives missing-input refusal.
- Distinct-child PID/argv/actions/stdout/stderr, declared snapshots and pre/post
  source/test/resource hashes are retained. PORT_ONLY and native-observed claims
  remain distinct.

## Necessary reuse and boundaries

Reuse `replay/walk_admission.py`, `replay/scene_render.py`, `replay/travel.py`,
`replay/input_play.py`, `replay/dialogue_entry.py`, `replay/placed_dialogue.py`,
`tests/test_c393_exact_edge.py`, `tests/test_c393_viewer_handoff.py`,
`tests/test_c395_destination_context.py`, `tests/test_c396_l3_2_producer.py`,
`tests/test_c398_target_path.py`, `tests/test_c398_fault_provenance.py`,
configured slot3 and packaged L3_2 resources. Reuse analyzed evidence; do not
repeat key/map scans or treat observer-callback metadata as consumer acceptance.

No native launch, debugger, instrumentation, UAC wait, new save schema,
generalized travel, second dialogue driver, native parity claim, P55/Vega/Konal,
quest/Diary installation, commerce, combat, protected-root change or speculative
optimization. User assistance is not currently required. Immediate safety stop
remains authoritative. Early review is allowed only for achieved acceptance,
decisive path/source refutation, materially invalidated scope, necessary
protected-file change or repeated equivalent failures with no useful in-plan
alternative.

Latest review: `reviews/review-RE-C398-r1.md`. G2/G4 remain PARTIAL;
`project_complete:false`. Optimization is UNMEASURED.
