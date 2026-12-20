<!-- re-reports {"cycle_id":"RE-C599","revision":1,"baseline_iteration":2723,"review_baseline":2723,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2724, "iteration_id": "Iteration2724", "cycle_id": "RE-C599", "started_utc": "2026-12-20T05:28:32.391334+00:00"} -->

<!-- re-report {"iteration": 2724, "iteration_id": "Iteration2724", "cycle_id": "RE-C599", "outcome": "research-only", "body_sha256": "e2bf7d29cf5d50702393555e5d4cbed84960476642cc0cf58a50834e6b42fc65"} -->
# Iteration 2724 - RE-C599 r1: actor-marker selection scoped to its harness

Intended: ship the map speaker selection with a consumer check (right-click
an actor marker, select without moving, Go when ready).

Result (research-only): the actor markers already carry person id, position,
boxes and labels, and the selector plumbing exists; only journey_marker_select
rejects non-exit markers. A draft branch validating person id and position
against one speaker_rows() read was written, but the only verification route
is the gated real-Tk Journey harness (tests/test_tk_journey_panel.py), so the
change was reverted uncommitted rather than landed unverified. Nothing in the
product changed.

Verification: source reading only. Evidence:
evidence/rl5-journey-actor-marker-boundary-20261220.json.

PORT_ONLY. Boundary: build the Journey harness entry first, then implement
the selection with a consumer check.
<!-- /re-report -->
