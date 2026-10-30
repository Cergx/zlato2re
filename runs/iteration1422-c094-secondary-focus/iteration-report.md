# Iteration1422 — RE-C094 r3 secondary-focus direct probe (COMPLETED)

Durable start `2026-10-30T04:38:34.174904+00:00`; cycle RE-C094 r3/G2/N3,
review baseline1421, review due by1424. One meaningful milestone: the original
group3 secondary-focused refusal, in one connected ordinary-viewer route per
scale, with groups1/2/4/5 preserved from reviewed r2 attempt2.

## What ran

- Retained base: `runs/iteration1421-c094-policy-route/acceptance2.py`
  (SHA256 `43e4bdc3fe0356149a4df6b24386c8250ebf02377a08a9bdbeb894d15edfbea7`).
- Generated harness: `runs/iteration1422-c094-secondary-focus/acceptance3.py`
  (SHA256 `fc32cc607c3ded31feda6200e5b1810789a2ac634d41c161b5cff5481aeda33b`).
- Command: `python runs/iteration1422-c094-secondary-focus/acceptance3.py attempt1`.
- Result: success at both fitted scales (1024x768 and 512x384); elapsed 19.47s.
- Scale acceptances:
  - scale1: `runs/iteration1422-c094-secondary-focus/attempt1/viewer-scale1/acceptance.json`
    (SHA256 `50f854a7856f1b0948ea3e7f57607cac03548e56555e54e70d911fcfbf8b891d`).
  - scale2: `runs/iteration1422-c094-secondary-focus/attempt1/viewer-scale2/acceptance.json`
    (SHA256 `2d56330dc8a4946eb24f6c0b761cb3dfecc153c3ac5d80015bdbf5d7230df86f`).

## Group3: secondary-focused refusal (direct handler probe, not Win32 delivery)

With the owned BoilingBlood PORT_ONLY preview open, the harness focused its
actual Close Button child and verified the focused widget's toplevel is the
owned secondary Toplevel (same secondary HWND, distinct from the primary
target HWND). It then called the CURRENT captured Key handler directly with
keysym1/state0 on that actually focused secondary widget:

- handler result `null` (focus-ineligible refusal, no fallthrough);
- current dialogue page unchanged;
- dialogue/non-clock mover fields unchanged;
- dispatcher not called;
- no held digit recorded or left behind.

The artifact records this under `secondary_focus_direct_probe` with
`kind: direct_handler_probe_not_win32` and an explicit delivery claim stating
no Win32 SendInput was delivered to the preview HWND. No physical-repeat claim.

After the probe, the connected route restored/closed the preview, restored
primary noneditable focus, and release/repress of the same digit selected the
CURRENT generated row; settled continuation, checkpoint/slot invariants and
clean Quit completed in the same route.

## Preserved groups

- Groups1/2/4/5: preserved from reviewed r2 attempt2 within the same connected
  route (pointer4391 opens generated orders; Win32 top-row2 selects4462/code0
  and, after legitimate re-entry, top-row1 selects4443/code1; acknowledgement
  568 selected/closed with named-member readbacks; dispatch-edge disconnect
  with pointer positive control and exact restoration; settled walk/re-entry;
  clean Quit).
- Refusals intact at both scales: modified, editable, secondary-window-open,
  wrong-scene, stale-pointer-callback-epoch, closed-context.
- Policy branches `code0` and `code1` present at both scales.
- Slot/checkpoint invariants: selected slot1 and both checkpoint absences
  unchanged; source/config/consumed-input pins unchanged.
- Each scale: 108 gate observations, 29 input records, 13 input joins,
  24 full-root screenshots, no callback errors.

## First attempt failure (harness-only, retained)

The first generated probe expected the focus-ineligible secondary digit to
take the held-repeat branch (`'break'` + held digit recorded). The actual
product behavior is the focus-eligibility refusal: the handler returns `None`
before the held set is touched. The builder was corrected to assert that
shape; attempt1 then passed. No product-source change.

## Scope

Calculated PORT_ONLY only; no native key, actor, AI, wire, reply-effect, save
parity, native game input, or memory write. Full C094 acceptance remains
pending r3 review by1424; no cycle close, REPORTS reset or reporter.
