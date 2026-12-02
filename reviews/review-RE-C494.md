# RE-C494 r1/G3 final review — close partial at 1/1

**Decision: `close_partial` → RE-C495 r1/G3/N1, paused administrative handoff.** C494 was the single authorized ack-bound slot0 session (both baselines 2632, N1, sole start and review deadline 2633). Iteration 2633 finished `partial` (body sha `3971166e...`); no starts carry over. C493 stays a zero-start administrative supersede without reporter. One verified C494 reporter is required after C495 activation; C495 has no reporter.

## Verified behavior and limits

The ten-case synthetic preflight against the actual Phase A binary passed: full→READY with attack signal; world/bit22/bit2/src_key/tgt_life each stop at their predicate; dependent checks `skip` after a null world; `short` (2 bytes) and `fail` (0 bytes, Win32 299) distinguished. The two live-like cases proved the acknowledgement gate: a matching nonce produced `LOAD_ACK`, `SCENE_SNAPSHOT`, no readiness rows before acknowledgement, and the distinct `ATTACK_ALLOWED` signal; a wrong nonce was rejected (`ACK_REJECTED`) with no snapshot and no window. Phase B is the C490 binary pinned at `f3e71312...`, re-verified before attach. Synthetic qualification only, not native acceptance.

One launch from `runtime/disposable/work` (game PID 10604, DXWnd 13356), nonce `d39ca9cef3a31852`: `LOAD_ALLOWED` at 01:09:05Z with 17 threads armed. The operator loaded the Quick Save and confirmed hero and Kotar; the bound acknowledgement was consumed at `ack_ms` 53513. `SCENE_SNAPSHOT`: world `0x03fd4230`, capacity 256, table `0x03fdaeb0`, bitmap struct `0x03d2ee80`, bitmap `0x03e4ef38`, 32-byte occupancy `FFFF7F00...` (bits 0–22 set), row 22 key 22 flags 66, row 2 key 2 flags 66 LIFE 92. The 90 s READY window started only at acknowledgement; `ready_rows_before_ack:false`. `ATTACK_ALLOWED` at 01:09:59.28Z after two identical full passes (all 16 checks pass, main-thread entry slot armed at `0x1401bd41`).

Phase B armed in the same live session (`ready.json` with the same world/table/source/target pointers); the single attack signal was written only then, and one manual strike followed without ending the turn. Captured points: `CALL_CALC` and `RET_CALC` only (tid 10280). `RET_CALC` returned `[22, 2, 68, 0, 0]` (`0x44`, magnitude 0); `DRAW_BEGIN` was never reached, so no RNG draw, factor or pre-add operands exist. `expected_magnitude` null, `match` null, `normal_event` false (`0x400` absent), `missing_or_unsupported: missing DRAW_BEGIN`. The operator confirmed the character missed. The consumer was never armed (pre-OR point not reached); its absence is not damage evidence. No second strike.

Cleanup verified: main-thread DRs cleared with readback (`dr0=0`, `dr7=0`); one already-exited thread recorded state -1; no owned processes remained; `slot0.sav` and authoritative source both `6c838fdb...`. No retry, second launch, synthetic input, INT3, game writes, product change or `/loop`.

Spot checks: the seven artifact hashes I re-hashed (iteration-report, preflight, live analysis/cleanup, phaseb comparison/hits/output) match `evidence/product-iteration-2633.json`; `analysis.json` records `ready:true`, `stop_reason:ready`, `ack_rejected:false`; `comparison.json` records the null forecast/match. No overclaim found: the report states the miss plainly.

## Why partial, and what a follow-up would need

The session proved the ack-bound gate end to end — attributable load, scene snapshot, a READY window gated on acknowledgement, and a single-strike capture — but the strike was a miss: the documented zero-magnitude shape, no draw path, arithmetic inputs unexercised, forecast null, nothing to compare with `event[3]`. C490's missing operands (high bound, RNG state/return, factor, pre-add values) remain unobserved. No damage arithmetic, admission/parity or measured optimization. This session must not be repeated unchanged. A future attempt needs a separately authorized session whose strike actually reaches `DRAW_BEGIN`; that is not a retry of this session. It is not scheduled, and nothing beyond C495's pause is authorized here.

Evidence: `evidence/product-iteration-2633.json`; report `runs/iteration2633-c494/iteration-report.md` (finish sha `3971166e...`); preflight `runs/iteration2633-c494/preflight.json`; analysis `runs/iteration2633-c494/live/analysis.json`; capture `runs/iteration2633-c494/phaseb/{hits,output,comparison}.json`.

## Default handoff

Independently verify and bind the specialist result to the pending C494 review, verify `reviews/transitions/RE-C494-to-RE-C495.json`, align STATE and activate the C495 handoff. Expect `activated_reporting_pending`. Dispatch exactly one verified `@task` C494 reporter using `reviews/archive/RE-C494/reporter-inputs.json` with freshly sampled parent-clock `recorded_utc`; acknowledge it, then remain paused. No C495 reporter, new start, second launch or `/loop`.
