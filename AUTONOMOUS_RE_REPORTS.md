<!-- re-reports {"cycle_id":"RE-C621","revision":1,"review_baseline":2810,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2811, "iteration_id": "Iteration2811", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:06:05.329069+00:00"} -->

<!-- re-report {"iteration": 2811, "iteration_id": "Iteration2811", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "8de94812c36eeefc9de3ca857b2342ac64ee229f24ac1754fccb61bfd452f9ea"} -->
## Iteration2811 (RE-C621 r1/G3): anchored static census - first pass

- FUN_14007e20: sheet cache reload - copies 0x47 dwords from a vtable-provided
  sheet block into this+0x50, then calls slots +0xc/+0x10; provider unresolved,
  no compares.
- FUN_14050dd0: status/ctx record merge over actor+0x110c (count +0x14f4) with a
  bitmask filter - container source is the status list, not worn/backpack.
- FUN_14007fb0: modifier manager filtering by id over mask sets; no direct
  level or con-word compare in the decompiled C (offsets behind pointers).
- No aggregation reader identified yet; no classified path reproduces the
  retained readouts. Next anchors: FUN_1400d610 and the getter family,
  FUN_1403210c (loader), FUN_1401ec40 (worn serializer).
- No load, no port change. evidence/rl5-c621-anchored-census-first-pass-20261221.json.
<!-- /re-report -->
