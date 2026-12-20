<!-- re-reports {"cycle_id":"RE-C599","revision":4,"baseline_iteration":2723,"review_baseline":2731,"N":2} -->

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

<!-- re-start {"iteration": 2727, "iteration_id": "Iteration2727", "cycle_id": "RE-C599", "started_utc": "2026-12-20T06:03:46.292260+00:00"} -->

<!-- re-report {"iteration": 2727, "iteration_id": "Iteration2727", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "bc0086a8ec34060f9939116b219a1998e2cb2b144c6afe7c0f036376596c58bf"} -->
# Iteration 2727 - RE-C599 r2: the active walk keeps its target

Intended: another actor selection must not replace the target of an active
ground route, and the map hint must name both selectable marker kinds.

Result: the actor branch of journey_marker_select refuses while the panel's
motion state is MOVING (the same rule as open/take), keeps the current
choice, and the hint reads 'right-click selects an exit or a speaker (no
travel; Go uses the speaker)'. Verified in the withdrawn production Journey
during the priest walk: the refusal text, the unchanged journey_actor_choice
and the hint. No other behaviour touched.

New executable port behavior: the selection is safe during motion.

Verification: tests/test_journey_actor_marker.py 2 OK; the other Journey and
viewer suites (see the iteration log). Evidence:
evidence/rl5-journey-motion-guard-20261220.json.

PORT_ONLY. The C327 attended test stays env-gated and unrun.
<!-- /re-report -->

<!-- re-start {"iteration": 2728, "iteration_id": "Iteration2728", "cycle_id": "RE-C599", "started_utc": "2026-12-20T06:15:45.928269+00:00"} -->

<!-- re-report {"iteration": 2728, "iteration_id": "Iteration2728", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "f6131792ebeda8a317a4f5826bc9ddb631f106aec74388b186e01ae8a808bea5"} -->
# Iteration 2728 - RE-C599 r2: the earned result in the Journey consumers

Intended: verify the earned Kotar result reaches the Journey's own inventory
and journal consumers, and that a speaker selection does not disturb the
exit choice.

Result: after the farewell closes, the Journey Inventory listing shows
'1. Деньги x1000; 2. Браслет Алдана x1' (the earned 1019 bracelet and the
money) with an explicit no-authored-non-Hero-moves line, and the Journal shows
the registered diary entry '11.05.1124 Дорога в Марвию'. The exit combo index
is unchanged by the speaker selection. A right-click on the exit marker could
not be placed: the marker point is not exposed to the harness (the entry point
in the combo label is not the marker point), so the exit is selected through
its registered combo - recorded as a boundary.

New executable port behavior: none (acceptance).

Verification: tests/test_journey_actor_marker.py 2 OK. Evidence:
evidence/rl5-journey-earned-consumers-20261220.json.

PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2729, "iteration_id": "Iteration2729", "cycle_id": "RE-C599", "started_utc": "2026-12-20T08:44:15.010403+00:00"} -->

<!-- re-report {"iteration": 2729, "iteration_id": "Iteration2729", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "4b3a4391ad16a1ee3fab7b7979e56b7941d94bbb525c1633c702b562ee192be1"} -->
## Iteration2729 (RE-C599 r2): RL_5 inventory and try-on continuity across a training battle

