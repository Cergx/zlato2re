# RE-C487 r1/G3 final review — superseded before iteration

**Decision: `close_superseded` → RE-C488 r1/G3/N1, static analysis.** C487 was a paused administrative handoff for C486 reporting only. STATE records C486 reporting acknowledged, the unique complete C486 result is present, and workflow status has no pending report. C487 has zero authorized or counted starts, zero canonical reports and no iteration range. Both baselines were 2629; N1 was schema-only. Plan and reports were copied and byte-compared before replacement. No C487 reporter, no repeat C486 reporter, no carry-over.

## Why one static iteration

Retained attempt 8 supplies the missing calculator-to-consumer discriminator for **that** invocation. `hits.jsonl` records thread 304, input `[22,2,64]`, then `PRE_OR` with a no-row candidate (`row_index=0xffffffff`, `row_ptr=0`) and sampled `aux=2`. The return and consumer call agree on the five dwords `[22,2,1089,2,0]`, buffer `0x1af1a8` and target `0x10846fc0`/key 2; the immediate consumer return records LIFE `92→90`, ENERGY `782→782`. The later same-target sample corroborates stable LIFE/ENERGY, not event contents: the stack buffer was reused. C486's earlier five-point event is a separate observation, not this invocation.

The observed join is not an independent magnitude prediction. Reuse the retained hits and the capture-pinned `Server.dll`; do not repeat desktop setup, resample, or use the earlier five-point result to fill an operand. Trace the selected no-row path to the reaching `aux` definition and event write. Accept an independently derived magnitude from saved inputs, or the first missing operand/condition and an exact same-invocation observation point. This can bound a future capture without running one. No gameplay, product change, new native admission/parity, or measured optimization. G3/G4 stay PARTIAL; RL_24, P55 and Diary stay parked. No user prerequisite.

## Default handoff

Independently verify and bind the specialist result to a pending C487 review; none was pending at entry. Verify `reviews/transitions/RE-C487-to-RE-C488.json`, align STATE, then activate it. Current `activate` honors `reporter_required:false`: expect `activated` with `reporting:null`, not a C487 reporter. No activation or STATE/status/RESULTS_RU edit by this review.

Keep `Iteration: 2629`, mode, STOP, owner, roles and STATE history/high-water. Before activation retain the pause and note the prepared transition. Once activated and live gates pass, sole Current NEXT: **RE-C488 r1/G3/N1 — durable begin 2630 for one static analysis of retained Kotar attempt 8. Verify the same-invocation calculator→consumer join and trace no-row `aux` to the event magnitude; independently derive it or name the first missing operand/condition and exact capture point. Finish and review at 2630. No runtime, debugger, input, product work or `/loop`.**
