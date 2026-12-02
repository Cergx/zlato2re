# RE-C497 r1/G3 final review — superseded before iteration

**Decision: `close_superseded` → RE-C498 r1/G3/N1, bounded static observation.** C497 was the paused administrative handoff for C496 reporting. The C496 reporter `20261202T013342Z-cbbef84b` is verified (`role/agent-identity/execution/usage/result/execution` all true, `completed`) and acknowledged; STATE records it, one unique C496 result block exists, live status has `reporting:null`, and no C497 block exists. C497 had no substantive target, authorized or counted starts, canonical reports, or iteration range. Both baselines were 2634; N1 was schema-only. Plan and reports were copied and byte-compared before replacement. No C497 reporter, no repeated C496 report, no carry-over, no reopened C496.

## Verified behavior and limits

C497 did no work; the facts below are the retained C496 close, unchanged. Hash-pinned Phase A/B observers were re-used with no new synthetic run. The one ack-bound disposable slot0 launch (game PID 6896, nonce `f89452a7b8c38b8f`) consumed the operator acknowledgement at ack_ms 46292, recorded `SCENE_SNAPSHOT` (world `0x03fd4230`, occupancy bits 0–22, row 22 LIFE 21, row 2 LIFE 92), opened the READY window only then and reached `ATTACK_ALLOWED` at pass 2 with 16/16 checks. Attempt 1 captured the ordered 12-point same-invocation chain (low 1, high 8, row −1, seed 428725210→3679521589, raw 23377, draw 6, factor 22%, round ≈4.6812→5, addend 0) with event `[22,2,1089,5,0]`; the forecast (5) was persisted before the event read, equals `event[3]`, and all cross-checks are true. Attempts 2–3 unused, not starts. Cleanup verified with readback; save SHA-256 unchanged; no owned processes remained.

Limits, plainly: one scene, one target, one strike. No LIFE/ENERGY delta, admission/parity, generalisation or measured optimization. The 22% factor's origin on this branch is not established from the trace alone: the saved `runs/iteration2634-c496/phaseb1/` files (`hits.jsonl`, `output.jsonl`, `comparison.json`, `expectation.json`) exist and are the only inputs for the successor. No game, debugger, input, product change or `/loop` is authorized for C498.

## Why one bounded static observation

The C496 forecast derivation is proven for this invocation only; the next question — where the 22% factor comes from, and which sampled values are state-derived versus trace-intermediate — is answerable from the saved artifacts without any new launch. The operator authorized exactly one static cycle over that data: reproduce the forecast from `hits.jsonl` alone (persist before reading the output event), classify every input, bind the factor's origin from the pinned Server.dll or name the first missing input precisely, and propose one contrast case with two distinguishable predictions. Explicitly forbidden: game launch, debugger attach, synthetic input, product changes, `/loop`.

C498 is that single observation. Success is a reproduced forecast plus an origin-or-gap answer for the factor, not a product step. `UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.

## Default handoff

Independently verify and bind the specialist result to the pending C497 review, verify `reviews/transitions/RE-C497-to-RE-C498.json`, align STATE and activate. Expect `activated` with `reporting:null`. Keep `Iteration: 2634`, mode, STOP, owner, roles and STATE history/high-water. Register durable begin 2635 before substantive work, and only after activation with live authorization, STOP, ownership and accounting gates passing. After the 2635 close and report, remain paused. No C497 reporter; one verified C498 reporter is required only after the C498 close.
