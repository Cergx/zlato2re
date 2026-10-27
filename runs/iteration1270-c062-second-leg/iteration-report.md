# Iteration1270 — RE-C062 r3/G2 — PARTIAL (adaptive extension, no new gaps hidden)

Durable begin `2026-10-27T02:48:09Z`, second r3 start (2/3 interval, 9/10 cycle).

## Adaptive native run (`adaptive-run/`, COMPLETED, cleanup ok, inputs intact)

8-round current-cell probing, same actor 22. Rally auto-move confirmed again
(with delayed start). `(278,71)` accepted again. Rally-continuation transit
sampled adjacently `(291,86)`→…→`(294,89)` under live destination; commanded
returns `(294,89)`→`(293,89)`→`(292,89)` with before/after join.

## Domain extension (honest)

23 sampled cells, 22 sampled directed edges (all 8-adjacent verified), 2 admitted
pairings unchanged. Entry `(287,80)`→`(291,86)` explicitly unclaimed gap.
Mover/tests/README updated; ordinary-path scale-1 re-passed; 12/12, 32/32, smoke.

## Why PARTIAL

Connected second leg still needs the gap bridged; owner/item/Journal chain and
query-path producer open. ONE r3 start remains (1271) before the hard-max review.

Evidence: `evidence/product-iteration-1270.json`. Driver: `drive.py` + adaptive
sampling. No other production change.
