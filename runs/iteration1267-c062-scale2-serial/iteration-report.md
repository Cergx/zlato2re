# Iteration1267 — RE-C062 r2/G2 — PARTIAL (scale-2 + repaired serial consumer)

Durable begin `2026-10-27T02:29:05Z`, second r2 start (2/3 interval, 6/10 cycle).

## Results

- Scale-2 ordinary-path acceptance passed on the repaired mover (command, refusal,
  ablation/restoration/retry, visible quit, zero callback errors).
- Repaired serial consumer passed at scales 1+2 via ORDINARY paths only:
  ordinary-click walk-out with arrival, visible-button Kotar entry with initial
  page/replies, ordinary-path refusal, visible Quit with mainloop return and
  destroyed root. Walk-back retired (reverse edge pruned). Screenshots per phase.

## Why PARTIAL

Owner earning/item/Journal/pan still outside the chain; query-path producer open;
r2 step 4 (source refusal/recovery) untouched. One r2 start remains before review.

Evidence: `evidence/product-iteration-1267.json`. Harnesses: 1266 acceptance
(scale-2 manifest) + `runs/iteration1267-c062-scale2-serial/acceptance.py`.
No production change except none; no native game.
