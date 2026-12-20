<!-- re-reports {"cycle_id":"RE-C598","revision":1,"baseline_iteration":2713,"review_baseline":2713,"N":4} -->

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
