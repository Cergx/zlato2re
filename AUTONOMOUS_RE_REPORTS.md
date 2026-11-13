<!-- re-reports {"cycle_id":"RE-C228","revision":1,"review_baseline":1980,"N":5} -->

# Active autonomous RE iteration reports

RE-C228 r1/G2/N5 — native landing/occupancy predicate recovery.
Baseline/review1980;cycle0/10;next1981;review by1985/before1986.
RE-C227 CLOSED COMPLETED; durable start1980/canonical report
preserved verbatim in reviews/archive/RE-C227/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C227 reporter.
One observed native landing with exact-producer binding plus one observed
port-side consequence. Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.

<!-- re-start {"iteration": 1981, "iteration_id": "Iteration1981", "cycle_id": "RE-C228", "started_utc": "2026-11-13T15:15:07.984618+00:00"} -->

<!-- re-report {"iteration": 1981, "iteration_id": "Iteration1981", "cycle_id": "RE-C228", "outcome": "completed", "body_sha256": "498feadab6bc32f9faf572ac93fffc64b225ccf0dca09bc3bfdd21cfe794613c"} -->
# Iteration1981 — cell-center landing rule and reverse unblock

The first native spawn sample puts all9 entities at exact cell centers: pixel `cell*[12,9] + [6,4]`. Player id22 is stable at3354,643 across40 samples. This is a coordinate/spawn convention, not the occupancy predicate.

Port now uses center pixels for packaged, resumed, and travel landings. The previously blocked l2_2_1 entry (top-left384,846) is accepted at390,850. Reverse travel from l2_1 installs l2_2_1; the held walker routes91 steps to Zemfira, opens Page886 with offers892/6645/4391, and closes on choice1. The producer marks l2_2_1 Zemfira PACKAGED (91 steps); l10_1 fresh remains ABSENT.

Walk scope20/20 OK in88.831s. Manual anchors remain legacy top-left. C222 TDSC(-1,2380) stays out-of-frame. No native occupancy/vtable predicate claimed. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
