# Iteration1426 — RE-C095 r2 visual verification (COMPLETED)

Durable start `2026-10-30T05:48:10.430549+00:00`; cycle RE-C095 r2/G2/N3,
baseline1422, review baseline1424, review by1427. Verification start2/3, no
new runtime/input: visually verify the retained Iteration1425 both-scale r2
gap closure (existence/hash checks are not visual acceptance) and rerun the
full suite with the strengthened focused test registered.

## Visual verification (4 screenshots inspected, not hash-checked)

- Scale1 `04-live-initial-unknown-order.png`: LIVE label shows unavailable
  order AND flag=absent (not evaluated), next to the initial Zemfira page
  with key1/key2 hints; fitted scene and controls intact.
- Scale1 `34-live-after-restart-before-load.png`: LIVE label shows fresh
  unknown order/flag after Restart (unavailable/no-live-policy-state, flag
  absent/not-evaluated); Save/Load/Restart controls enabled at the settled
  boundary.
- Scale1 `35-live-after-load-publication.png`: LIVE label shows restored
  code1 CMD_ALLY_ALL_TARGET/flag1 with AI-unsupported note after Load;
  scene and controls intact.
- Scale2 `35-live-after-load-publication.png`: same code1/flag1 LIVE
  semantics at 512×384; fitted scene undiminished, dialogue and Quit
  controls available.

## Suite

Full `python -B tests/run_all.py`: 665 tests OK (356.91s), including the 6
`test_live_companion_order` tests with the strengthened startup-flag
assertion.

## Scope

No product/test/doc change; no runtime/input. Calculated PORT_ONLY only.
Review by1427 (one interval start left); no cycle close/reset.
