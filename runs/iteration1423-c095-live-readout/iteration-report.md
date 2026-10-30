# Iteration1423 — RE-C095 r1 live companion/order readout (COMPLETED)

Durable start `2026-10-30T05:02:25.995513+00:00`; cycle RE-C095 r1/G2/N3,
baseline/review1422, review due by1425. First start1/10: expose the EXISTING
live roster/stored-order state as a read-only LIVE label and prove it in one
connected both-scale consumer route.

## Product change (read-only display only)

- `replay/input_play.py`: pure `_live_companion_order_text(members, policies)`
  helper (reads roster + `AllyPolicyState.readback`; never evaluates, applies,
  admits, saves or loads); RL_5 `live_companion_order_label` widget next to
  the checkpoint status; `refresh_live_companion_order()` publisher hooked
  into `refresh()`. Unknown order is explicit unknown, never code 0; missing
  flag is not evaluated; absent member never claims an active order.
- One intermediate edit deleted `refresh_zemfira_target()`; restored verbatim
  from HEAD (harness-only repair, no semantic change).
- `tests/test_live_companion_order.py`: 6 focused tests (unknown-not-zero,
  absent-not-active, unavailable-not-zero, code0/code1 text, read-only,
  broken-state-raises). `tests/run_all.py` floor entry added.
- `replay/README.md`: live readout section added.

## Consumer proof (attempt1 PASS both scales, 27.91s)

- Harness `runs/iteration1423-c095-live-readout/acceptance.py` (SHA256
  `afcda59b8350106e5df6d9a7fd6d0b09c324eb0b96c97614803b1f8d127655a5`).
- Scale1 `.../viewer-scale1/acceptance.json` (SHA256 `2eb9add6...`);
  scale2 `.../viewer-scale2/acceptance.json` (SHA256 `ebb6584d...`).
- 16 live readouts per scale: initial unknown, code0/code1 joins with
  named-member readbacks, read-only refresh check, removal absent, reunion
  present, ordinary Save/Load publication (display matched the strict-reader
  saved document), ordinary Restart (configured fresh session), one
  display-projection failure edge (failed closed visibly, exact callable
  restore, SAME refresh recovered CURRENT text), settled walk/dialogue,
  clean Quit. Each scale: 142 gates, 34 inputs, 13 joins, 38 screenshots.
- Invariants: selected slot1, configured save digest unchanged,
  source/config/consumed-input pins unchanged, no callback errors.
- Intermediate harness-only failures retained: label capture via Label
  registry (play-local widget); initial/reunion/restart expectation
  corrections; slot/outer checkpoint re-baseline after the intentional Save.

## Scope

Calculated PORT_ONLY only; no native AI/follow/combat/movement, save/world
parity, or native party-HUD parity. Review due by1425; no cycle close/reset.
