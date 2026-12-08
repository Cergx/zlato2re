<!-- re-reports {"cycle_id":"RE-C279","revision":1,"review_baseline":2103,"N":4,"latest_review":"reviews/review-RE-C278-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C279 r1/G4/N4 — explicit source-supported exit approach, travel handoff
and destination offered play. Baseline2103; next2104; review by2107 before2108.
C278 closed COMPLETED at finite PORT_ONLY scope; reports archived verbatim.

<!-- re-start {"iteration": 2104, "iteration_id": "Iteration2104", "cycle_id": "RE-C279", "started_utc": "2026-11-17T17:40:22.752435+00:00"} -->

<!-- re-report {"iteration": 2104, "iteration_id": "Iteration2104", "cycle_id": "RE-C279", "outcome": "completed", "body_sha256": "93826a2c3301be1834068cb2080d0eff98cabfa049af63a85e2783425bb04135"} -->
# Iteration2104 — Approach a selected exit, then hand off

The journey panel now has a distinct `Approach selected exit` action. It validates the selected executable exit row, derives a nearest reachable endpoint on the current Player lattice from the authored trigger point using the existing footprint planner (bounded 40-lattice-step search), publishes an exit-kind motion token, and only after arrival revalidates that same current exit and calls the existing `walk_exit_select` once. Direct pointer/Take exit behavior is unchanged.

For l1_2→L1_1 (`tg_exit_L1_1.scr`, authored point4028,2645) the approach endpoint was3954,2647 on a178-step route; an intermediate3954,511/index36 was presented while still in l1_2. Stop there left l1_2 and no handoff after1.4s. The retry reached3954,2647; a one-shot `walk_exit_select` failure restored the exact callable before raising, left l1_2 and the token STOPPED with the same exit identity, and the same action then performed one zero-step handoff to l1_1. The guardian offered page and earned Kotar/Inventory/Journal state remained available. Selecting the unsupported `tg_exit_L1_2_10.scr` refused without a MOVING token, and the earlier stale/exit refusals plus direct exit action remained intact. Exit selector selection now survives render refreshes.

Stages: `runs/c255-acq-20261117T173444Z-9176-218000/exit-marker-shots/stages.json` SHA256 `26fad6a537ca9b11b9a1bbe9bc09d9ec6d73c5089a517e21d1e7198578f917e6`; pixels01,01a,01a2,01b,02,02b,02c,02d,02e,03–05. Changed held journey OK149.480s; affected C273/C271/C272 OK164.502s. PORT_ONLY footprint-derived endpoint, not native landing/occupancy/trigger; the handoff still uses the authored trigger point. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
