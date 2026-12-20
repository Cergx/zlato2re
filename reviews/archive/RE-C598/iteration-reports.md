<!-- re-reports {"cycle_id":"RE-C598","revision":3,"baseline_iteration":2713,"review_baseline":2720,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2714, "iteration_id": "Iteration2714", "cycle_id": "RE-C598", "started_utc": "2026-12-20T02:55:09.810198+00:00"} -->

<!-- re-report {"iteration": 2714, "iteration_id": "Iteration2714", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "5577cebb70986642110173bd584985120346dd58368fe38a6512b311b5600a05"} -->
# Iteration 2714 - RE-C598 r1: the RL_5 HUD opens the saved inventory

Intended: in the ordinary RL_5 Viewer an inventory hit on the map HUD opens
the saved loadout read-only, the worn and backpack records are distinguished,
the view closes and play continues.

Result: the explicit --save-file route now enables the saved-records button
(it was always disabled there), GPanel Object 1 is read whenever the HUD layer
exists, and an RL_5 hit opens the existing READ_ONLY Toplevel under its own
guard (settled scene, Training OFF, no movement, no conflicting inventory),
always consuming the hit. The l1_3 live-owner toggle keeps its own admission.

New executable port behavior: the RL_5 map HUD inventory button works as a
read-only saved-snapshot view; no native panel parity, no equipment change.

Verification: hidden Tk at 1280x720 and 1440x1040 - the interior source pixel
opens exactly one withdrawn Toplevel matching an independent save decode,
reuse, close/reopen, source refusal and recovery, adjacent miss, Training
refusal, unchanged save bytes. See evidence/rl5-saved-inventory-surface-20261220.json.

PORT_ONLY. Next: close/dismissal edges and the post-combat reopen.
<!-- /re-report -->

<!-- re-start {"iteration": 2715, "iteration_id": "Iteration2715", "cycle_id": "RE-C598", "started_utc": "2026-12-20T03:24:38.421837+00:00"} -->

<!-- re-report {"iteration": 2715, "iteration_id": "Iteration2715", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "579752c56e035402e90dcd6ea231d533801d68acc62e0e222ce9ac58338a5d8a"} -->
# Iteration 2715 - RE-C598 r1: the saved view's lifecycle

Intended: one closable saved-inventory window that cannot strand controls
over a running training, and can be reopened afterwards.

Result: the window-manager dismissal (the registered WM_DELETE_WINDOW
command) destroys the view and clears its owner state; starting Training
retires an open view before the battle owns the map; after Training is turned
off the same HUD hit opens the snapshot again. All driven by registered Tcl
commands at 1280x720 and 1440x1040, with the installed image and widget state
observed.

New executable port behavior: the RL_5 saved view participates in the
training lifecycle instead of surviving it.

Verification: test_journal_hud 10 OK, test_training_walk 94 OK,
test_skirmish_viewer_path 68 OK. Evidence:
evidence/rl5-saved-inventory-lifecycle-20261220.json.

PORT_ONLY. Limit: the natural-finish-then-reopen sequence in one viewer close
is still not driven end to end (the restore and fresh order are proven in the
victory/defeat tests).
<!-- /re-report -->

<!-- re-start {"iteration": 2716, "iteration_id": "Iteration2716", "cycle_id": "RE-C598", "started_utc": "2026-12-20T03:39:01.055015+00:00"} -->

<!-- re-report {"iteration": 2716, "iteration_id": "Iteration2716", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "78fdc45f08ba27e450eb32644d3087c009847ddbf81e55f583cf77a25c28bea3"} -->
# Iteration 2716 - RE-C598 r1: inspect after the battle, then play

Intended: after a natural training finish the same save is inspectable again
through the map HUD, and a fresh legal order completes.

Result: the hidden victory route now also proves, in the same viewer close
after the single automatic restore, that the Object 1 hit opens one withdrawn
saved owner-item view on the restored state, that it closes cleanly, and that
a fresh Training ON accepts a world order which completes at the restored
round. Both sizes are driven by registered Tcl clicks.

New executable port behavior: the saved-inventory surface is reachable again
immediately after a finished battle.

Verification: test_skirmish_viewer_path full run after the change (see the
iteration log). Evidence:
evidence/rl5-saved-inventory-after-victory-20261220.json.

PORT_ONLY. Limit: the defeat route's reopen is not driven (its restore count
and fresh order are covered).
<!-- /re-report -->

