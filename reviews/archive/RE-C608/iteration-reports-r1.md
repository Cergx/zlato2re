<!-- re-reports {"cycle_id":"RE-C608","revision":1,"review_baseline":2771,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2772, "iteration_id": "Iteration2772", "cycle_id": "RE-C608", "started_utc": "2026-12-20T20:32:27.511152+00:00"} -->

<!-- re-report {"iteration": 2772, "iteration_id": "Iteration2772", "cycle_id": "RE-C608", "outcome": "completed", "body_sha256": "a820c0483ad8dc440560c9b49170b3c4507017cbd07394f1dc80140a772317e0"} -->
## Iteration2772 (RE-C608 r1/G3): one saved owner-item transfer persists

- The save path is now carried in state (`saved_save_path`), and the saved owner-item view carries each selected record's section ordinal and reference plus one transfer action, enabled only when the loaded file is a working copy under `runs/` and the scene is settled with Training off.
- On invoke: `NativeSave` over the working copy bytes -> `move_item` (worn group 2 / backpack group 1) -> two byte-identical rebuilds -> `load_world` reread confirming the expected split and the moved reference in the destination -> temp file and atomic replace -> `read_save_state` reread updating the state and rebuilding the view.
- At 1280x720 and 1440x1040, using the first worn record the measured transfer accepts: the working copy sha256 changed; an independent reread shows worn 10->9 and backpack 124->125 with the moved reference among the backpack records; the reopened view names the new count; a spawned fresh Python process decodes the same split and reference. With the fixture outside `runs/` the action stays disabled and its bytes are unchanged.
- transfer_persists 1 OK (16 s), saved_owner 3 OK, inventory_hud 1 OK, test_journal_hud 10 OK, test_save_corpus 23 OK. evidence/rl5-saved-item-transfer-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2773, "iteration_id": "Iteration2773", "cycle_id": "RE-C608", "started_utc": "2026-12-20T20:42:23.872479+00:00"} -->

<!-- re-report {"iteration": 2773, "iteration_id": "Iteration2773", "cycle_id": "RE-C608", "outcome": "completed", "body_sha256": "b18a99384632b4b3f22170d1bfa1469afaad5b869e2ae57b40066779a1eec8e3"} -->
## Iteration2773 (RE-C608 r1/G3): the saved owner-item transfer round-trips

- The round trip is driven through the rebuilt view: after the one-way worn->backpack transfer the moved record is selected in its new backpack section and moved back with the same measured `NativeSave.move_item` path; the final working copy rereads as a valid save whose worn+backpack record multiset and counts equal the original parsed save (per-group order is not asserted).
- Harness facts established while doing it: a withdrawn Toplevel receives no Configure, so its Text stays 1x1 and only the first line resolves - the test now forces the window geometry and re-applies the pack options before clicking, and targets the record tag's range start (backpack lines begin with an embedded icon that occupies one index unit).
- Boundary recorded: the transfer handler's Training-on and moving branches are unreachable through the registered controls - starting Training retires the open view, and an open saved view blocks ground commands; the open path's admission covers those refusals.
- transfer_persists 1 OK (23 s). evidence/rl5-saved-item-roundtrip-20261220.json.
<!-- /re-report -->
