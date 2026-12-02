<!-- re-reports {"cycle_id":"RE-C512","revision":1,"review_baseline":2641,"N":1,"execution_status":"bounded","authorized_starts":1,"next_iteration":2642,"review_by_iteration":2642,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C512 r1/G3: both baselines 2641, N1, sole authorized start and
review 2642. No starts or reports yet; no carry-over or C511 reporter.
C511's plan and empty reports are archived in `reviews/archive/RE-C511/`.

<!-- re-start {"iteration": 2642, "iteration_id": "Iteration2642", "cycle_id": "RE-C512", "started_utc": "2026-12-02T05:22:38.765821+00:00"} -->

<!-- re-report {"iteration": 2642, "iteration_id": "Iteration2642", "cycle_id": "RE-C512", "outcome": "completed", "body_sha256": "df0311f14731262fa30438e6b3cc36437bd07a79560a84ece7ab3be586b0ee16"} -->
# Iteration 2642 — RE-C512 split forecast/verification, retrospective C510, X 1-ULP

No game launch. One start. No INT3, writes, product change or `/loop`.

## Split stages

- Stage 1 `forecast_stage.py` receives only the invocation inputs
  (`inputs.json`: source 22, target 3, a=15, b=18, u3=u4=l=-1, row3=0,
  terms empty) and persists `forecast.json`.
- Stage 2 `verify_stage.py` (separate process) then opens the saved
  `FACTOR_RETURN` and compares.

## Answer physically absent during forecasting

The forecast ran with cwd `retro/sandbox/`, which contained only
`inputs.json`; the full trace stayed outside
(`../iteration2641-c510/phaseb/hits.jsonl`). `sandbox-proof.json` records the
listing, confirms no answer/trace file in the sandbox, and that
`forecast_stage.py` does not mention the trace, `F_X` or `FACTOR_RETURN`.
After the forecast was written, stage 2 opened the trace and compared.

## Retrospective check on the saved C510 record

Label: retrospective (saved record, not a fresh blind capture).
Forecast: X = `0x41A81894`, percent 21. Verify: `X_equal` true,
`percent_equal` true, captured `FACTOR_RETURN` = 21.

## X 1-ULP localization

Captured `F_X` = `0x41A81894`. The fused-double path gives `0x41A81893`
(old forecast); rounding the product `b·f32(0.334)` to f32 before the add
gives `0x41A81894` exactly. The add precision (f32 vs extended) does not
change the result. Details: `ulp.md`, `ulp.json`.

Residual: the exact x87 store between multiply and add is not sampled by any
current point; the observable X is fully explained by the f32 product
rounding, so no further observation is required for this call.

No game launched; save untouched.
<!-- /re-report -->
