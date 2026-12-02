<!-- re-reports {"cycle_id":"RE-C498","revision":1,"review_baseline":2634,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C498 r1/G3: one bounded static observation over saved C496 data.
Pending verified activation. Both plan baselines are 2634; 2635 is the
only authorized start and review deadline. No starts or reports yet and
none carried over. The zero-start C497 plan and reports are archived
verbatim; no C497 reporter.

<!-- re-start {"iteration": 2635, "iteration_id": "Iteration2635", "cycle_id": "RE-C498", "started_utc": "2026-12-02T01:43:35.452694+00:00"} -->

<!-- re-report {"iteration": 2635, "iteration_id": "Iteration2635", "cycle_id": "RE-C498", "outcome": "completed", "body_sha256": "af4d89c22a55e4acde27b36a3efc3f18f29e51a0c5e23c99c43bab4163419627"} -->
# Iteration 2635 — RE-C498 static cycle over the saved C496 capture

One authorized static start (`1/1`, N1). No game launch, no debugger, no
writes, no product change, no `/loop`.

## Forecast reproduced without the event

`static_forecast.py` reads only `runs/iteration2634-c496/phaseb1/hits.jsonl`
and the pinned constants, persists `forecast.json`, and only then opens
`output.jsonl`. Seed 428725210 → state 3679521589, raw 23377, draw 6
(low 1/high 8), base 6, factor 22 %, `6 × 0.78 = 4.6799998`, rounded 5,
addend 0 → **5**. Event `[22,2,1089,5,0]`; `match: true`; all six checks
(`raw_step`, `draw`, `base`, `round_arg`, `rounded`, `addend_register`) true.

Inputs are split by provenance: state-derived (seed, x87 control), static
constants (`rand_scale`, `range_bias`, `unit`, `minus_pct`), trace
intermediates (low/high, factor 22, addend, gate). The factor is the only
arithmetic input neither derived from state nor constant.

## Origin of the 22 % factor

The branch mask `(flags & 0x1c0) == 0x40` at `0x140569a9` calls
`FUN_1400a870([0x14088e00], [ebp-0xc])` at `0x140569f3`; `[ebp-0xc]` is
input[1] = the **target key 2**, and `[ebp-8]` is input[0] = source key 22.
The function re-binds the context to that key (`FUN_14007e20`,
`FUN_1400cb64(this,key,6)`, `FUN_1400d610(this,key)`) and composes a
percentage from `[ctx+0x94]` (type-6 stat) plus `[ctx+0x1b0]`, the
`round(f([ctx+0x54])) + [ctx+0x170]` base, five virtual calls
(`0x1400a8bf/0x1400a8c9/0x1400a8d3/0x1400a8e9/0x1400a8f7`), the row field
`[row+0x7c]` and constants `0.005/0.5/0.334`, clamped to 0…90.

So 22 % is a target-key-derived stat percentage, not an attacker constant.
The first missing input is the return of `FUN_1400cb64(ctx, 2, 6)` at
`0x1400a88f` — the target's type-6 stat `[ctx+0x94]` (plus `[ctx+0x1b0]`).
The trace sampled only the final `EAX` at `0x140569f8`. The bounded
observation that would decompose it: at `0x1400a894`/`0x1400a8f7` log
`EAX/EBX`, `[ctx+0x94]`, `[ctx+0x1b0]`, `[ctx+0x54]`, `[ctx+0x170]` and
`[row+0x7c]`.

## Contrast case

Same attacker and draw, a different target: hypothesis A (target-derived)
predicts `round(d·(1−f'/100))` with that target's `f'`; hypothesis B
(attacker constant) predicts `round(d·0.78)` for every target. For `d=6` and
`f'=40 %`, A predicts 4 and B predicts 5. The saved data has one target and
one factor sample, so the contrast is proposed but not evaluated; observing a
second target's `FACTOR_RETURN` plus the stat tuple would decide it. The game
was not launched.

## Limits

Static analysis only. The vtable target identity behind the five indirect
calls is runtime-filled and not bound here; `[ctx+0x94]`/`[ctx+0x1b0]`/
`[ctx+0x54]`/`[ctx+0x170]` values were never sampled. No new runtime
observation, no product change, no admission or parity claim.
<!-- /re-report -->
