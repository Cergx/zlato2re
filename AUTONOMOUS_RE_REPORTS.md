<!-- re-reports {"cycle_id":"RE-C227","revision":1,"review_baseline":1979,"N":5} -->

# Active autonomous RE iteration reports

RE-C227 r1/G2/N5 — native actor/world admission and landing recovery.
Baseline/review1979;cycle0/10;next1980;review by1984/before1985.
RE-C226 CLOSED PARTIAL; durable starts1978–1979/canonical reports
preserved verbatim in reviews/archive/RE-C226/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C226 reporter.
One observed native arrival with exact-producer binding plus one observed
port-side consequence. Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.

<!-- re-start {"iteration": 1980, "iteration_id": "Iteration1980", "cycle_id": "RE-C227", "started_utc": "2026-11-13T14:35:26.550490+00:00"} -->

<!-- re-report {"iteration": 1980, "iteration_id": "Iteration1980", "cycle_id": "RE-C227", "outcome": "completed", "body_sha256": "3099ed6bd7f9da29bfdfe804032fd19f2ea1e6b62bfcd28ebb695d13283e0c91"} -->
# Iteration1980 — native fresh-start arrival and packaged producer

Native PID14368 completed the opening flow (2 steps, no cleanup errors, disposable reset). Read-only memory sampling found the controlled entity id22 at cell279,71/pixel3354,643, with the special resource sentinel `0x80000000`, and Kotar entity id2 `L0.P1161_High_Priest_Cult_Heroes1` at284,68. They match `levels\single\l1_3\l1_3.sef`: `points_entrance "0"` (279,71, UP_RIGHT) and `L1_3.P1_Kotar@284,68` with `scripts\persons\l1_3.p1_kotar.scr`.

The native actor is +6,+4 pixels from the exact entry (3354,643 vs 3348,639). This is one observed placement, not a recovered landing algorithm.

Port consequence: `travel.entry_point` resolves the exact points_entrance; `walk_admission` adds the fresh l1_3 context; `walk_enable` starts at3348,639 and `open` publishes Page10443 with offered13617; choice1 closes with `last_reply=13617`. Walk scope20/20 OK in88.838s.

Safety: low-level operator-away gate ignores injected harness input; final clicks ran at idle176.71/198.73s. Early focus/window attempts aborted with no owned process; one false positive from `SetCursorPos` was fixed by targeted suppression. Target-window capture only. No landing predicate/occupancy/AI claim; PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
