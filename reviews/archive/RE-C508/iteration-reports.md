<!-- re-reports {"cycle_id":"RE-C508","revision":1,"review_baseline":2639,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C508 r1/G3: one attended guard capture with the C506 observer —
fresh synthetic preflight plus a static scene/target separation proof
as pre-launch gates, then a single disposable slot0 session with
manual load, out-of-combat approach, separate ATTACK_ALLOWED and one
manual strike. Pending verified activation. Both plan baselines are
2639; 2640 is the only authorized start and review deadline. No starts
or reports yet and none carried over. The zero-start C507 plan and
reports are archived verbatim; no C507 reporter.

<!-- re-start {"iteration": 2640, "iteration_id": "Iteration2640", "cycle_id": "RE-C508", "started_utc": "2026-12-02T04:38:22.715457+00:00"} -->

<!-- re-report {"iteration": 2640, "iteration_id": "Iteration2640", "cycle_id": "RE-C508", "outcome": "failed", "body_sha256": "3a98f9237255ecebf4cc88d914e540c3220ac141d4c8af145cc96b17747e874e"} -->
# Iteration 2640 — RE-C508 guard capture: miss (no coefficient)

One authorized attended session, one strike, no retry. Manual Quick Save
load and out-of-combat approach to the first guard at legacy tile (267,86).

## Pre-launch gates (both PASS; no launch otherwise)

- Fresh synthetic preflight of the C506 observer: `full7` (term chain,
  `FACTOR_RETURN` 22), `empty7` (term chain skipped, `FACTOR_RETURN` 22),
  explicit 7 accepted, explicit 5 refused (`SKIP_CALL`), `badctx` refused,
  flat/early controls; max 4 slots.
- Separation proof: source-scene readiness (actors 22,2) stays enabled and
  distinct; the attack target is bound key-agnostically at
  `CALL_CALC`/`FACTOR_CALL` (`[ctx+0x14]==key`); no literal target 2 remains.

## Session

Scene re-checked after the approach: world `0x04174230`, source key 22,
Kotar key 2 LIFE 92. Phase A READY, Phase B armed. Alive list: 23 actor rows,
7 candidates (keys 1–7; all flags `0x42` = branch-relevant, empty resource
row; LIFE 66/92/74/74/59/28/76). Kotar is key 2; the guard was confirmed
visually in front by the operator.

## One strike — miss

Trace: `CALL_CALC` input `[22,3,64,0,0]` → `RET_CALC`, then detach. No
`DRAW_BEGIN`, no RNG, no `FACTOR_CALL`, no factor terms or return. The
operator confirms the swing missed.

The bound key 3 is a live candidate and not Kotar, but because the attack
missed there is **no coefficient and the attempt is NOT counted as a
contrast**. Target key 3 is the attempted swing's target, not proof of the
guard's identity.

## Cleanup

`slot0.sav` and the authoritative source stayed `6c838fdb…`; no owned
processes; no retry, INT3, writes, product change or `/loop`.

## Classification

- `miss`: true; `draw_begin`: false; `factor_chain`: false.
- `contrast_capture`: false (user rule: miss/unconfirmed is not a contrast).
- Next attempt requires a new operator authorization.
<!-- /re-report -->
