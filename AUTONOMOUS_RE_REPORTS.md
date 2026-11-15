<!-- re-reports {"cycle_id":"RE-C248","revision":1,"review_baseline":2034,"N":4} -->

# Active autonomous RE iteration reports

RE-C248 r1/G4/N4 — source-position-gated first exit approach.
Baseline/review_baseline2034; next2035/review by2038 before2039.
Zero starts initially; hard max10 including failed/interrupted starts.

C247 CLOSED COMPLETED at2033–2034/two COMPLETED starts. Final r2 plan/full
REPORTS archived verbatim and verified before reset in reviews/archive/RE-C247/.
Closure range[2033,2034]; original finite PORT_ONLY acceptance1–3 supported.
Review reviews/review-RE-C247-r2-close.md. Ready transition receipt LAST:
reviews/transitions/RE-C247-r2-to-RE-C248.receipt.json.
Parent verifies bridge/verify-transition, aligns STATE, activates and waits for
ONE verified C247 results reporter before C248 substantive work.

PORT_ONLY; native trigger/landing/world parity UNKNOWN; optimization UNMEASURED;
project_complete:false; no whole milestone complete. STOP/mode/owner/roles/sole
OMP driver unchanged; only operator clears STOP.

<!-- re-start {"iteration": 2035, "iteration_id": "Iteration2035", "cycle_id": "RE-C248", "started_utc": "2026-11-15T20:55:15.261163+00:00"} -->

<!-- re-report {"iteration": 2035, "iteration_id": "Iteration2035", "cycle_id": "RE-C248", "outcome": "partial", "body_sha256": "31eef6abc37505e58b843fb9376dde059be48cada88a849351abcdf1efc203d3"} -->
# Iteration2035 — exact source exit goal blocked under port footprint (partial)

Added the exact l1_3 source producer: `exit_source_goal` joins the SEF transition resource to `BLK_TDSC` stored position and `BLK_MPSZ` frame. For `tg_exit_L1_2.scr` the stored position is `(-1,2933)`, map `4176×3132`, engine-rounded cell `(0,326)`. It explicitly claims no native trigger extent or activation radius.

Added a shared bounded cardinal goal planner and an ordinary `exit-go <script>` consumer. It plans to that cell, refuses if the goal center is blocked, and only otherwise invokes staged travel. Cell center `(6,2938)` is blocked under the port Player footprint. The exhaustive reachable component from the fresh start has 2652 anchors; its closest cell to the goal is `(222,132)`, 416 cells away. No source approach or position-gated handoff is supported for this edge.

The ordinary `exit-go` refusal names the blocked goal and leaves the 31-key state, owner, two requests and root unchanged. Coordinate-free diagnostic `travel l1_2 tg_exit_L1_2.scr` still succeeds, proving destination staging independently. Native trigger extent/radius and native inaccessibility are unproven; this is a port-footprint blocker, not an all-source impossibility claim.

Tests: exit-goal2/2 in10.108s; exit+handoff+spatial+C245/root30/30 in105.575s. PORT_ONLY; UNMEASURED.
<!-- /re-report -->
