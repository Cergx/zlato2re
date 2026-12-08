<!-- re-plan {"cycle_id":"RE-C395","revision":2,"status":"active","type":"Post-T38 L3_2 destination control context and production-widget acceptance","global_milestone":"G2","baseline_iteration":2406,"review_baseline":2407,"N":1,"latest_review":"reviews/review-RE-C395-r1.md"} -->
# RE-C395 r2 — Final post-T38 destination control acceptance

## Outcome and accounting

RE-C395 r1 is superseded, not closed. Canonical partial start/report2407 is
preserved in `reviews/archive/RE-C395/iteration-reports-r1.md`; the superseded
plan and revision disposition are `reviews/archive/RE-C395/task-plan-r1.md` and
`reviews/archive/RE-C395/revision-r1-to-r2.json`.

Keep baseline2406 and set review baseline2407. **N1: start2408 only; review by
2408.** Cycle accounting1/10. Default verifies
`reviews/transitions/RE-C395-r1-to-r2.json`, aligns STATE, then applies `revise`.
No reporter, REPORTS reset, cycle closure or rename. Recheck STOP/owner/workflow
gates before substantive work.

## One coherent playable outcome

R1 installed the exact PORT_ONLY T38 destination scene/Player at
`L3_2_e_L3_1 (24,154,7)`, cleared stale L3_1 approach seed/text, resolved L3_2
heuristic approach context or cleared it, and added `PORT_INSTALL_OBSERVER`.
The recorded real-callback test observed L3_2, entry, non-null Player and actor
coordinates; 14 tests passed in8.844s. No native T38 behavior was observed.

The destination control boundary is not accepted yet. Movement/pan and a stale
current-area gesture have not been driven through the production widget.
`person_count > 0` is not exact population preservation. `open_placed_here`
still reads RL_5 save/session inputs after the production scene becomes L3_2;
that source/caller gap must be bound to supported L3_2 inputs or refused before
mutation. Native T38 receiver/hit-test/handoff/arrival remain unobserved.

Use the single remaining start to finish the destination dialogue guard/binding
and prove one usable post-handoff control boundary through the actual production
widget. Ordinary movement/pan must consume the installed Player/current viewport;
destination approach/dialogue must use current-area context or refuse before
mutation.

1. **2408 — destination guard plus actual consumer acceptance.** In a distinct
   background-safe mocked-mainloop child, invoke the real T38 button and retain
   stale-trigger refusal/same-button valid retry. Directly observe installed
   L3_2 scene/Player and exact entry. Exercise ordinary movement and pan with
   exact before/after positions; pan must not move the Player. Drive destination
   approach/dialogue with supported current-L3_2 inputs or an explicit
   pre-mutation refusal. Inject stale L3_1 seed/text/session input and prove no
   cross-area teleport, page or state delta. Retain complete
   before/refusal/retry/arrival snapshots over declared key sets, actual
   PID/argv/actions/streams and pre/post product/test/resource hashes. Gate
   before root/Toplevel creation and every pump/wait; foreground activation APIs
   and physical pointer input remain forbidden.
2. **Review at2408.** Close COMPLETED only for the installed post-T38 control
   context and intended-consumer proof. If a required destination predicate is
   absent, close PARTIAL at that predicate; do not manufacture a third start.

## Observable acceptance

- The real production callback installs exact L3_2 scene and non-null supported
  Player at `(24,154,7)`; the verifier observes that installed state, not only a
  separately captured helper result.
- Ordinary movement changes that same Player; pan changes the current viewport
  without moving the Player. Exact before/after positions and scene identity are
  retained.
- Destination approach/dialogue uses supported current-L3_2 context when
  available. Otherwise it refuses before mutation with a readable current-area
  diagnostic; it must not silently consume RL_5 save/session inputs.
- Stale L3_1 seed/text/session-input injection cannot teleport the Player, open a
  cross-area page or change committed state. Valid same-action retry preserves
  intended state.
- Stale T38 trigger refusal occurs before installation with retained pre-install
  state; same-button retry installs once. Complete represented session/actor/
  context snapshots and source/resource/process pins are retained.
- No native parity is inferred from this PORT_ONLY result.

## Necessary reuse and boundaries

Reuse `tests/test_c395_destination_context.py`, `tests/test_c393_viewer_handoff.py`,
`tests/test_c393_exact_edge.py`, `tests/test_travel.py`, `replay/travel.py`,
`replay/input_play.py`, existing mock-mainloop/widget-child patterns and packaged
L3_2 resources. Do not create a second travel driver or treat helper-only
assertions as consumer acceptance.

No native game/DXWnd/Procmon launch, UAC wait, foreground activation, physical
pointer, new save schema, generalized travel, native parity, P55/Vega/Konal,
quest/Diary installation, commerce, combat or speculative optimization. Protected
roots remain immutable. User assistance is not required. Immediate safety stop
remains authoritative. Early review is allowed only for achieved acceptance,
decisive source refutation, materially invalidated scope, necessary protected-file
change or repeated equivalent failures with no useful in-plan alternative.

Latest review: `reviews/review-RE-C395-r1.md`. G2/G4 remain PARTIAL.
