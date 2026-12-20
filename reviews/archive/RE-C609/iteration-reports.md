<!-- re-reports {"cycle_id":"RE-C609","revision":1,"review_baseline":2774,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2775, "iteration_id": "Iteration2775", "cycle_id": "RE-C609", "started_utc": "2026-12-20T21:25:22.597281+00:00"} -->

<!-- re-report {"iteration": 2775, "iteration_id": "Iteration2775", "cycle_id": "RE-C609", "outcome": "completed", "body_sha256": "024e6d1fbc589f9f44fb26a172be4141a64cc9d834d16c9b4022c0400edb4ee9"} -->
## Iteration2775 (RE-C609 r1/G3): paired accessory side shown and swapped

- The saved owner-item view now names a selected worn accessory's paired cell from the record's own owner flags (`rings left/right`, `bracelets left/right`, or `no side flag`) and offers one swap action when a worn paired record is selected on a working copy under `runs/`.
- Invoking it: fresh `NativeSave` -> `swap_worn_pair(pair)` -> two identical rebuilds -> `load_world` reread confirming the side flags exchanged with unchanged reference order and worn count -> temp file + `os.replace` -> `read_save_state` rebuild of the view.
- Both sizes: the rings pair (reference 233 right, 236 left) is exchanged to left/right, the rebuilt detail line names `rings left`, the working copy sha256 changes, and the fixture outside `runs/` keeps the action disabled with unchanged bytes.
- Boundary: the natural refusal case (a pair with no occupied cell or ambiguous flags) is not reachable in the admitted save - both pairs are fully occupied and every worn paired record carries a side flag; the handler still reports named refusals without writing.
- pair_swap 1 OK (16 s), saved_owner 4 OK, transfer_persists 1 OK, test_save_editor 24 OK, test_journal_hud 10 OK. evidence/rl5-paired-side-swap-20261220.json.
<!-- /re-report -->
