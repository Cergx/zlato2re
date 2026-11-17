<!-- re-reports {"cycle_id":"RE-C279","revision":2,"review_baseline":2104,"N":3,"latest_review":"reviews/review-RE-C279-r1.md"} -->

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

<!-- re-start {"iteration": 2105, "iteration_id": "Iteration2105", "cycle_id": "RE-C279", "started_utc": "2026-11-17T17:52:43.022191+00:00"} -->

<!-- re-report {"iteration": 2105, "iteration_id": "Iteration2105", "cycle_id": "RE-C279", "outcome": "completed", "body_sha256": "63fad4c1832ca24263faa4c4f79a996cc279696dab841865d0fbbbdb79276750"} -->
# Iteration2105 — Exit planning fault and one handoff

The exit-approach token now carries the selected exit identity through every render, and the exit selector preserves a still-current selection instead of clearing it. At l1_2 the approach route was stopped at its presented3954,511/index36 with exit L1_1 selected and no handoff.

A one-shot `exit_rows` wrapper called the real packaged exit-row query, restored the exact callable, and raised. The product refused before publishing any new motion: level l1_2, XY3954,511, the same STOPPED exit token/index36, the selected exit and the complete detached receiver (owner, committed, diary/rows, requests, scene/Player/view/photo, markers, choices, selectors, goal) compared equal. The same `Approach selected exit` action retried, reached the supported endpoint3954,2647, and executed exactly one handoff to l1_1; the guardian offered page remained available. The unsupported exit choice refused without MOVING, and the earlier direct exit/Stop/stale behavior plus held Kotar/Inventory/Journal/Restart state stayed intact.

Stages: `runs/c255-acq-20261117T174657Z-15768-675600/exit-marker-shots/stages.json` SHA256 `debee2c48a13218a21278fe6f4ae3f398cf359214c86415cddc9546ff05d5cd2`; pixels01,01a,01a2,01b,02,02b,02c,02d,02e,03–05. Changed held journey OK147.870s; affected C273/C271/C272 OK163.436s. PORT_ONLY footprint-derived endpoint and bounded 40-step search; the handoff uses the authored trigger point. No native landing/occupancy/trigger parity. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
