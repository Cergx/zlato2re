<!-- re-reports {"cycle_id":"RE-C496","revision":1,"review_baseline":2633,"N":1,"execution_status":"bounded","authorized_starts":1} -->

# Active autonomous RE iteration reports

RE-C496 r1/G3: one ack-bound slot0 session, up to three manual strikes.
Pending verified activation. Both plan baselines are 2633; 2634 is the
only authorized start and review deadline. No starts or reports yet and
none carried over. The zero-start C495 plan and reports are archived
verbatim; no C495 reporter.

<!-- re-start {"iteration": 2634, "iteration_id": "Iteration2634", "cycle_id": "RE-C496", "started_utc": "2026-12-02T01:23:52.488129+00:00"} -->

<!-- re-report {"iteration": 2634, "iteration_id": "Iteration2634", "cycle_id": "RE-C496", "outcome": "completed", "body_sha256": "90d5f94bd71127b2133d7f9289d16a263f4c6e0b2be287bb36f1e1e1e0db2b5b"} -->
# Iteration 2634 — RE-C496 r1/G3, the calculator inputs captured

One authorized start (`1/1`, N1). One launch, one manual Quick Save load, and
one strike — it reached the draw path on the first attempt, so attempts 2 and 3
were not used. No second launch, no INT3, no game writes, no synthetic input,
no product change, no `/loop`.

## Signals and scene

- `LOAD_ALLOWED` 01:25:15Z, PID 6896, nonce `f89452a7b8c38b8f`, 17 threads.
- Operator loaded the Quick Save and confirmed hero and Kotar; the bound
  acknowledgement was consumed at `ack_ms=46292`.
- `SCENE_SNAPSHOT`: world `0x03fd4230`, capacity 256, table `0x03fdaeb0`,
  bitmap `0x03e4ef38`, 32-byte occupancy `FFFF7F00…` (bits 0–22),
  row 22 key 22 flags 66 LIFE 21, row 2 key 2 flags 66 LIFE 92.
- READY window started only at the acknowledgement; READY at pass 2 with all
  16 checks; `ATTACK_ALLOWED` written and signalled.

## Captured invocation (attempt 1, all checks true)

Same thread/frame/buffer: tid 18372, frame 1765748, buffer 1765800.
Twelve points in order, at most four simultaneous slots, three DR3 hits:
`CALL_CALC → DRAW_BEGIN → RNG_STEP → RAW_RNG_RETURN → DRAW_RETURN →
ATTACK_GATE → FACTOR_RETURN → CONFIG_GATE → FACTOR_ROUND → FINAL_ADD →
OUTPUT_STORE → RET_CALC`.

| input | value |
|---|---|
| call input / flags | `[22, 2, 64, 0, 0]`, source `0x0411f870`, target `0x1090c290` |
| range | low 1, high 8, range mode 64, row index −1 |
| RNG | seed 428725210 → state 3679521589, raw 23377, draw 6 |
| factor | 22 (percent), base check 6, mask 64 |
| factor round arg | `9814671/2097152` ≈ 4.6812 |
| final | rounded 5, addend 0, stored 5 |
| event | `[22, 2, 1089, 5, 0]` (`0x441`) |

Forecast `6 × (1 − 0.22) → 4.6812 → 5 + 0 = 5` equals `event[3] = 5`;
`match: true`, `output_readback_matches_store: true`,
`suffix_matches_event: true`, `all_numeric_crosschecks: true`
(`initial_seed`, `raw_step`, `draw`, `base`, `round_arg`, `rounded`,
`addend_register`). The forecast was persisted before the event was read.
The `0x40` in the flags comes from the no-row path; `ATTACK_GATE` returned 0,
so the split branch did not run.

## Cleanup and limits

Debug registers were cleared with readback; no owned process remained;
`slot0.sav` before/after and the authoritative source stayed
`6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438`.

This is one scene, one target and one strike. No target LIFE/ENERGY delta was
recorded (the consumer point is not in this schedule), no native admission,
port parity or optimisation is claimed, and nothing is generalised beyond the
captured invocation.
<!-- /re-report -->
