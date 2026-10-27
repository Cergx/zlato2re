# Iteration1268 — RE-C062 r2/G2 — PARTIAL (refusal/recovery joined; interval spent)

Durable begin `2026-10-27T02:31:58Z`, third r2 start (3/3 interval, 7/10 cycle).

## Consumer refusal/recovery (scale 1, passed, zero callback errors)

- Command-disconnect FIRST in the live serial consumer: only the command
  connection broken, loss observed (cell held, settled), exact restore,
  ordinary-click retry arrives `(280,71)`. Then walk, Kotar entry, refusal,
  visible Quit.
- Real required-input refusal: corrupted `slot1-rl5-movement.json` (consumed by
  `L13Movement` construction) fails the viewer closed, rc=1, readable
  `JSONDecodeError`, no window. Exact same-path restoration (sha match, no cache
  reset) + passed post-restore serial. Source file byte-identical afterwards.

## Why PARTIAL

Owner/item/Journal/pan still outside the chain; query-path producer open.
R2 interval spent (1266–1268, 3/3); mandatory review due before any 1269.

Evidence: `evidence/product-iteration-1268.json`. Harness: `acceptance.py`;
`source-preimage.json/.sha256`, `source-refusal.json`. No native game.
