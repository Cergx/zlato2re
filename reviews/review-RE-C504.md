# RE-C504 r1/G3 final review — CLOSED COMPLETED at 1/1

**Decision: `close_completed` → RE-C505 r1/G3/N1, paused administrative handoff.** C504 ran its sole authorized no-game-launch start 2638 (1/1) and met both acceptance criteria exactly as planned: an explicit static uniqueness verdict with arithmetic for the saved C502 path versus C496 (including the required no-direct-`FACTOR_RETURN` statement), and a branch-aware capture-means schedule qualified by a both-branches synthetic preflight plus flat/early controls, max 4 slots, `FACTOR_RETURN` obtained on each path. No target-game launch, INT3, writes, product change or `/loop`; save/source untouched; no game processes. One verified C504 reporter is required after activation; C505 is reporter-free.

## Verified behavior and limits

(A) Uniqueness — NOT UNIQUE (`runs/iteration2638-c504/uniqueness.json` sha `ea490690…`, `analysis-uniqueness.md` sha `6781a290…`). Selectively verified: C496 draw 6 → `FACTOR_ROUND` f32 4.68 (`0x4095C28F`), exactly `f32(6*0.78)`, observed `FACTOR_RETURN` 22; C502 draw 7 → `FACTOR_ROUND` f32 5.46 (`0x40AEB852`), exactly `f32(7*0.78)`, `FACTOR_RETURN: null` in the record. Same multiplier, one equation for (percent, multiplier), no return sample in C502: 22% is not derivable from the 7→5.46 path and remains the input forecast (a=15, b=20, empty rows, X=21.68, round 22). The explicit-gap statement is present in both the JSON and the canonical report.

(B) Capture-means repair — synthetic preflight PASS (`preflight.json` sha `6e6be500…`, driver `c504.py` sha `6cef9717…`, patched `Observe.cs`/`Observe.exe` shas `92846314…`/`a5455103…`, C500 baseline untouched). Selectively verified in the raw `hits.jsonl` traces: `full` (row3=`0x1409e000`, `empty_branch:false`) executes `F_TERM3`…`F_TERML` then `F_X`/`F_H`/`F_P` and obtains `FACTOR_RETURN` 22 on slot 3; `empty` (row3=0, `empty_branch:true`) genuinely skips `F_TERM3`/`F_ROW4`/`F_TERM4`/`F_ROWL`/`F_TERML`, keeps `F_X`/`F_H`/`F_P`, and obtains `FACTOR_RETURN` 22 on slot 3 — the independent slot armed at `FACTOR_CALL` survives the interior stall. `flat`/`early` controls completed (`early` has no factor call). Max 4 slots on both paths.

Limits, plainly: the uniqueness verdict is static arithmetic over two retained records, not a new native measurement; the repaired schedule is qualified only on the synthetic target, never against the game. No gameplay, admission, parity or measured optimization. Evidence `evidence/product-iteration-2638.json` (sha `c493c8b3…`); canonical completed report 2638 (finish body sha `ad423d35…`).

## Successor and next-use constraint

RE-C505 r1/G3 is a paused administrative handoff: both baselines 2638, schema-only N1, zero authorized or counted starts, zero reports, no iteration range or carry-over, no reporter. A future capture with the repaired observer must keep `FACTOR_RETURN` on the independent slot armed at `FACTOR_CALL`, the branch-aware `F_ROW3` split on EAX, and max 4 slots; no launch is authorized or scheduled now. `UA-C023-ATTACH` stays optional and unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL, `project_complete:false`.

## Default handoff

Independently verify and bind this specialist result to the pending C504 review, verify `reviews/transitions/RE-C504-to-RE-C505.json`, align STATE and activate. Expect `activated` with pending C504 reporting. Dispatch exactly one C504 reporter using `reviews/archive/RE-C504/reporter-inputs.json` with freshly sampled parent-clock `recorded_utc`; verify and acknowledge it, then remain paused. No C505 reporter, new start, launch, retry or `/loop`.
