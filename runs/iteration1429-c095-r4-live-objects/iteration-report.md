# Iteration1429 — RE-C095 r4 live objects (COMPLETED)

Durable start `2026-10-30T06:18:43.261515+00:00`; cycle RE-C095 r4/G2/N3,
baseline1422, review baseline1428, review by1431. Seventh start7/10: repair
ONLY the retained observer per the r4 plan — resolve CURRENT movement/
presentation from the ordinary refresh/load closure cells at snapshot time —
then run one connected both-scale ordinary route.

## Observer repair (harness only, no product change)

- `resolve_live_objects()` re-resolves CURRENT movement/presentation from
  live closure cells and records current-vs-retired identity (both differ
  after publication, as the review predicted).
- `semantic_snapshot` reads CURRENT objects via live keys published around
  the edge snapshots; fault/recovery comparisons use the same live objects;
  startup dict never mutated. Post-Save baseline, outer gate, refresh/file
  snapshots and all r3 behavior retained.

## Consumer proof (attempt1 PASS both scales, 28.00s)

- Harness `runs/iteration1429-c095-r4-live-objects/acceptance.py` (SHA256
  `0a49edbb08de671fc4e3d6fbe8ce4ebe4f5bb288fae255690082bf096c20b8d9`).
- Scale1 `.../viewer-scale1/acceptance.json` (SHA256 `41a8ad41...`);
  scale2 `.../viewer-scale2/acceptance.json` (SHA256 `edac3a29...`).
- Live-vs-retired identity recorded with settled/closed live state at both
  scales; edge fault/recovery compare CURRENT objects; post-Save == final;
  fresh→saved contrast true; 16 readouts/scale; 142 gates, 34 inputs,
  13 joins, 38 screenshots; clean Quit.

## Scope

Calculated PORT_ONLY only; no native AI/follow/combat/movement, save/world
parity, or native party-HUD parity. Review by1431; no cycle close/reset.
