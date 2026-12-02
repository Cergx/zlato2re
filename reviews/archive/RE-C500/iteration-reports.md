<!-- re-reports {"cycle_id":"RE-C500","revision":1,"review_baseline":2635,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C500 r1/G3: one fully automatic disposable slot0 session with
factor-term capture. Pending verified activation. Both plan baselines
are 2635; 2636 is the only authorized start and review deadline. No
starts or reports yet and none carried over. The zero-start C499 plan
and reports are archived verbatim; no C499 reporter.

<!-- re-start {"iteration": 2636, "iteration_id": "Iteration2636", "cycle_id": "RE-C500", "started_utc": "2026-12-02T02:25:46.650877+00:00"} -->

<!-- re-report {"iteration": 2636, "iteration_id": "Iteration2636", "cycle_id": "RE-C500", "outcome": "failed", "body_sha256": "556d582bd77b236e915fdc968d0333732e074c58662c0eef41b652264792e615"} -->
# Iteration 2636 — RE-C500 automatic session, safe abort at the load gate

One authorized start (`1/1`, N1). One launch. No attack, no INT3, no writes,
no product change, no `/loop`. The run aborted before any input could reach
the strike, per the operator's rule: an unconfirmed load ends the session
without attack.

## Preflight (test process, PASS)

The extended schedule was qualified on the synthetic 32-bit target:

- `full`: 16 factor-path rows in order (`FACTOR_CALL`, `F_LOOKUP6`, `F_BASE`,
  `F_V20`, `F_V1C`, `F_V24`, `F_ROW3`, `F_TERM3`, `F_ROW4`, `F_TERM4`,
  `F_ROWL`, `F_TERML`, `F_X`, `F_H`, `F_P`, `FACTOR_RETURN`), at most four
  simultaneous slots, sampled values equal to the fixture's controlled
  terms (a=6, stat6=6, b=10, u3=5, u4=7, L=9, rows `0x1409e000`, i=100,
  r=50, X=`0x40f00040`, H=`0x3f00f040`, P=22, factor=22, mask 0x40).
- The **empty-resource row path** is the one exercised: `DRAW_BEGIN` recorded
  `row_index=-1`, `row_ptr=0`, `range_mode=0x40`.
- `flat` and `early` cases completed their calculator paths; `early` does not
  reach the factor call, as before.

## One automatic live session

Main-menu renderability gate passed; the game window was focused and verified
foreground; Phase A attached (PID 10248, nonce `863233eea2e661b2`) and logged
`LOAD_ALLOWED`.

The driver then clicked the load menu and the slot-0 row. The slot-0 selection
gate failed: row means `136.2` (slot 0 band) vs `137.8` (slot 1 band), where a
selected slot 0 requires row 0 to exceed row 1 by 3. The activate click was
therefore **not** sent; no acknowledgement, no scene snapshot, no READY, no
Phase B and no strike. The session closed with the save SHA-256 unchanged
(`6c838fdb…`), no owned process remaining, and no input after the failed gate.

## What this leaves

The extended observer, its trampoline preflight and the empty-resource path are
qualified; the live factor terms were not captured. The automatic menu route is
the demonstrated gap: the retained slot-1 click coordinates and highlight gate
do not transfer to slot 0 at this window geometry. A next attempt needs the
load menu measured (client rectangle, slot row bands, highlight predicate) and
its own preflight before any launch; no retry was performed here.
<!-- /re-report -->
