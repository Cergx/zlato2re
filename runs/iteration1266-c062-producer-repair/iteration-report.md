# Iteration1266 — RE-C062 r2/G2 — PARTIAL (producer repair + ordinary-path proof)

Durable begin `2026-10-27T02:16:10Z`, first r2 start (1/3 interval, 5/10 cycle).

## Repair (r2 step 1)

- Edge audit: 15 sampled directed legs, all 8-adjacent; pruned 6 unsupported
  pairings (unrouted commands, unproven reverses, sample-gap edge, long reverse).
  `SAMPLED_EDGES`/`ADMITTED_EDGES` now explicit; `PROVEN_EDGES` is their union.
- Coordinate join: world↔cell 12×9 exact; cursor→world per-command convergence;
  camera transform UNKNOWN but unused. Fixed viewer click mapping to crop-zoom
  math (the old full-scene mapping mistargeted) + missing L1_3 notice label.
- Timing: RL_5 scenario constants kept as explicit PORT_ONLY policy.

## Ordinary-path acceptance (scale 1, passed)

Captured bound `on_image_click` with live crop geometry; visible `Quit viewer`
button: ordinary command→arrival `(280,71)`/`(3370,643)`, outside-domain refusal
holding session, advance ablation loss/restoration/retry arrival, zero callback
errors, mainloop returned, root destroyed.

## Why PARTIAL

Native query-path producer still open; scale-2 ordinary run pending; serial
consumer on the repaired mover pending; steps 2–4 continue.

Tests 10/10, ground-movement 32/32, smoke passed. Evidence
`evidence/product-iteration-1266.json`. No native game.
