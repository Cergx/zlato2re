# RE-C500 r1/G3 final review — CLOSED BLOCKED at 1/1 (failed acceptance, safe abort)

**Decision: `close_blocked` → RE-C501 r1/G3/N1, paused administrative handoff.** The assignment asks `close_failed`; the workflow's genuine-close statuses are `completed|partial|blocked|superseded` (`verify-transition` rejects anything else), so the honest mapping is **blocked**: the bounded acceptance (factor terms captured and forecast) was not met, zero live capture occurred, and the run aborted before any input per the operator's rule. The failed iteration 2636 is preserved verbatim in the archives, closure and `outcomes.failed`. Sole authorized start 2636 is the canonical failed report; none partial/completed/interrupted/unfinished/unreported. No carry-over. One verified C500 reporter is required after activation; C501 has no reporter.

## Verified behavior and limits

Preflight PASS on the synthetic target: `full` delivered 16 factor-path rows in order (`FACTOR_CALL` + 14 `F_*` + `FACTOR_RETURN`), max 4 slots, sampled values equal to the controlled terms, and the exercised path is the empty-resource row (`row_index=-1`, `range_mode=0x40`); `flat`/`early` calculator paths completed. One automatic launch (PID 10248, nonce `863233eea2e661b2`): main-menu gate passed, focus/foreground verified, Phase A attached and logged `LOAD_ALLOWED`. The driver's load-menu/slot0 clicks did not select slot 0 (row means 136.2 vs 137.8, requires row0 > row1 + 3); the activate click was not sent, so no acknowledgement, scene snapshot, READY, Phase B or strike. Cleanup verified: Phase A terminated, no owned processes, `slot0.sav` and source `6c838fdb…` unchanged. No retry, INT3, writes, product change or `/loop`.

Selectively verified: run-file digests match `evidence/product-iteration-2636.json`; `iteration-report.md` raw `1c1f349b…` and stripped `556d582b…` match evidence and the finish marker; `preflight.json` `994c5c5f…`, `session.json` `7bea303f…`, `load-allowed.json` `69e98736…`, `cleanup.json` `5810dd3a…`. Validator 2965 files / 0 failures taken from assignment accounting, not re-run.

Limits, plainly: no factor terms, no READY session, no attack; the extended observer schedule is preflighted only. The retained slot-1 menu coordinates and highlight gate do not transfer to slot 0 at this window geometry. No new gameplay, admission, parity or measured optimization.

## Why blocked, not partial

Prior preflight-pass/live-miss cycles closed partial because their iterations were outcome `partial` (readiness/miss data retained). Here the iteration is outcome `failed`: the session ended before any input could reach the strike, so no acceptance sub-step beyond preflight qualification was met. Preflight qualification is a retained intermediate, not acceptance. Blocked records that honestly.

## Why a paused handoff, not another attempt

The demonstrated gap is the automatic load route: the next attempt needs measured load-menu geometry (client rectangle, slot row bands) and a slot-0 highlight predicate, preflighted before any launch. That measurement is not scheduled here and no launch or retry is authorized. C501 is therefore schema-only (both baselines 2636, N1, zero authorized starts): verify/acknowledge the single C500 reporter, then remain paused. `UA-C023-ATTACH` stays optional; RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.

## Default handoff

Independently verify and bind this specialist result to the pending C500 review, verify `reviews/transitions/RE-C500-to-RE-C501.json`, align STATE and activate. Expect `activated_reporting_pending` for C500. Keep `Iteration: 2636`, mode, STOP, owner, roles and STATE history/high-water. Dispatch exactly one C500 reporter from `reviews/archive/RE-C500/reporter-inputs.json` with freshly sampled parent-clock `recorded_utc`; verify and acknowledge it, then remain paused in C501. No C501 reporter, start, launch, retry or `/loop`.
