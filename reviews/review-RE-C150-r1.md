# RE-C150 r1 interval review — revise the input method, retain the outcome

## Decision

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.** RE-C150 remains open. Select r2/G2/N3, original baseline1638, review baseline1641, next1642, review after1644 at latest; 3/10 starts already consumed. Preserve canonical 1639 COMPLETED, 1640 PARTIAL, 1641 COMPLETED, with no unfinished, failed or interrupted starts. No closed-cycle reporter or new cycle ID.

The assignment's proposed completed verdict conflates a real Tk consumer with real user input. The original plan explicitly makes synthetic Tk events diagnostic only. The remaining work is a concrete method correction on the already traversed l93_4 route, not another anchor or a new movement subsystem.

## Evidence and acceptance

Read the live plan/reports/status/STATE summary, product evidence1639–1641, 1639 harness/status/window image, current bootstrap and regression code. No game, harness, test, build, formatter or workflow command was run by this reviewer.

1. **No-teleport movement supported, physical input unverified.** `runs/iteration1639-c150/live_status_capture.py:80-85` sends every key with `root.event_generate('<Key>', keysym=...)`. Its active walk reads the live `Player` and supplies arrow events, without position assignment. `status.json` records arrival103,122 at tick49, page10082 and the close string. This supports the calculated movement-to-dialogue handler path, not the plan's target-gated real-input acceptance. The canonical report itself says `event_generate`; preserve it verbatim and correct the interpretation in factual STATE rather than rewriting history. The recorded cell trace is useful; it is not a complete startup/intermediate/settled displayed-position join.
2. **Visible named close supported.** The reviewed `window.png` shows `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2`. `status.json` names the guardian and page10082 after `p`. The harness sends digit2 rather than recording offered reply-key selection; r2 must join current reply568 and resulting live view/overrides, not only match a status oracle. Seed12345 remains explicitly calculated PORT_ONLY, not native RNG parity.
3. **Post-close interaction and visible Quit unverified.** The active sequence only walks, opens, chooses, screenshots, then `finish()` calls `root.destroy()` (lines110–119). There is no post-close movement/pan or user-facing Quit action. Empty `errors` does not prove these missing actions or owned cleanup.

## 1640/1641: useful product change, bounded verification

`main()` now chooses the generic PORT_ONLY branch when `_has_placed_dialogue` and `_approachable` succeed, and allows empty heuristic text. The l3_3 recorded run establishes startup and walking, not its anchor/page. Its greedy corridor stall is a harness limit, not proof of unreachable product content. A second-anchor capture was not promised by C150; do not add it now or build a pathfinder for it.

The broadened branch also changes l1_3 selection. In `replay/input_play.py:7459-7479`, the generic branch does not forward `checkpoint_path`, `resume_checkpoint_path`, `sdb_pak`/path or `dialogue_pages`, whereas the existing specialized branch does. The reviewed evidence says the capability helper is true for l1_3. **[INFERENCE] This can bypass its established Kotar/checkpoint startup contract; actual l1_3 behavior was not exercised in these artifacts.** Record and resolve this directly affected compatibility risk before treating the generalization as verified. Keep the existing specialized consumer and required inputs; do not recertify every old cycle or add a parallel controller.

1641's test asserts the helper's real packaged capability results for three positives and one negative. It does not call `main()`, inspect chosen startup mode, or exercise checkpoint forwarding. Restoring a name gate in `main()` while leaving the helper would not fail this test; the report's stronger regression claim is unsupported by the inspected test. Retain the canonical report, correct the factual claim. Evidence reports full suite805 OK, focused viewer68 OK at1640 and unchanged slice/splits; these are prior results, not reviewer reruns or proof of the missing consumer paths.

## Operational assessment and r2 route

The live-player read fixed stale status-coordinate steering. Reuse that read-only observation and the demonstrated route. The bottleneck is event provenance and incomplete lifecycle observation, not pathfinding, native RE or an unimplemented locomotion subsystem. 1640's second-anchor detour and a separate helper-test iteration fragmented the original outcome; do not repeat that pattern. No matched performance baseline or optimization result exists: optimization UNMEASURED.

r2 keeps all original acceptance: ordinary startup at a declared supported scale; identity-gated real Win32 keys/pointer input; intermediate/settled position joined to the display; in-reach page10082/current568 and visible named effect; continued real input and visible Quit with owned cleanup. Reuse the existing input driver and live STOP/mode/owner/intervention gates. Repair harness issues locally, product only on demonstrated defects, joining any change to its actual consumer in the same iteration. Address the directly changed l1_3 startup contract as a bounded compatibility dependency, not an extra anchor or whole-system recertification. Review early on achieved acceptance; N3 is not a quota.

No user-only prerequisite is established. Optional deferred UA-C023-ATTACH remains unrelated. USER_ACTIONS stays short; no new approval gate. LOOP and safety/ownership policy need no change.

## Materialized owner artifacts

- `reviews/review-RE-C150-r1.md`
- `reviews/archive/RE-C150/task-plan-r1.md` — verbatim superseded r1.
- `reviews/archive/RE-C150/iteration-reports-before-r2.md` — verbatim pre-revision REPORTS, all three canonical bodies/starts.
- `reviews/archive/RE-C150/revision1-closure.json` — revision disposition only, cycle_closed:false.
- `reviews/transitions/RE-C150-r1-to-r2.pre-revision.json` — byte-verified archives/recovery before replacement.
- `AUTONOMOUS_RE_TASK_PLAN.md` — r2, same outcome/accounting.
- `AUTONOMOUS_RE_GLOBAL_PLAN.md` — current r2 decision prepended, history retained.
- `AUTONOMOUS_RE_USER_ACTIONS.md` — current Russian advice; unresolved IDs retained.
- `AUTONOMOUS_RE_REPORTS.md` — metadata/current summary only; no start/body reset or rewrite.
- `reviews/transitions/RE-C150-r1-to-r2.json` — ready revision receipt written last, after hash/accounting verification.

STATE, workflow status, RESULTS_RU, implementation, tests and evidence are unchanged by this review. Parent verifies authentic completed bridge execution, then `verify-revision` and `revise` on the ready receipt; do not use closed-cycle activation. No reporter inputs exist or are due for an in-cycle revision.

Recommended sole STATE/NEXT: RE-C150 r2/G2/N3, baseline1638/review1641, cycle3/10, interval0/3, next1642, review by1644; synthetic no-teleport route and visible close supported, real input/post-close/Quit still unverified; bounded l1_3 startup compatibility risk to resolve. Preserve Iteration1641, all reports/outcomes/history/lessons and previous closed-cycle verdicts. Default must correct any claim that1639 was physical input or that1641 tests `main()` dispatch. No unresolved user-only blocker; workflow remains pending until parent verification/application.
