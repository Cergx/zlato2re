<!-- re-reports {"cycle_id":"RE-C622","revision":1,"review_baseline":2818,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2819, "iteration_id": "Iteration2819", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:27:31.500791+00:00"} -->

<!-- re-report {"iteration": 2819, "iteration_id": "Iteration2819", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "12a1ae0e02b0e4799fb0349d7a871d0e866265bac5e44f64cb7f41deb141a283"} -->
## Iteration2819 (RE-C622 r1/G3): runtime capture pre-registered

- Contract from the 2814 listing: at FUN_14007fb0 entry ECX = the sheet object,
  [ESP] = cached base value, [ESP+4] = modifier id.
- Pre-registered capture (runs/re-2819/preregistration.json): id, base value,
  sheet +0x2c/+0x30/+0x3c, +0x44 array, +0x48 count, +0x4c mask, up to 32 records
  of stride 0x14; saves L20 (base slot1), L4 (re-2801), L19 (re-2808); id filter
  {7, 8, 11}; expected reads recorded (if +0x2c is the level the three saves
  differ by exactly those values).
- Known traps: single-use attach (guest may die after detach), hot point (filter
  and hit cap), never terminate the observer.
- No load, no attach, no port change.
- evidence/rl5-c622-capture-preregistration-20261221.json.
<!-- /re-report -->