<!-- re-start {"iteration": 2717, "iteration_id": "Iteration2717", "cycle_id": "RE-C598", "started_utc": "2026-12-20T03:50:23.873222+00:00"} -->

<!-- re-report {"iteration": 2717, "iteration_id": "Iteration2717", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "7b3f0e45d0063a244338194e94b2b2fea9aabc3fc87a04d0e7d0ffcf8a127bba"} -->
# Iteration 2717 - RE-C598 r1: the saved view reads the live owner records

Intended: a replaced owner record must never be shown from a stale cache.

Result: the two admitted RL_5 saves carry identical worn/backpack records
(10/124, money 64846), so a second-save content control cannot discriminate
staleness - that equality is recorded instead of a fake control. A synthetic
one-record removal from the owner state (labelled synthetic) is reflected by
the next HUD-opened view at both sizes, proving the consumer reads the records
at open time and keeps no copy across close.

New executable port behavior: none beyond the already landed surface; this
pins its freshness contract.

Verification: the extended hidden test and the full viewer-path suite (see
the iteration log). Evidence:
evidence/rl5-saved-inventory-live-state-20261220.json.

PORT_ONLY. Four starts: the interval review is next.
<!-- /re-report -->

<!-- re-start {"iteration": 2718, "iteration_id": "Iteration2718", "cycle_id": "RE-C598", "started_utc": "2026-12-20T04:06:46.184079+00:00"} -->

<!-- re-report {"iteration": 2718, "iteration_id": "Iteration2718", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "1c5b6c09be291a78d969ae897a6802e6a2156e35585eaf5bbb8ab5800c38d2fa"} -->
# Iteration 2718 - RE-C598 r2: one admission for both entries, named records

Intended: the secondary details button must obey the same admission as the
map HUD hit, and the saved records should be readable.

Result: RED reproduced - during Training the details button opened another
saved view (the HUD hit was guarded, the button was not). Fixed with the one
_saved_inventory_refusal guard for both entries of the movement Viewer; the
button now refuses with a named reason during Training, movement or an
unsettled scene, and the l1_3 route is unchanged (movement is None there).
Backpack records now show their packaged lit_names name beside
kind/reference/amount; the hidden test counts every saved backpack line and
requires the names to resolve.

New executable port behavior: a consistent, readable saved-inventory
inspection in the RL_5 Viewer.

Verification: test_journal_hud and the full viewer-path suite (see the
iteration log). Evidence:
evidence/rl5-saved-inventory-admission-detail-20261220.json.

PORT_ONLY. Remaining: browser replacement (the view reads live state, pinned
by a synthetic control) and the defeat-side reopen.
<!-- /re-report -->

<!-- re-start {"iteration": 2719, "iteration_id": "Iteration2719", "cycle_id": "RE-C598", "started_utc": "2026-12-20T04:18:30.022144+00:00"} -->

<!-- re-report {"iteration": 2719, "iteration_id": "Iteration2719", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "434822ebd8cab9f4422ba4926733ddb134459c8d98137ced768642b8938ba194"} -->
# Iteration 2719 - RE-C598 r2: inspect after the defeat too

Intended: the defeat route's saved-inventory reopen, symmetric with victory.

Result: the death-hold hidden test now also proves, at both sizes, that with
Training OFF after the single automatic restore the map HUD Object 1 hit opens
one withdrawn saved owner-item view on the restored state and closes cleanly.
A first attempt opened it while Training was ON and was correctly refused by
the guard - the record keeps that order instead of hiding it. Test-only
change, no product code.

New executable port behavior: none (acceptance).

Verification: test_skirmish_viewer_path 68 OK. Evidence:
evidence/rl5-saved-inventory-after-defeat-20261220.json.

PORT_ONLY. Next: the browser replacement path.
<!-- /re-report -->

<!-- re-start {"iteration": 2720, "iteration_id": "Iteration2720", "cycle_id": "RE-C598", "started_utc": "2026-12-20T04:28:48.045433+00:00"} -->

<!-- re-report {"iteration": 2720, "iteration_id": "Iteration2720", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "b28c3cc7f40168e23c62fea2a76a3fd00b68f0e37f2c380c7bc25ce8e369891f"} -->
# Iteration 2720 - RE-C598 r2: the browser replacement feeds the saved view

Intended: prove that the records shown follow a save replacement done through
the existing save browser, without exposing stale data or a conflicting panel.

