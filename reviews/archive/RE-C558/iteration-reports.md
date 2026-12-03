<!-- re-reports {"cycle_id":"RE-C558","revision":1,"review_baseline":2664,"N":1,"execution_status":"bounded","background_only":true,"operator_session_authorization_required":true,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"next_iteration":2665,"review_by_iteration":2665,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2665, "iteration_id": "Iteration2665", "cycle_id": "RE-C558", "started_utc": "2026-12-03T21:22:55.862871+00:00"} -->

<!-- re-report {"iteration": 2665, "iteration_id": "Iteration2665", "cycle_id": "RE-C558", "outcome": "completed", "body_sha256": "4fc5d05f1646cd5e514bd98bf21a5d451722f5c08903c638709808d002527116"} -->
C558/2665 completed. Background-only actor-by-state analysis; game never launched, no `/loop`, no input sent.

Shortest path from the live slot1 Zemfira record to the client hover point, per link. Identity CONFIRMED: owner table enumeration yields the unique Client type2 ID2 named Zemfira, joined to the unique Server key2 (LIFE44; key3/LIFE99 is Ilon). Position reads CONFIRMED (+0x18 values; +0x3C0 equals authored grid), units/freshness ASSUMED. Camera/viewport shape CONFIRMED statically (screen = +0x95BC - +0x9590 + entity offset; 24/18 cell geometry with proven inverse), live viewport origin NEVER sampled. Key under cursor CONFIRMED as a mechanism (owner+0x418 pointer join), but hover-hit is not sufficient: the 1056 miss session passed the fresh ID2 gate on her blouse and clicked, yet no dialogue opened.

Projection checked on two saved samples: anchor = pos - cam lands 32-34px below the blouse bottom with X within 6px in both, consistent with a ground-point origin and constant viewport term. Correction: the recorded 170px miss was measured after she moved ~155px up post-click; at gate time the click sat on her. Not a verification: reads and frames were not same-instant and the raw anchor was never hover-sampled.

First missing value: one same-instant tuple of +0x18, +0x3C0 grid, camera, viewport origin and sprite bbox; the viewport origin alone decides the formula. One deferred live control proposed (compute, no-click hover, compare key); not run here.

No staff no-mouse select/attack exists in the vk_* or ini vocabulary; all proven target acquisition uses the mouse hit path. No port formula transferred, no handlers called. Review, one C558 report, pause.
<!-- /re-report -->
