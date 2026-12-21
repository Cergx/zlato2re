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
