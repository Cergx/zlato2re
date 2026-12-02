# RE-C508 r1/G3 final review — one guard attempt missed; close failed at 1/1

**Decision: close failed at 1/1 → RE-C509 r1/G3/N1, paused administrative handoff.** The sole authorized start 2640 is finished with canonical outcome `failed` (finish marker `3a98f923…`, REPORTS outcome `failed`). The acceptance — a target-bound coefficient computed from the live invocation and persisted before same-call `FACTOR_RETURN` — was not met: the single authorized strike missed. Per the operator rule a miss is NOT a contrast, so no coefficient and no contrast exist. Successor C509 has both baselines 2640, schema-only N1, zero authorized/counted starts, no reporter and no carry-over. One verified C508 reporter is required after activation; C509 is reporter-free.

## Verified behavior and limits

Pre-launch gates both PASS, verified from `evidence/product-iteration-2640.json` and `runs/iteration2640-c508/`: a fresh synthetic preflight of the C506 observer (`full7` term chain with `FACTOR_RETURN` 22, `empty7` genuinely skipping it with `FACTOR_RETURN` 22, explicit 7 accepted, explicit 5 refused via `SKIP_CALL`, `badctx` refused at the binding check, flat/early controls, max 4 slots) and a static separation proof (source-scene readiness (22,2) kept enabled and distinct; attack target bound key-agnostically at `CALL_CALC`/`FACTOR_CALL` with `[ctx+0x14]==key`; no literal target 2 in the invocation path).

One attended disposable session, PID 18440, nonce `3a5ca1f8c6bc23e9`: manual Quick Save load, out-of-combat approach to the first guard at legacy tile (267,86). Scene after approach: world `0x04174230`, source key 22, Kotar key 2 LIFE 92; Phase A READY, Phase B armed; 23 actor rows, 7 branch-relevant candidates (keys 1–7, flags `0x42`, empty resource rows); separate `ATTACK_ALLOWED`. One manual Space+LMB strike: `CALL_CALC` input `[22,3,64,0,0]` → `RET_CALC`, then detach. No `DRAW_BEGIN`, no RNG, no `FACTOR_CALL`, no factor terms or return. The operator confirms the swing missed.

Limits, plainly: bound key 3 is the attempted swing's target — a live non-Kotar candidate, but not a verified guard identity — and because the attack missed there is no coefficient and the attempt is NOT counted as a contrast. The target-confirmation machinery itself worked (7 candidates enumerated, key 3 bound at the call). Cleanup verified: `slot0.sav` and the authoritative source stayed `6c838fdb…`, no owned processes, no retry, INT3, writes, product change or `/loop`.

Pin note: the closure pins the immutable finish-marker body sha `3a98f923…` as the canonical report hash (C506 precedent: marker `282574a5…` vs later run-file bytes). The REPORTS-embedded report text matches the run file.

## Disposition mapping (protocol constraint)

The assignment directs `close_failed`. `tools/re_workflow.py verify-transition` admits only closure statuses `completed|partial|blocked|superseded`, and the failed-single-start precedent (RE-C500: failed iteration, unmet acceptance → `close_blocked`/`blocked`, reporter required) governs here. `partial` would wrongly imply a captured contrast, which the operator rule forbids for a miss. Therefore: closure `status:"blocked"`, `decision:"close_blocked"`, outcome text `FAILED at 1/1`, `reporter_required:true`, `closed_cycle_outcome:"blocked"`. Substance is unchanged: failed 1/1, acceptance unmet, one C508 reporter, then pause.

No gameplay, admission, parity or measured optimization beyond the captured numbers; G3/G4 remain PARTIAL. No fragmentation or repeated-failure pattern: this was the first and only guard attempt under the C506 observer. No protected-file change, no escalation, no new user gate. `UA-C023-ATTACH` stays optional and unchanged; RL_24, P55 and Diary stay parked.

## Default handoff

Independently verify and bind the specialist result to the pending C508 review, verify `reviews/transitions/RE-C508-to-RE-C509.json`, align STATE and activate. Expect `activated_reporting_pending` for C508. Keep `Iteration: 2640`, mode, STOP, owner, roles and STATE history/high-water. Dispatch and acknowledge exactly one verified C508 reporter with freshly sampled parent-clock `recorded_utc` (inputs: `reviews/archive/RE-C508/reporter-inputs.json`), then remain paused in C509 (both baselines 2640, zero starts). A next guard attempt needs a new operator authorization; it is not scheduled and no launch or retry is authorized. No C509 reporter; no activation or reporter dispatch by the strategist.
