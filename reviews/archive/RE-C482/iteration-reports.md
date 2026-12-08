<!-- re-reports {"cycle_id":"RE-C482","revision":1,"review_baseline":2626,"N":2,"execution_status":"bounded_static_only","authorized_starts":2} -->

# Active autonomous RE iteration reports

RE-C482 r1 — one bounded read-only combat analysis cycle.
Baseline/review baseline 2626; maximum two starts. No start until verified
activation, acknowledged C481 reporting and live entry gates. C481's
zero-start reports are archived verbatim in `reviews/archive/RE-C481/`.

<!-- re-start {"iteration": 2627, "iteration_id": "Iteration2627", "cycle_id": "RE-C482", "started_utc": "2026-12-01T18:34:41.438851+00:00"} -->

<!-- re-report {"iteration": 2627, "iteration_id": "Iteration2627", "cycle_id": "RE-C482", "outcome": "partial", "body_sha256": "a4766178924e9f5770483c6731c9a71aae9b655af87abdf13acba4a0d5d3efd2"} -->
C482: read-only static ordinary-attack trace.
- Chain 0x120c80a4/host -> 0x140294a0 -> 0x14017aa4 -> 0x1401bbcc -> 0x14055c58 -> 0x1401ccac -> 0x14019674.
- RNG inclusive/one LCG draw; round half-away; base factor 1-0.01*iVar5, optional1.15, floor1; conditional 5% ENERGY/LIFE.
- Calculated seed12345 example only; ordinary target/action/resource admission and receiver+0x164 condition unbound; no runtime/product.
<!-- /re-report -->
