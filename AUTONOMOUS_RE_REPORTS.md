<!-- re-reports {"cycle_id":"RE-C237","revision":1,"review_baseline":2001,"N":3} -->

# Active autonomous RE iteration reports

RE-C237 r1/G1/N3 — native post-close trade-panel join via read-only sampling.
Baseline/review2001;cycle0/10;next2002;review by2004/before2005.
RE-C236 CLOSED PARTIAL; starts2000–2001/canonical reports
preserved verbatim in reviews/archive/RE-C236/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C236 reporter.
One owned-process panel run with resting + panel deterministic Server
samples, bounded panel probe delivered before cleanup with the exact
delivered-click count, panel/silent binding or documented ABSENT, plus one
observed port-side trade-panel join consequence;
debugger attach/INT3, any memory text scan and raw heap-address reuse forbidden.
Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2002, "iteration_id": "Iteration2002", "cycle_id": "RE-C237", "started_utc": "2026-11-14T18:39:37.676436+00:00"} -->

<!-- re-report {"iteration": 2002, "iteration_id": "Iteration2002", "cycle_id": "RE-C237", "outcome": "partial", "body_sha256": "a4f92f259aa48776d39bf6c491f95bead1cf03b7f7b4141c7d09d7872de3eb81"} -->
# Iteration2002 — panel probe delivered, point missed the panel (partial)

Native PID6704 reproduced the close and delivered exactly one bounded panel probe at563,290 before cleanup. Full Server reads before and after are identical: generation4, head0, keys[], close0. However `panel.png` shows no trade/inventory panel, only a small selection/pickup icon, so this point did not reproduce the C236 panel.

No panel binding or port consequence. Cleanup true; no owned process; no debugger/scan/heap reuse. Next run retries the single point at563,300, which opened the panel in2001. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2003, "iteration_id": "Iteration2003", "cycle_id": "RE-C237", "started_utc": "2026-11-14T18:44:09.125556+00:00"} -->

<!-- re-report {"iteration": 2003, "iteration_id": "Iteration2003", "cycle_id": "RE-C237", "outcome": "partial", "body_sha256": "ccd753f16785e99c733d1643e2f4b7551aefc95a5e88551fa0af6424098a7f71"} -->
# Iteration2003 — one click at563,300 still no panel (partial)

Native PID10600 delivered exactly one bounded click at563,300. Full Server reads before/after stayed generation4, head0, keys[], close0. `panel.png` shows only the small selection icon, not the trade/inventory panel. In2001 the panel appeared only after a prior click at563,285, so opening likely needs two sequential clicks (select, then open).

No panel binding or port consequence. Cleanup true; no owned process; no debugger/scan/heap reuse. Next run delivers two sequential clicks with exact count2. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2004, "iteration_id": "Iteration2004", "cycle_id": "RE-C237", "started_utc": "2026-11-14T18:49:33.134614+00:00"} -->

<!-- re-report {"iteration": 2004, "iteration_id": "Iteration2004", "cycle_id": "RE-C237", "outcome": "partial", "body_sha256": "8d1a5c33918a1eb0e9b8140ba9957a56df39b288baecc900640b8f40b7b2beed"} -->
# Iteration2004 — two clicks delivered, panel still not visible (partial)

Native PID2364 reproduced the close and delivered exactly two bounded sequential clicks at563,285 and563,300 before cleanup. Full Server reads before and after are identical: generation4, head0, keys[], close0. `retalk1.png` shows the world after both clicks; the trade/inventory panel is still not visible.

The C236 panel therefore did not reproduce with these points in a fresh process. This is a route fact / documented ABSENT for the panel under this input, not a panel-state model. No panel binding or port consequence. Cleanup true; no owned process; no debugger/scan/heap reuse. C237's three starts are exhausted; review required. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
