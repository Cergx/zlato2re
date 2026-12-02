<!-- re-reports {"cycle_id":"RE-C506","revision":1,"review_baseline":2638,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C506 r1/G3: one no-game-launch iteration — a retarget-ready observer
plus a both-branches synthetic preflight with a non-2 target, a
ctx-mismatch refusal control and flat/early controls. Pending verified
activation. Both plan baselines are 2638; 2639 is the only authorized
start and review deadline. No starts or reports yet and none carried
over. The zero-start C505 plan and reports are archived verbatim; no
C505 reporter.

<!-- re-start {"iteration": 2639, "iteration_id": "Iteration2639", "cycle_id": "RE-C506", "started_utc": "2026-12-02T03:47:33.934283+00:00"} -->

<!-- re-report {"iteration": 2639, "iteration_id": "Iteration2639", "cycle_id": "RE-C506", "outcome": "completed", "body_sha256": "282574a5960acd70827145d011657387a4da12761a71590bff19dadcb4cd2f4d"} -->
# Iteration 2639 — RE-C506 no-game: retarget-ready observer

No target-game launch. One start. No INT3, writes, product change or `/loop`.

## Observer changes (C504 basis, new copy)

- `CALL_CALC` records source/target (`input[0..1]`, caller actor keys) and
  binds `CapturedKey = target`; `DRAW_BEGIN`/`Return` checks use that key.
- `FACTOR_CALL` reads `frame-0xc` (target) and `frame-8` (source 22) and
  requires `[ctx+0x14] == CapturedKey`; the factor-internal chain and the
  store/event checks use the captured key, never literal 2.
- Wildcard mode accepts any valid target != 22; explicit mode filters to a
  given key. `F_LOOKUP6` records `ctx_key`.
- Fixture supports `full7`/`empty7`/`badctx` with target 7 and ctx 7/9.

## Preflight PASS (synthetic only)

- `full7` (row3 non-empty): target 7 bound, term chain executed,
  `FACTOR_RETURN` = 22, ≤4 slots.
- `empty7` (row3=0): target 7 bound, `F_TERM3`…`F_TERML` genuinely absent,
  `F_X/F_H/F_P` present, `FACTOR_RETURN` = 22, ≤4 slots.
- Explicit target 7 accepted; explicit wrong key 5 refused (`SKIP_CALL`).
- `badctx` (frame target 7, `[ctx+0x14]=9`) refused at the binding check.
- `flat`/`early` controls completed; `early` has no factor call.

Artifacts: `preflight.json`, `preflight/{full7,empty7,full7_t7,full7_t5,badctx,flat,early}/`,
`Observe.cs`, `Observe.exe`, `c506.py`, `target-confirmation.md`.

## Target confirmation (future attended session)

See `target-confirmation.md`: scene + READY, read-only alive-person
enumeration, operator visual confirmation, then `ATTACK_ALLOWED`; the actual
key is bound only at `CALL_CALC`/`FACTOR_CALL`. Legacy tile (267,86) is a lead
only; no key-1 or different-coefficient assumption.

No game launched; save/source untouched.
<!-- /re-report -->
