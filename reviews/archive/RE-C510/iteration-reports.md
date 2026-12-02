<!-- re-reports {"cycle_id":"RE-C510","revision":1,"review_baseline":2640,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C510 r1/G3: baseline and review baseline 2640, N1. Empty at
transition; only start 2641 is authorized, with review at 2641.
C509 plan and reports are archived verbatim: zero starts, no
canonical reports, no reporter and no carry-over. After C510 review
and successor activation, one C510 reporter, then remain paused.

<!-- re-start {"iteration": 2641, "iteration_id": "Iteration2641", "cycle_id": "RE-C510", "started_utc": "2026-12-02T05:00:29.466262+00:00"} -->

<!-- re-report {"iteration": 2641, "iteration_id": "Iteration2641", "cycle_id": "RE-C510", "outcome": "completed", "body_sha256": "81d64b9ca2efe7ac0d8d41df50ed2ee102b3b756f9ef798be518b9f9920a162b"} -->
# Iteration 2641 — RE-C510 retry: guard key 3, percent 21, input forecast matched

One authorized retry, one strike, no turn pass, no further retry. Slot0 copy,
manual Quick Save, out-of-combat approach to the first guard by (267,86).

## Pre-launch gates (PASS)

Fresh synthetic preflight (full7/empty7 target 7 both `FACTOR_RETURN` 22,
explicit 7 accepted, explicit 5 `SKIP_CALL`, `badctx` refused, flat/early,
max 4 slots) and the scene/target separation proof (scene 22,2 readiness kept;
target key bound at `CALL_CALC`/`FACTOR_CALL`).

## Session

PID 20304, nonce `a10b9c1c1fdd1b26`. After the approach: world `0x04134230`,
source key 22, Kotar key 2 LIFE 92; Phase A READY; Phase B armed; 23 actor
rows, 7 candidates (keys 1–7; all flags `0x42`, empty rows); `ATTACK_ALLOWED`
after the re-check. The operator confirmed the guard in front.

## One hit — target key 3, coefficient 21%

Trace: `CALL_CALC [22,3,64,0,0]` → `DRAW_BEGIN` → `RNG_STEP` →
`RAW_RNG_RETURN` → `DRAW_RETURN`=7 → `ATTACK_GATE`=0 → `FACTOR_CALL`
key=3 → `F_LOOKUP6` a=15 → `F_BASE` b=18 → `F_V20/F_V1C/F_V24` = −1 →
`F_ROW3` row3=0 (empty-resource row path) → `F_X`/`F_H` bits `1101535380` →
`F_P`=21 → `FACTOR_RETURN`=21 → `CONFIG_GATE` → `FACTOR_ROUND` →
`FINAL_ADD` → `OUTPUT_STORE` → `RET_CALC`.

Forecast persisted in `factor-forecast.json` **before** reading
`FACTOR_RETURN`: S = f32(15 + 18·0.334) = 21.012; rows empty so D=0,
X = 21.012; round 21. Observed same-call return: 21. **Match true.**

Caveat: `X_matches` is false (the captured `F_X` bits differ from the
recomputed value at the last bit — 1-ulp rounding order); the captured
`F_P` = 21 and the same-call `FACTOR_RETURN` = 21 match the input forecast.

## Contrast

Target key 3 is not Kotar (key 2), it is in the post-approach candidate list,
and its coefficient 21 differs from Kotar's 22 — the target-derived
expectation is demonstrated within one invocation. Key 3 is the attacked
guard's call target; the guard at (267,86) is thus identified by the bound
key for this attempt.

## Cleanup

`slot0.sav`/source `6c838fdb…` unchanged; no owned processes; no further
retry, INT3, writes, product change or `/loop`.
<!-- /re-report -->
