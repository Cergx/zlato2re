# Iteration1264 — RE-C062 r1/G2 — PARTIAL (bounded mover integrated + accepted)

Durable begin `2026-10-27T01:55:35Z`, third start (3/4 interval, 3/10 cycle).

## Implementation (plan step 2)

- `replay/l13_movement.py`: `L13Movement` on the 17 native-traversed cells with
  21 proven edges; direct steps only; fail-closed domain/edge guards preserving
  motion/session; shared 12×9 geometry and scenario tick constants.
- `replay/input_play.py` L1_3 branch only (RL_5 untouched): mover construction,
  domain/entity/destination overlay, ground-click routing after dialogue/HUD
  guards with viewport-crop mapping, 16ms tick. Debug Player/arrows/pan intact.
- `replay/README.md`: bounded-mover section with PORT_ONLY limits.
- `tests/test_l13_movement.py`: 7 boundary tests (arrival, long leg, refusals,
  noop, bad start, idle).

## Verification

- Unit: 7/7 new; regression: ground-movement 32/32; viewer smoke passed.
- Real-Tk fitted scales 1+2: command→arrival `(280,71)` world `(3370,643)`;
  outside-domain refusal holds session; advance ablation shows loss, exact
  restoration, retry arrival `(279,71)`; zero callback exceptions; visible quit,
  destroyed root, mainloop returned. Manifests `attempt1/scale{1,2}`: passed.
- Domain outline + arrival dot visibly render (`domain-proof.png`).
- One real bug found by acceptance and fixed: `advance()` crashed when the
  arrival reset ran inside the tick loop (`_step_velocity(None)`); guarded.

## Why PARTIAL

Motion is calculated PORT_ONLY on proven cells, not native route parity;
Kotar/owner/Journal not yet linked to walking; steps 3 (serial consumer) and 4
(refusal/recovery) remain open. C062 acceptance remains open.

No native game launched for integration. Evidence `product-iteration-1264.json`.
