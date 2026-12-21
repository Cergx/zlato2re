<!-- re-reports {"cycle_id":"RE-C623","revision":1,"review_baseline":2828,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2829, "iteration_id": "Iteration2829", "cycle_id": "RE-C623", "started_utc": "2026-12-21T07:34:58.064392+00:00"} -->

<!-- re-report {"iteration": 2829, "iteration_id": "Iteration2829", "cycle_id": "RE-C623", "outcome": "completed", "body_sha256": "64f33c9881a0921565d414634c63118c85e0c28e748559c7efe0b4df5fd7adf6"} -->
## Iteration2829 (RE-C623 r1/G3): pre-load attach - reload not delivered

- Attached the observer BEFORE the load (90 s window): this time READY fired with
  the actor list, and the pump watch bound at the first entry hit after the sheet
  opened (524PUMP... 50299 PUMP hits, 1 PUMPWATCH_BOUND).
- The in-game reload that would re-populate the watched list was not delivered in
  the window: Esc twice reached the in-game menu (Загрузить at 512,216), but the
  in-game picker's three populated rows could not be identified as base slot1 by
  their preview clocks before the window ended.
- PUMPWRITE = 0: the writer stays unidentified. This is a delivery failure of the
  timing route, not a completed negative.
- Next start: use the in-game Выход route to the main menu (identified picker) if
  it stays in-process, or read each in-game row's preview clock before selecting.
- No port change.
- evidence/rl5-c623-preload-attach-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2830, "iteration_id": "Iteration2830", "cycle_id": "RE-C623", "started_utc": "2026-12-21T07:43:02.274111+00:00"} -->

<!-- re-report {"iteration": 2830, "iteration_id": "Iteration2830", "cycle_id": "RE-C623", "outcome": "completed", "body_sha256": "b13624a785bb48aafa0643d7382ead6f71e6c3419706ba43914a04a04002a800"} -->
## Iteration2830 (RE-C623 r1/G3): armed window - no write

- Pre-load attach with a 150 s window: READY, the pump watch bound to obj+0x48.
- Triggers while armed: combat entry (Space), sheet reopen, and an in-process
  reload of the same save (in-game picker page I row 2 identified by its preview
  clock 21:14 11.09.1125; the world view after it shows the load happened).
- 0 PUMPWRITE over 168340 events. If a load recreates the sheet object at a new
  address, an address-bound watch can never catch the new population - the
  timing route would be structurally blocked (inference, object address not
  compared before/after).
- The capture driver hit its bash deadline; the observer finished on its own
  (END/DETACHED) and the guest died after detach as recorded.
- No port change.
- evidence/rl5-c623-armed-window-no-write-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2831, "iteration_id": "Iteration2831", "cycle_id": "RE-C623", "started_utc": "2026-12-21T07:51:58.182324+00:00"} -->

<!-- re-report {"iteration": 2831, "iteration_id": "Iteration2831", "cycle_id": "RE-C623", "outcome": "completed", "body_sha256": "4ab491c41efc4eab3e72a43095eced16699a5890946927189a6eeeb8bce863c3"} -->
## Iteration2831 (RE-C623 r1/G3): the object is a singleton

- Retained-log analysis of the 2830 window: every PUMP hit carries the same
  ECX (66703336) - the sheet object is a singleton and did not change across the
  in-process reload. The recreation reading recorded at 2830 is superseded.
- The absent write therefore means the reload did not rebuild the watched list
  (or no load occurred at that click) - both unknown.
- The timing route stays failed, now without the recreation explanation. No
  writer identified; no port change.
- evidence/rl5-c623-singleton-object-20261221.json.
<!-- /re-report -->