Result: found and fixed one conflicting action - the browser's wallet preview
called the fitted l1_3 inventory toggle in the movement Viewer; it now only
refreshes there (the l1_3 route is unchanged). A new hidden test points the
browser at a project-local Saves directory (a junction supplies the unchanged
Data tree), loads slot2 (a different save) through its registered widget
commands, and observes the READ_ONLY view titled with slot2 and showing ITS
records (0 worn, 2 backpack) instead of the --save-file save's (10 worn, 124
backpack). All windows withdrawn, no callback error.

New executable port behavior: browser replacement of the saved owner records
is visible and consistent in the RL_5 Viewer.

Verification: the new hidden test and the full viewer-path and journal-HUD
suites (see the iteration log). Evidence:
evidence/rl5-saved-inventory-browser-replacement-20261220.json.

PORT_ONLY. Three starts: the interval review is next.
<!-- /re-report -->

<!-- re-start {"iteration": 2721, "iteration_id": "Iteration2721", "cycle_id": "RE-C598", "started_utc": "2026-12-20T04:45:43.034389+00:00"} -->

<!-- re-report {"iteration": 2721, "iteration_id": "Iteration2721", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "6653c4985bf11eb8cf08b9898af6648423cf934859a3be23b3301e1a216a4040"} -->
# Iteration 2721 - RE-C598 r3: a selected record shows its packaged detail

Intended: a record in the saved view can be selected and its packaged detail
read, bound to the installed save, section and row.

Result: every worn and backpack line is tagged; a click on a line (through the
Text's registered Button-1 binding at the line's own bbox) fills a detail label
with section, packaged name, kind, reference, amount and icon state. The
hidden test clicks the first worn line and reads the detail from the real
widgets at both sizes. The bbox needed a layout update in the withdrawn
window, which the test now does explicitly.

New executable port behavior: record-level inspection of the saved snapshot.

Verification: test_journal_hud 10 OK, test_skirmish_viewer_path 69 OK.
Evidence: evidence/rl5-saved-inventory-record-detail-20261220.json.

PORT_ONLY. Next: the browser replacement at the second size.
<!-- /re-report -->

<!-- re-start {"iteration": 2722, "iteration_id": "Iteration2722", "cycle_id": "RE-C598", "started_utc": "2026-12-20T04:57:36.799615+00:00"} -->

<!-- re-report {"iteration": 2722, "iteration_id": "Iteration2722", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "18a0f5073bec7d4b0a3d197391bd9c36131f822c3a7fae0b2fbbdbeb18ad17db"} -->
# Iteration 2722 - RE-C598 r3: the replacement at the second size

Intended: the browser save replacement must be observable at both Viewer
sizes, not only 1280x720.

Result: the hidden replacement test now loops 1280x720 and 1440x1040; after
loading slot2 through the browser's registered widget commands the READ_ONLY
view is titled with slot2 and shows that save's records (0 worn, 2 backpack)
at both sizes. Test-only change.

New executable port behavior: none (acceptance).

Verification: test_skirmish_viewer_path 69 OK. Evidence:
evidence/rl5-browser-replacement-two-sizes-20261220.json.

PORT_ONLY. Next: the final verification sweep of the touched subsystems.
<!-- /re-report -->

<!-- re-start {"iteration": 2723, "iteration_id": "Iteration2723", "cycle_id": "RE-C598", "started_utc": "2026-12-20T05:07:53.266961+00:00"} -->

<!-- re-report {"iteration": 2723, "iteration_id": "Iteration2723", "cycle_id": "RE-C598", "outcome": "completed", "body_sha256": "15fc3abbbddbf24d6a87053e4dbbf81c58c7ee701a9f57891eab6e4fc84a8e0f"} -->
# Iteration 2723 - RE-C598 r3: final battery of the touched subsystems

Intended: one consolidated verification of every subsystem the night touched
before the cycle closes at its tenth start.

Result: all eight suites pass - test_ground_movement 65, test_training_walk 94,
test_skirmish_ui 18, test_combat_sim 136, test_viewer_input_consumer 15
(6 live-desktop skips), test_journal_hud 10, test_ui_panel 25,
test_skirmish_viewer_path 69 - and validate_evidence reports 3788 files, 0
failures. The aggregate tests/run_all.py was not run. No code changed.

New executable port behavior: none (verification).

Evidence: evidence/rl5-night-final-battery-20261220.json and
runs/night-autonomy-20261220/2723-final-battery.log.

PORT_ONLY. Ten starts: the mandatory closure review is next.
<!-- /re-report -->
