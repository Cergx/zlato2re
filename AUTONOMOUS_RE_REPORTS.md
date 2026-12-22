<!-- re-reports {"cycle_id":"RE-C665","revision":2,"review_baseline":2983,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2984, "iteration_id": "Iteration2984", "cycle_id": "RE-C665", "started_utc": "2026-12-22T19:58:10.507798+00:00"} -->

<!-- re-report {"iteration": 2984, "iteration_id": "Iteration2984", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "05c04dffae18304ffcf2dfeccd125d4e5917a5650e51a74f848f092ee8565fc0"} -->
# RE-C665 r2 start 2984 — PK4 corrective: run CONFIRMED (2982 refutation withdrawn)

Outcome: completed. The independent review was right on all three counts: the 2982 double-click probe used the 0.35 s settled hold plus a 0.3 s pause (DOWN→DOWN ≥650 ms > the machine's DoubleClickSpeed 500 ms, verified in HKCU), ran the double leg in reverse, and averaged in an arrival-deceleration sample. Historical 2982 evidence is not rewritten; this is the corrective record.

**Discriminating redo** (locked gate→west_end segment, hero settled at rest each trial, fixed interleaved sequence S×3 + doubles @100/150/200/250 ms ×2, 40 ms holds, continuous 0.1 s sampler): actual DOWN→DOWN intervals recorded 101.5–251.9 ms (in band). Single-click middle-segment speeds: 104.1–105.3 px/s (leave→arrive 8.21 s). Every double interval, both repeats: **205.3–210.2 px/s** (leave→arrive 4.15 s) — run confirmed at all four intervals by the pre-registered criterion (≈2× gain). Entity flags stayed 66 in all trials (no animation discriminator available).

**Mechanism fixes** (`automation/native_delivery.py`, offline unit-pinned): `double_click_screen` now schedules the second DOWN from the first DOWN's actual timestamp with short holds and emits actual down/up + DOWN→DOWN/UP→DOWN; `goto(run_interval_ms=…)` wires run for **prep routes only** (priced legs stay single-click); `watch_arrival` settles after midload inside its existing budget (`arrived` only on grid match, reappear-elsewhere `no_transition`, unresolved absence `midload`).

**Claims corrected:** the AGENTS.md double-click prohibition and the skill's PK4 "REFUTED" entry now state the confirmed run (with the 2982 flaw named). Limitations: one locked open segment from rest; long-order/combat persistence untested; game-side double-click receipt unobserved (confirmed scope = emitted 100–250 ms intervals at 40 ms holds); PK3 still not observed.

Evidence: `evidence/rl5-c665-pk4corrective-2984-20261222.json`. Cleanup: game+runner terminated, disposable reset verified.
<!-- /re-report -->
