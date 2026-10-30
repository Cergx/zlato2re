# Iteration1424 — RE-C095 r1 visual verification (COMPLETED)

Durable start `2026-10-30T05:32:07.777342+00:00`; cycle RE-C095 r1/G2/N3,
baseline/review1422, review due by1425. Second start2/3, no new runtime/input:
visually verify the retained Iteration1423 both-scale live readout (the r2
review taught that existence/hash checks are not visual acceptance) and rerun
the full suite with the new focused tests registered.

## Visual verification (4 screenshots inspected, not hash-checked)

- Scale1 `04-live-initial-unknown-order.png`: LIVE label shows present
  (1 companion) + stored order unavailable/not-code-0, next to the initial
  Zemfira page with key1/key2 hints; fitted scene and controls intact.
- Scale1 `18-live-code1-readout.png`: LIVE label shows code 1
  (CMD_ALLY_ALL_TARGET), flag=1, AI-consequence-unsupported, active member,
  next to the code1 acknowledgement; scene and controls intact.
- Scale1 `25-live-removed-absent.png`: LIVE label shows absent (0
  companions) with retained code1 order explicitly not an active member;
  Save/Load/Restart controls enabled at the settled boundary.
- Scale2 `18-live-code1-readout.png`: same code1 LIVE semantics at 512×384;
  fitted scene undiminished, dialogue and Quit controls available.

## Suite

Full `python -B tests/run_all.py`: 665 tests OK (357.27s), including the 6
new `test_live_companion_order` tests. This closes the Iteration1423 report's
"rerun pending" note.

## Scope

No product/test/doc change; no runtime/input. Calculated PORT_ONLY only.
Review due by1425 (one interval start left); no cycle close/reset.
