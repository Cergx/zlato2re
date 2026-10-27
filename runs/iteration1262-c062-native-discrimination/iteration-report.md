# Iteration1262 — RE-C062 r1/G2 — PARTIAL (native discrimination achieved, no integration)

Durable begin `2026-10-27T00:17:13Z`, single start (1/4 interval, 1/10 cycle).

## Native result (one bounded disposable slot0 run, `live-run/`, COMPLETED, cleanup_ok)

- Loaded pinned slot0.sav (`6c838fdb...`) via the 3-click prefix with a corrected
  green-frame row0 highlight gate (mean-luma gate fails on this menu: 136.2 vs 137.8).
- Same-instance actor join: Server player[0] → registry actor entity 22
  (`0x10ee89f0`, vtable `0x1408e4a8`, pos `[3354,643]`, cell `[279,71]`) ==
  Client selected ID 22. Local 12×9 camera mapping does NOT apply to this L1_3
  actor (world coords ~12.5× the RL_5 scale); client points were resolved through
  the proven cursor-world convergence loop instead.
- One command-time occupancy frame captured (348×348, key `0dfc4a3d...`,
  RL_5-only bounds `[54,64,80,90]` absent — L1_3 domain unmapped, honest limit).
- Two adjacent ground commands REJECTED with destination `[0,0]` while the indoor
  Kotar trigger dialogue was open (`Верховный Жрец Котар: Не задерживайся здесь.`).
  Far command correctly rejected offscreen (negative control).
- One delivered ESC dismissed the dialogue; the actor auto-moved `[279,71]`→`[287,80]`;
  retried adjacent command ACCEPTED: destination `[280,71]`, mid-flight `[282,76]`,
  settled `[280,71]`. First proven delivered ground movement in L1_3 slot0 with a
  same-instance actor/position join and positive/rejected controls.

## Why PARTIAL

Producer attribution (which query path rejects: terrain, occupancy, dialogue gate)
is unresolved; only one delivered command; no mover integration, no Kotar use,
no owner/Journal consumer, no port change. C062 acceptance remains open.

## Method lessons (new)

- Menu highlight gates must use the selection-frame color (green-dominant
  fraction), not mean luma, when rows are near-uniform stone.
- The movement756 `(512,300)` gesture override and entity-1/vtable drift gate are
  RL_5-slot1-specific; L1_3 slot0 needs the pristine click + relaxed identity with
  the authoritative Server/Client join kept.
- Indoor trigger dialogue consumes ground clicks: dismiss (ESC) and re-sample
  before concluding terrain rejection.

Evidence: `evidence/product-iteration-1262.json`. Driver: `drive.py` (+`helpers.txt`,
`sampling.txt`, `plain_mc.txt`, `observe.py`, `live.py`). No production/test change.
