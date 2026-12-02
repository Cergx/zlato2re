# RE-C502 r1/G3 final review — close partial at 1/1

**Decision: `close_partial` → RE-C503 r1/G3/N1, paused administrative handoff.** C502 ran its sole authorized start 2637 (1/1): one operator-authorized attended disposable factor-capture session with manual Quick Save load and one manual Space+LMB strike on Kotar, per `runs/c501-c502/assignment.md`. The operator instructed: finish the report and pause after one attempt. The capture produced a real same-invocation empty-resource factor path with a persisted input forecast, but the required same-invocation `FACTOR_RETURN` equality was not obtained: the single linear schedule stalled at `F_TERM3`, which the empty-row branch skips, so `FACTOR_RETURN` never armed. That is an honest partial, not a failure of discipline. One verified C502 reporter is required after activation; C503 has no reporter, no starts and no carry-over.

## Verified behavior and limits

Preflight PASS (hash-pinned C500 observer): 16 factor-path rows in order (`FACTOR_CALL` + 14 `F_*` + `FACTOR_RETURN`), max 4 slots, empty-resource row path (`row_index=-1`, `range_mode=0x40`). Phase A (PID 15872, nonce `160a955a5ca56e9f`) printed `LOAD_ALLOWED`; the operator loaded Quick Save and confirmed Kotar; the scene gate from memory read world `0x03f84230`, table `0x03f8aeb0`, source key 22 `0x10ee8be0`, target key 2 `0x1088b640` LIFE 92, bitmap `ffff7f00`; nonce ack written; READY 16/16; the extended schedule (12 call-chain + 14 internal points) armed; `ATTACK_ALLOWED` emitted; one manual strike.

Captured chain: `CALL_CALC`→`DRAW_BEGIN`→`RNG_STEP`→`RAW_RNG_RETURN`→`DRAW_RETURN`→`ATTACK_GATE`→`FACTOR_CALL`→`F_LOOKUP6`→`F_BASE`→`F_V20`→`F_V1C`→`F_V24`→`F_ROW3`→`CONFIG_GATE`→`FACTOR_ROUND`→`RET_CALC`, event `[22,2,1089,5,0]` (identical to C496). Empty-resource path: a=15, stat6=15, b=20, u3=u4=l=-1, row3=0, `FACTOR_ROUND` f32 5.46. Forecast 22 persisted in `factor-forecast.json` before any `FACTOR_RETURN` sample existed (S=f32(15+20*0.334)=21.68; term loop skipped so D=0, X=21.68; round-half-away 22); no tuning toward 22.

Missing, with cause: `F_TERM3`, `F_ROW4`, `F_TERM4`, `F_ROWL`, `F_TERML`, `F_X`, `F_H`, `F_P` and `FACTOR_RETURN`. After `F_ROW3` the single linear chain armed `F_TERM3` (`0x1400a904`), which the empty-row path never executes, so the rest of the chain including `FACTOR_RETURN` never armed; `CONFIG_GATE`/`FACTOR_ROUND` fired on the independent slot. Same-invocation equality with `FACTOR_RETURN` is NOT demonstrated. Pre-round 5.46 rounds to event magnitude 5, matching C496's factor-22 case (4.68→5), but that is cross-invocation consistency, not the required same-call equality.

Cleanup verified: `slot0.sav` and source stayed `6c838fdb…`; no owned processes; no retry, INT3, writes, product change or `/loop`. Evidence `evidence/product-iteration-2637.json`; report `runs/iteration2637-c502/iteration-report.md` (finish body sha `585156ea…`); forecast `runs/iteration2637-c502/factor-forecast.json`; trace `runs/iteration2637-c502/phaseb/hits.jsonl`; live `runs/iteration2637-c502/live/`. Validator: 2966 files, failures 0.

Limits, plainly: one scene, one target, one strike; no `FACTOR_RETURN` sample, no same-call forecast equality, no LIFE/ENERGY delta claim, no new gameplay, admission, parity or measured optimization. The demonstrated gap is schedule design, not the attended route: the linear chain assumed the term loop always executes.

## Successor: paused handoff, concrete remedy recorded

RE-C503 r1/G3 is a paused administrative handoff. Both baselines 2637; schema-only N1; zero authorized or counted starts; zero reports; no iteration range or carry-over; no C503 reporter. Complete the single required C502 results handoff, then remain paused.

The concrete remedy is recorded, not scheduled: any future factor capture must use a branch-aware schedule at the `F_ROW3` split (empty rows skip the term loop) and keep `FACTOR_RETURN` armed on an independent slot regardless of which branch executes; both branches must pass a synthetic-target preflight before any launch. No launch, measurement or retry is authorized now. `UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.

## Default handoff

Independently verify and bind the specialist result to the pending C502 review, verify `reviews/transitions/RE-C502-to-RE-C503.json`, align STATE and activate. Expect `activated_reporting_pending` for C502. Keep `Iteration: 2637`, mode, STOP, owner, roles and STATE history/high-water. Dispatch exactly one C502 reporter using `reviews/archive/RE-C502/reporter-inputs.json` with a freshly sampled parent-clock `recorded_utc`; accept only the verified `@task` execution and the unique complete C502 result; acknowledge it before recording the settled pause. A failed gate stays pending, not a basis to begin RE or duplicate a completed dispatch. No C503 reporter, new start, game, debugger, input, fixture edits, product work or `/loop`.
