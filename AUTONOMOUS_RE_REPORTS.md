<!-- re-reports {"cycle_id":"RE-C364","revision":2,"review_baseline":2267,"N":3} -->

# Active autonomous RE iteration reports

RE-C364 r1/G3/N3 — Produce one source-backed P55 merchant stock record.
Cycle baseline2266; review baseline2266; interval0/3, cycle0/10. Next2267 only after verified C363 close/activation and one acknowledged C363 reporter; review by2269/before2270.
Closed C363 reports: `reviews/archive/RE-C363/iteration-reports.md`.

<!-- re-start {"iteration": 2267, "iteration_id": "Iteration2267", "cycle_id": "RE-C364", "started_utc": "2026-11-27T09:45:38.969713+00:00"} -->

<!-- re-report {"iteration": 2267, "iteration_id": "Iteration2267", "cycle_id": "RE-C364", "outcome": "partial", "body_sha256": "fbc2b898524e83f4ddbd419d532cba752e98e10c7ce2ceba917955741b82bb81"} -->
RE-C364 r1 remains RESEARCH-ONLY/PARTIAL. Reused and hash-verified products 1821, 1826, 800, 921, 2240 and 2241, then decoded current authoritative Server.dll bytes. Full `0x1404B1C0` shows two distinct container handles resolved at entry; `scripts\inventory\%s.inv` formats the third argument, not actor+0xC/+0x10; first loop uses raw min/max (`0x1404E3A4`, `0x1404DBEC`), second loop adds scaled chance/bounds from actor+0x38/+0x3C. Creator `0x14018990` allocates first container into actor+0xC and second into actor+0x10, passing both plus the SEF `scr_inv` buffer to the dual routine. Container initializer `0x1404BC04` inserts into manager+0xC map; Server.dll has no `trade:`/`person:` literal, and the authoritative P55 SEF has no such fields.

First missing edge: no source joins either container to trade-stock versus personal ownership, or one `inv009_armor_trader` row to a positive loader-produced quantity under world/RNG gates. Per plan, no producer, preview or purchase code was installed. Validator failures: 0. Early review requested.
<!-- /re-report -->
