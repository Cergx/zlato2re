# RE-C499 r1/G3 final review — superseded before iteration

**Decision: `close_superseded` → RE-C500 r1/G3/N1, bounded runtime observation.** C499 was the paused administrative handoff for C498 reporting. The C498 reporter `20261202T015141Z-e35ec4e9` is verified (`role/agent-identity/execution/usage/result/execution` all true, `completed`) and acknowledged; STATE records it, one unique C498 result block exists, live status has `reporting:null`, and no C499 block exists. C499 had no substantive target, authorized or counted starts, canonical reports, or iteration range. Both baselines were 2635; N1 was schema-only. Plan and reports were copied and byte-compared before replacement. No C499 reporter, no repeated C498 report, no carry-over, no reopened C498.

## Verified behavior and limits

C499 did no work; the facts below are the retained C498 close, unchanged. One static pass over the saved `runs/iteration2634-c496/phaseb1/` files only: `static_forecast.py` reproduced the C496 forecast from `hits.jsonl` alone and persisted it before the output-event read (seed 428725210→3679521589, raw 23377, draw 6, factor 22%, 4.6799998→5; event `[22,2,1089,5,0]`, match true, six checks true). Every input was classified by provenance; the 22% factor is target-key-derived via `FUN_1400a870([0x14088e00], key 2)` at `0x140569f3`, with the first missing input named (`FUN_1400cb64(ctx,2,6)` return at `0x1400a88f`, `[ctx+0x94]` + `[ctx+0x1b0]`); the second-target contrast (A=4 vs B=5 for d=6/f'=40%) is proposed, not evaluated.

Limits, plainly: static analysis only. Vtable targets unbound, stat values never sampled; no admission, parity, generalisation or measured optimization. No game, debugger, writes, product change or `/loop` were used. The only sampled factor value remains the final `EAX=22`; nothing in the saved data decomposes it.

## Why one bounded runtime observation

The next question — the arithmetic inside the 22% factor call — is not answerable from the saved artifacts: every addend needs an observed return. The operator authorized exactly one fully automatic disposable slot0 session per `runs/c499-c500/assignment.md` and `runs/c499-capture-plan/capture-plan.md`: preflight the extended point schedule (12 established + 13 factor-internal points, including the empty-resource-row path) on a test process and refuse launch on any miss; the driver loads slot0 itself, confirms the loaded scene (`SCENE_SNAPSHOT`) and separately READY before any input; one attack (Space + one LMB, no turn pass, no second strike); no INT3, game writes, product change or `/loop`. Success is a factor percentage computed from the captured terms of one invocation, persisted, then compared with `FACTOR_RETURN` of the same call — no tuning to 22.

C500 is that single observation. `UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.

## Default handoff

Independently verify and bind the specialist result to the pending C499 review, verify `reviews/transitions/RE-C499-to-RE-C500.json`, align STATE and activate. Expect `activated` with `reporting:null`. Keep `Iteration: 2635`, mode, STOP, owner, roles and STATE history/high-water. Register durable begin 2636 before substantive work, and only after activation with live authorization, STOP, ownership and accounting gates passing. After the 2636 close and report, remain paused. No C499 reporter; one verified C500 reporter is required only after the C500 close.
