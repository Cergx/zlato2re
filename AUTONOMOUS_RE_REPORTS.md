<!-- re-reports {"cycle_id":"RE-C248","revision":2,"review_baseline":2035,"N":3} -->

# Active autonomous RE iteration reports

RE-C248 r2/G4/N3 — same source-gated handoff; recover script-bound activation domain.
Baseline2034 unchanged; review_baseline2035; next2036/review by2038 before2039.
ONE PARTIAL2035 start/report retained; cycle1/10, no failed/interrupted starts.
r1 interval1/4; superseded plan/full pre-revision reports archived verbatim in
reviews/archive/RE-C248/; revision disposition range[2035,2035], cycle_closed:false.
No reset, cycle close, activation or reporter. Original acceptance1/3 PARTIAL,
2 UNMET: point-goal blocked under port footprint, native impossibility UNKNOWN.

Review reviews/review-RE-C248-r1.md; ready revision receipt LAST
reviews/transitions/RE-C248-r1-to-r2.json. Parent verifies bridge/verify-revision,
aligns STATE, applies revise NOT activate before next begin. Canonical2035
start/report tail below is retained verbatim, not corrected by rewriting.

PORT_ONLY; native source activation/landing/world parity UNKNOWN;
optimization UNMEASURED; project_complete:false; no whole milestone complete.
STOP/mode/owner/roles/sole OMP driver unchanged; only operator clears STOP.

<!-- re-start {"iteration": 2035, "iteration_id": "Iteration2035", "cycle_id": "RE-C248", "started_utc": "2026-11-15T20:55:15.261163+00:00"} -->

<!-- re-report {"iteration": 2035, "iteration_id": "Iteration2035", "cycle_id": "RE-C248", "outcome": "partial", "body_sha256": "31eef6abc37505e58b843fb9376dde059be48cada88a849351abcdf1efc203d3"} -->
# Iteration2035 — exact source exit goal blocked under port footprint (partial)

Added the exact l1_3 source producer: `exit_source_goal` joins the SEF transition resource to `BLK_TDSC` stored position and `BLK_MPSZ` frame. For `tg_exit_L1_2.scr` the stored position is `(-1,2933)`, map `4176×3132`, engine-rounded cell `(0,326)`. It explicitly claims no native trigger extent or activation radius.

Added a shared bounded cardinal goal planner and an ordinary `exit-go <script>` consumer. It plans to that cell, refuses if the goal center is blocked, and only otherwise invokes staged travel. Cell center `(6,2938)` is blocked under the port Player footprint. The exhaustive reachable component from the fresh start has 2652 anchors; its closest cell to the goal is `(222,132)`, 416 cells away. No source approach or position-gated handoff is supported for this edge.

The ordinary `exit-go` refusal names the blocked goal and leaves the 31-key state, owner, two requests and root unchanged. Coordinate-free diagnostic `travel l1_2 tg_exit_L1_2.scr` still succeeds, proving destination staging independently. Native trigger extent/radius and native inaccessibility are unproven; this is a port-footprint blocker, not an all-source impossibility claim.

Tests: exit-goal2/2 in10.108s; exit+handoff+spatial+C245/root30/30 in105.575s. PORT_ONLY; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2036, "iteration_id": "Iteration2036", "cycle_id": "RE-C248", "started_utc": "2026-11-15T21:12:06.823736+00:00"} -->

<!-- re-report {"iteration": 2036, "iteration_id": "Iteration2036", "cycle_id": "RE-C248", "outcome": "partial", "body_sha256": "42ecee3c3d332dc2c2fe6f6896d0b28f75be26df6d12df28cd43e5eae7483671"} -->
# Iteration2036 — native source domain is cursor-map-pixel, not movement (partial)

Recovered the exact source activation input. `BLK_TDSC` tuple `(5,11,-1,2933,21,'L1_3_T11_exit_to_L1_2')` has serialized second word `11`, which selects `levels\pack\l1_3\bitmaps\triggers\trigger_11.csx` — not the TDSC registry ordinal `21`. The mask is `72x97`; strict interior under Client `0x12039244` excludes `dx=0` and uses the fill/palette key index `0`, leaving 4565 active pixels with bbox `[0,2935,69,3027]`.

The activation point is not a Player anchor. Wrapper `0x1202e308` dispatches scene objects through vtable `+0x10`; its caller `0x120c86b8` obtains raw input through `DAT_12110f48+4`, converts it with `0x1202eaf4`, stores map-pixel coordinates at owner `+0x588/+0x58c`, and passes those to the trigger predicate. The domain is therefore a mouse-derived map-pixel point-and-mask test.

Every pixel in the active bbox is blocked by the port Player footprint. Cell `(0,326)` remains blocked. No movement endpoint satisfies the native cursor domain, so the C248 movement premise is materially invalidated; `exit-go` still refuses atomically and no handoff occurs.

Tests: exit-goal3/3 in15.445s; retained31/31 in117.996s. Limits: no runtime mouse hover, colour-key index derived from CSX fill/palette rather than runtime `c2`, no cursor consumer. PORT_ONLY; UNMEASURED.
<!-- /re-report -->
