# Iteration1425 — RE-C095 r2 completion (COMPLETED)

Durable start `2026-10-30T05:41:18.281871+00:00`; cycle RE-C095 r2/G2/N3,
baseline1422, review baseline1424, review by1427. Third start3/10: close the
two r1 partial gaps in one connected both-scale ordinary consumer route.

## Product change (display text only)

- `replay/input_play.py`: startup `policies=None` branch now reads
  `stored order: unavailable (no live policy state); not code 0; flag=absent
  (not evaluated)`. No evaluate/apply/admit/save/load call added.
- `tests/test_live_companion_order.py`: startup case strengthened to require
  the explicit flag text on the actual startup branch (failing-before shape:
  old text omitted it).

## Consumer proof (attempt1 PASS both scales, 28.10s)

- Harness `runs/iteration1425-c095-r2-completion/acceptance.py` (SHA256
  `11257e04ff43534e9c5547dac742cf3403c5e5ad921f6b0cc446a3fa1a935072`).
- Scale1 `.../viewer-scale1/acceptance.json` (SHA256 `45610e5c...`);
  scale2 `.../viewer-scale2/acceptance.json` (SHA256 `541697cc...`).
- Startup widget shows unavailable order AND flag absent/not-evaluated at
  both scales. Publication reordered Save→Restart→Load: restart-first shows
  fresh unknown order/flag, Load restores saved code1/flag1 with
  `fresh_to_saved_contrast: true`; live display matched the strict-reader
  saved document. Retained r1 proof intact (code0/code1 joins, removal/
  reunion, read-only refresh, display-edge failure with exact recovery,
  settled walk/dialogue, clean Quit). Each scale: 142 gates, 34 inputs,
  13 joins, 38 screenshots, 16 live readouts.
- Invariants: selected slot1, configured save digest unchanged,
  post-Save byte baseline retained through Restart/Load/edge,
  source/config/consumed-input pins unchanged, no callback errors.
- One intermediate harness-only failure retained (outer gate needed the 1423
  publication-aware semantics retargeted to the new run tag).

## Scope

Calculated PORT_ONLY only; no native AI/follow/combat/movement, save/world
parity, or native party-HUD parity. Review by1427; no cycle close/reset.
