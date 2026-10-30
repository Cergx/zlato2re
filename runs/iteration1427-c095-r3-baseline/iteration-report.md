# Iteration1427 — RE-C095 r3 post-Save baseline (COMPLETED)

Durable start `2026-10-30T06:00:48.232918+00:00`; cycle RE-C095 r3/G2/N3,
baseline1422, review baseline1426, review by1429. Fifth start5/10: repair ONLY
the retained observer per the r3 plan — capture the post-Save baseline
immediately after the intentional Save and retain it through Restart/Load/
edge/Quit — then run one connected both-scale ordinary route.

## Observer repair (harness only, no product change)

- `post_save_baseline` + `post_save_checkpoint_files` captured immediately
  after Save, before Restart. Late overwrite at old line 1879 removed.
- Final slot comparison and outer expected pair derive from post-Save, not
  final after-input.
- Repeated-refresh helper and display-edge block compare selection plus BOTH
  files/absences around the operations.

## Consumer proof (attempt1 PASS both scales, 28.26s)

- Harness `runs/iteration1427-c095-r3-baseline/acceptance.py` (SHA256
  `1fa58c6beed94eee16764a49fa4ade089befac7e4c1070d96a8bcaa5f939ea68`).
- Scale1 `.../viewer-scale1/acceptance.json` (SHA256 `17e65d5c...`);
  scale2 `.../viewer-scale2/acceptance.json` (SHA256 `7bc178a7...`).
- `post_save_baseline == selected_checkpoint_state_after_input` at both
  scales (slot1 1272 bytes `a258fc46...`, slot2 absent) through Restart,
  Load, projection fault/recovery and Quit. Fresh→saved contrast true;
  display matched the strict-reader document. Retained r1/r2 proof intact
  (startup flag, code0/code1 joins, removal/reunion, read-only refresh,
  edge failure with exact recovery, settled walk/dialogue, clean Quit).
  Each scale: 142 gates, 34 inputs, 13 joins, 38 screenshots, 16 readouts.
- One intermediate harness-only failure retained (builder dropped the
  `after_text` capture line; restored).

## Scope

Calculated PORT_ONLY only; no native AI/follow/combat/movement, save/world
parity, or native party-HUD parity. Review by1429; no cycle close/reset.