- The hidden try-on test (1280x720 and 1440x1040) now enters a training battle, leaves Training (the toggle reads off) and reopens the try-on: the session starts from exactly the snapshot (10 worn, 124 trial-backpack rows, tuple-equal to the pre-battle records) and a head removal still moves one record (9/125). The battle does not replace or rebuild the worn set.
- Found boundary, recorded and queued, no product change: a long pump of the NPC turn (about 15 s, past the third wrap of the idle animation) raises `PresentationResourceError('idle cycle roll required after >3 idle loops ...')` in the Tk tick callback - `replay/input_play.py:7763` calls `entity_presentation.update(...)` without `idle_roll` and `replay/entity_presentation.py:410` requires the draw once `ANIM_IDLE_FUN` is decoded. The native idle roll source is not bound to a Client RNG instance in the port; Training OFF restored the map and the try-on reopened normally.
- tests/test_training_tryon.py 11 OK. PORT_ONLY; no native runtime took part.
- Evidence: `evidence/rl5-tryon-combat-continuity-20261220.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2730, "iteration_id": "Iteration2730", "cycle_id": "RE-C599", "started_utc": "2026-12-20T09:52:19.886315+00:00"} -->

<!-- re-report {"iteration": 2730, "iteration_id": "Iteration2730", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "b3c9809de87b0f40565bee047926065956e27803e2cbe5edc4a02e80aa5723f6"} -->
## Iteration2730 (RE-C599 r3/G2): the complete trial state after a training battle, not just counts

- Closed the 2729 reviewed gap in `tests/test_training_tryon.py`: the try-on reopened after Training is now compared by the WHOLE state - both owner lists (`original_worn`, `original_wallet`) equal the pre-battle ones tuple by tuple, and element identity is asserted (10 worn + 124 backpack records are the same objects, `post_battle_identity == (10, 124)`), so equal counts can no longer hide a backpack substitution and equal values can no longer hide a reconstruction. The wallet comparison now happens AFTER Training.
- Measured at 1280x720 and 1440x1040; both sizes pass. No product change; `tests/test_training_tryon.py` 11 OK.
- The remaining r3 item is the joined Journey acceptance (scheduled-walk preservation across a refused different-actor click, the same walk to page 5224 and reply 568, actual Diary rows and earned fields, direct left-click control).
<!-- /re-report -->

<!-- re-start {"iteration": 2731, "iteration_id": "Iteration2731", "cycle_id": "RE-C599", "started_utc": "2026-12-20T09:59:24.539703+00:00"} -->

<!-- re-report {"iteration": 2731, "iteration_id": "Iteration2731", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "cccf3b25cc018d860dfa20001a9e5642a8c88258f8efaeee0f1966b4d23a38bf"} -->
## Iteration2731 (RE-C599 r3/G2): a refused click preserves the live scheduled walk

- New joined acceptance in `tests/test_journey_actor_marker.py` (`test_refused_click_preserves_the_scheduled_walk`): during the priest walk a right-click on a DIFFERENT actor marker is refused ('stop the active ground route first') and a no-update sample before/after shows nothing scheduled changed - the same motion object, index, `after_id`, token, state, kind, person, walker, both choices, the displayed actor combo row, the open page and the installed map image.
- The direct left-click control on the SAME priest is refused by the same guard and keeps the same motion object; from idle, a direct left-click on the priest starts the walk, opens page 5224 (only key 568) and closes it - the same state as the right-click route.
- Diary rows are compared as ACTUAL rows (roots, pending and every calculated row from `print_inspect`), not counts: farewell == arrival == priest open == priest close == left-click open == left-click close; no new authored entry in this stretch.
- Manifest: `runs/journey-map-acceptance/joined-acceptance.json`. `tests/test_journey_actor_marker.py` 5 OK (61 s). No product change; no defect observed in this route.
<!-- /re-report -->

<!-- re-start {"iteration": 2732, "iteration_id": "Iteration2732", "cycle_id": "RE-C599", "started_utc": "2026-12-20T10:07:26.005997+00:00"} -->

<!-- re-report {"iteration": 2732, "iteration_id": "Iteration2732", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "b7f86fdf6705bd5540b9d7bb345292630aac8056831c75fa8089791f012c5554"} -->
## Iteration2732 (RE-C599 r4/G2): the live timer across firings and a second Go

- New hidden Journey test (`test_live_timer_and_second_go`): the `after` id of the priest walk is registered (`after info`), one firing advances the SAME motion object (index 0 -> 3, old `after#0` unregistered, new `after#1` registered), and a second Go REPLACES the walk: a new motion, the old `after#1` retired (unregistered) and the new `after#2` registered - no double-step. The status names the new run (step=0/11 from the current position).
- Diary (actual roots/pending/rows) is sampled before travel, mid-walk, at page 5224, and after the close: one row under root 482, equal in all four samples (travel adds no authored entry in this stretch).
- Manifest: runs/journey-map-acceptance/live-timer-second-go.json. tests/test_journey_actor_marker.py 6 OK. No product change: the replacement is deliberate-looking (route recomputed from the current walker), the old timer is retired, and no defect was observed.
<!-- /re-report -->

<!-- re-start {"iteration": 2733, "iteration_id": "Iteration2733", "cycle_id": "RE-C599", "started_utc": "2026-12-20T10:09:11.254900+00:00"} -->

<!-- re-report {"iteration": 2733, "iteration_id": "Iteration2733", "cycle_id": "RE-C599", "outcome": "completed", "body_sha256": "e22eb254d8714d69282569d4dbb501edc3930056c34ff9bb3ca9331bf293297d"} -->
## Iteration2733 (RE-C599 r4/G2): the direct left click alone, no Go button

- New hidden test `test_direct_left_click_route`: Button-1 on the Kotar marker (no selector, no Go) opens 16546; Button-1 on the L1_2 exit marker runs the exit approach to level l1_2; Button-1 on the priest caption starts the actor walk with nonzero steps and never invokes 'Go to selected actor', opens page 5224 (only key 568) and closes it. Actual Diary rows at arrival, page open and close are equal.
- Manifest: runs/journey-map-acceptance/direct-left-click.json. tests/test_journey_actor_marker.py 7 OK. No product change, no defect observed.
<!-- /re-report -->
