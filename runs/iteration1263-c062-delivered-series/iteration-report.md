# Iteration1263 — RE-C062 r1/G2 — PARTIAL (series robustness + auto-move mapping)

Durable begin `2026-10-27T01:50:57Z`, second start (2/4 interval, 2/10 cycle).

## Native result (`live-run/`, COMPLETED, cleanup_ok, inputs intact)

Same actor entity 22 at `[279,71]`. ESC-first, then three serial adjacent commands:
- `[280,71]`: destination read `[287,80]`; traversed `[282,76]`→`[287,80]`, settled there.
- `[279,72]`: destination `[287,80]`; settled `[287,80]`.
- `[278,71]`: ACCEPTED; full traversal `[282,76]`→…→`[278,71]`, settled exactly.
- Far `[339,131]` rejected offscreen (negative control holds).

Producer mapping: the `[279,71]`→`[287,80]` vector is the engine's own auto-move on
Kotar-trigger-dialogue dismissal (identical vector in 1262 with no accepted command
between ESC and arrival). Clicks issued mid-transit do not retarget until arrival;
only the post-arrival command takes destination. 38 sample rows, 1 world frame.

## Why PARTIAL

Two of three serial commands delivered with traversal; rejection-vs-transit semantics
now mapped. Query-path producer still unresolved; no mover/Kotar/owner/Journal
integration; no port change. C062 acceptance remains open.

Evidence: `evidence/product-iteration-1263.json`. Driver cloned from 1262 with
ESC-first series sampling. No production/test change.
