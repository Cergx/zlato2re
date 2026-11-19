<!-- re-reports {"cycle_id":"RE-C307","revision":1,"review_baseline":2174,"N":3} -->

# Active autonomous RE iteration reports

RE-C307 r1/G1/N3 — Calculated journey nearby dialogue admission;
cycle and review baseline 2174, first 2175, review by 2177 before 2178.

<!-- re-start {"iteration": 2175, "iteration_id": "Iteration2175", "cycle_id": "RE-C307", "started_utc": "2026-11-19T19:45:48.890099+00:00"} -->

<!-- re-report {"iteration": 2175, "iteration_id": "Iteration2175", "cycle_id": "RE-C307", "outcome": "completed", "body_sha256": "c23c1b62fe505d1cd38b6a200c8868ed804e600ee0e892f1350335ec280b636b"} -->
# Iteration2175 — Nearby page admission rolls back a refused first frame

`journey_open_or_choose` now snapshots the transition, level/target/scene/walk origin and walker, performs `walk_go`/`walk_open` and the first `prepare_journey_panel` inside the guarded block, and on failure restores all of it, redraws the closed frame and reports that the nearby page was not opened. The Return binding uses the same callback.

Pre-fix, a one-shot compose refusal at the real Open / nearest speaker left hidden live view16546 with no reply controls and no page frame; status omitted the not-opened consequence and progress changed (`c307-prefix.json` SHA `59555eb3…`). Post-fix, the same fault left `view=None`, no controls and unchanged frame, progress and walker; the visible status named the refusal and the nearby page not opened. The same button without Restart then performed a new open, published Kotar16546 and offered13649→12711. A gated generated Return event on a fresh route also opened16546; this is not physical-input proof.

Artifact `c307-nearby.json` SHA `b254a96c…`; run OK10.248s. PORT_ONLY; rollback inspected for this route only. Optimization UNMEASURED.
<!-- /re-report -->
