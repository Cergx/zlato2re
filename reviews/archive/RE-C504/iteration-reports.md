<!-- re-reports {"cycle_id":"RE-C504","revision":1,"review_baseline":2637,"N":1,"execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C504 r1/G3: one no-game-launch iteration — a static C502-path
uniqueness test from retained C502/C496 artifacts plus capture-means
repair qualified by a both-branches synthetic preflight. Pending
verified activation. Both plan baselines are 2637; 2638 is the only
authorized start and review deadline. No starts or reports yet and none
carried over. The zero-start C503 plan and reports are archived
verbatim; no C503 reporter.

<!-- re-start {"iteration": 2638, "iteration_id": "Iteration2638", "cycle_id": "RE-C504", "started_utc": "2026-12-02T03:14:04.366706+00:00"} -->

<!-- re-report {"iteration": 2638, "iteration_id": "Iteration2638", "cycle_id": "RE-C504", "outcome": "completed", "body_sha256": "ad423d3544328317a6029abaa8db72f8953c970ea0719b2fcca7c17d2876179a"} -->
# Iteration 2638 — RE-C504 no-game: uniqueness test and capture-means repair

No game launch. One start. No INT3, writes, product change or `/loop`.

## (A) Draw→round uniqueness — NOT unique

- C496: draw 6 → `FACTOR_ROUND` f32 4.68 (`0x4095C28F`), exactly `f32(6*0.78)`; observed `FACTOR_RETURN` 22.
- C502: draw 7 → `FACTOR_ROUND` f32 5.46 (`0x40AEB852`), exactly `f32(7*0.78)`; **no direct `FACTOR_RETURN` in the record**.
- Same multiplier, one equation for (percent, multiplier), no return sample.
  The 22% value is not derivable from 7→5.46; it remains the input forecast
  (a=15, b=20, empty rows, X=21.68, round-half-away 22). Details:
  `analysis-uniqueness.md`, `uniqueness.json`.

## (B) Capture-means repair — preflight PASS

Patched copy `Observe.cs`/`Observe.exe` (C500 baseline kept untouched):

- At `FACTOR_CALL` the schedule arms `FACTOR_RETURN` on an independent slot
  (slot 3), so it is obtained even if the interior chain stalls.
- At `F_ROW3` the chain branches on the row pointer: `EAX==0` skips the term
  chain (`F_TERM3`…`F_TERML`) straight to the X/H/P points; non-empty follows
  the term chain. `F14` no longer duplicates the factor slot.
- Synthetic preflight, max 4 slots:
  - `full` (row3=`0x1409e000`): term chain executed, `FACTOR_RETURN` 22.
  - `empty` (row3=0): `F_TERM3`/`F_ROW4`/`F_TERM4`/`F_ROWL`/`F_TERML`
    genuinely absent, `F_X`/`F_H`/`F_P` present, `FACTOR_RETURN` 22.
  - `flat`/`early` controls completed; `early` has no factor call.
- Artifacts: `preflight.json`, `preflight/{full,empty,flat,early}/`,
  hashes in `preflight.json`.

Save/source untouched; no target-game process was started.
<!-- /re-report -->
