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

<!-- re-start {"iteration": 2725, "iteration_id": "Iteration2725", "cycle_id": "RE-C599", "started_utc": "2026-12-20T05:50:34.333888+00:00"} -->

<!-- re-report {"iteration": 2725, "iteration_id": "Iteration2725", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "8abd85eeacfc762bcdea8ab24c3a771a973e3d9cf01661e474491516a9c36c50"} -->
Accounting note: this `begin` was recorded AFTER the implementation, the probe and the suites ran (the protocol begin step was omitted when the night session resumed). The start is recorded now and counted normally; no earlier row was rewritten or renumbered, and the work (product change, ablation, tests) belongs to this iteration.

# Iteration 2725 - RE-C599 r1: right-click selects a Journey speaker

Intended: on the calculated Journey map a right-click on a rendered speaker
selects it without moving, and Go uses it when ready.

Result: journey_marker_select now handles actor markers - one speaker_rows()
read validates the marker's person id AND position, the same set backs
set_actor_choice and refresh_actor_selector, and the status names the actor
and its position while explaining Go versus left-click. Observed in the
withdrawn production panel (hidden root and Toplevels, registered Button-3
binding): combo index 7 with the full identity, a repeat keeps it, the map
image does not change (no walk), and Go opens page=16546 for L1_3.P1_Kotar.
Ablation: pre-fix refuses with 'marker is not an exit', post-fix selects.

New executable port behavior: actor selection from the Journey map.

Verification: test_journey_actor_marker 1 OK; test_journey_walk 2,
test_journey_dialogue_layout 1, test_c386_schema27_journey 16 (15 skipped),
test_tk_journey_panel 64 (62 skipped on the attended gate),
test_skirmish_viewer_path 69 all OK. Evidence:
evidence/rl5-journey-actor-marker-select-20261220.json.

PORT_ONLY. Next: the earned travel and priest dialogue (plan item 2).
<!-- /re-report -->

<!-- re-start {"iteration": 2726, "iteration_id": "Iteration2726", "cycle_id": "RE-C599", "started_utc": "2026-12-20T05:51:32.508726+00:00"} -->

<!-- re-report {"iteration": 2726, "iteration_id": "Iteration2726", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "263fe8b45614ac9e79299e8390c56c43842ef61ecec930b99a566f3472b908fd"} -->
# Iteration 2726 - RE-C599 r1: the earned result carried to another map

Intended: from the earned Kotar result, travel explicitly to L1_2 and hold a
conversation with the priest, all in one withdrawn Journey.

Result: a second hidden consumer test drives the production Journey through
registered widget commands: right-click selects Kotar, Go opens page 16546,
the three offered replies reach pages 12711 and 15151 and then close, the
tg_exit_L1_2 combo entry plus Take moves the walker to L1_2 (x=3714 y=463),
selecting L0.P741_priest1 and Go walks 14 steps and opens page 5224, and the
offered '*уйти*' reply closes it. No callback errors; every window withdrawn.

New executable port behavior: none (the route exercises the existing
calculated Journey end to end).

Verification: tests/test_journey_actor_marker.py 2 OK. Evidence:
evidence/rl5-journey-travel-priest-20261220.json.

PORT_ONLY. Three starts - the interval review is next.
<!-- /re-report -->
