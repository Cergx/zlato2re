<!-- re-reports {"cycle_id":"RE-C502","revision":1,"review_baseline":2636,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C502 r1/G3: one attended disposable factor-capture session with
manual Quick Save load and one manual strike. Pending verified
activation. Both plan baselines are 2636; 2637 is the only authorized
start and review deadline. No starts or reports yet and none carried
over. The zero-start C501 plan and reports are archived verbatim; no
C501 reporter.

<!-- re-start {"iteration": 2637, "iteration_id": "Iteration2637", "cycle_id": "RE-C502", "started_utc": "2026-12-02T02:51:30.536151+00:00"} -->

<!-- re-report {"iteration": 2637, "iteration_id": "Iteration2637", "cycle_id": "RE-C502", "outcome": "partial", "body_sha256": "585156ea75e8a36e6d179fc49d51f2c549769de863227526f184e26dc76e2a25"} -->
# Iteration 2637 — RE-C502 factor capture (manual load, manual strike)

One authorized attended session, one strike. Manual Quick Save load, manual
Space + LMB on Kotar. No INT3, no writes, no product change, no `/loop`.

## Session

Phase A attached (PID 15872, nonce `160a955a5ca56e9f`) and printed
`LOAD_ALLOWED`. The operator loaded the Quick Save and confirmed Kotar;
the scene gate from memory then read world `0x03f84230`, table `0x03f8aeb0`,
source key 22 `0x10ee8be0`, target key 2 `0x1088b640`, target LIFE 92, bitmap
`ffff7f00`. The nonce ack was written, READY passed 16/16, the extended
schedule (12 call-chain + 14 internal points) armed, and `ATTACK_ALLOWED`
was emitted.

## One strike (same event as C496)

`CALL_CALC` → `DRAW_BEGIN` → `RNG_STEP` → `RAW_RNG_RETURN` → `DRAW_RETURN`
→ `ATTACK_GATE` → `FACTOR_CALL` → `F_LOOKUP6` → `F_BASE` → `F_V20` →
`F_V1C` → `F_V24` → `F_ROW3` → `CONFIG_GATE` → `FACTOR_ROUND` → `RET_CALC`,
event `[22,2,1089,5,0]` (identical to C496).

Captured factor inputs and terms (empty-resource row path):

- `F_LOOKUP6`: a=15, stat6=15, bonus=0, c=0, k14=2, vtable `0x1408f5c0`.
- `F_BASE`: b=20, s54=20, s170=0.
- `F_V20` u3 = −1, `F_V1C` u4 = −1, `F_V24` l = −1, `F_ROW3` row3 = 0.
- `DRAW_BEGIN`: `row_index=-1`, `row_ptr=0`, `range_mode=0x40` — the
  empty-resource row path, as designed.
- `FACTOR_CALL`: key 2, mask 0x40; `FACTOR_ROUND` f32 = 5.46.

Forecast persisted in `factor-forecast.json` **before any FACTOR_RETURN
sample existed**: S = f32(15 + 20·0.334) = 21.68; the term loop is skipped
on the empty-row path (D = 0, X = 21.68); round-half-away gives **percent 22**.
No tuning toward 22 was applied.

## What was not captured

`F_TERM3`, `F_ROW4`, `F_TERM4`, `F_ROWL`, `F_TERML`, `F_X`, `F_H`, `F_P` and
`FACTOR_RETURN` did not fire. The schedule is a single linear chain: after
`F_ROW3` it armed `F_TERM3` (`0x1400a904`), which the empty-row path never
executes, so the rest of the chain (including `FACTOR_RETURN`) was never
armed. `CONFIG_GATE`/`FACTOR_ROUND` fired on the independent slot.

Consequence: the same-invocation equality with `FACTOR_RETURN` is **not**
demonstrated. The pre-round magnitude 5.46 rounds to event magnitude 5, the
same as C496's factor-22 case (4.68 → 5), but that is cross-invocation
consistency, not the required same-call equality.

## Cleanup

`slot0.sav` and the authoritative source stayed `6c838fdb…`; no owned
processes remain; no retry. Next schedule must be branch-aware at the
`F_ROW3` split (empty rows skip the term loop) and keep `FACTOR_RETURN`
armed independently of the term chain.
<!-- /re-report -->
