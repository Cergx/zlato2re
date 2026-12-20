# Review RE-C607 r2/G4 - early interval review on acceptance

**Verdict: ACCEPT r2's primary acceptance (the live round-3 removal is observed and
unconditionally asserted); QUALIFY the recorded 630 diagnosis and the second-record
item. Extend the same cycle to r3 (N=4, review baseline 2768).**

## What was actually delivered

Iteration 2768 (commit `0d2bd2b04f`, `evidence/rl5-live-expiry-observed-20261220.json`,
reproduction `python tests/test_skirmish_viewer_path.py -k per_entry_cast_chain`) at
1280x720 and 1440x1040 in the withdrawn RL_5 Training viewer:

- **The retreat route executed.** The farthest admitted cell (59,88) was clicked
  through the registered ground binding: hero `(73,81) -> (59,88)`, AP `38 -> 17`,
  walk clocked to a settled cell. The test now asserts `retreat.accepted` and
  `retreat.settled`, so a no-op route fails instead of passing as a boundary.
- **The live round-3 removal is observed.** After the second NPC response the hero
  is alive with Training on at round 3 and the round tick removed the record:
  `demo_cast_effects []`, provenance `[]`, `demo_cast_effect_totals {}`, and
  `combined_effect_totals` equals the direct clocked `hero_card.effect_totals` over
  the worn rows and no records. These assertions are now unconditional.
- **A second cast was admitted at round 3**: one record `(19, 16, 1104, 0x200, -1)`
  with provenance `ticked_round 3` and totals `{19: 16}`.

Independently checked: `tests/test_skirmish_viewer_path.py` (the changed assertions
are real comparisons, not echoes) and the run artifacts
`runs/re-c602-2759/entry-chain-{1280x720,1440x1040}.json` - both sizes carry
`retreat {accepted: true, settled: [59,88], ap_after: 17}`, `live_expiry` at round 3
with empty records and a non-empty combined total, and an admitted `second_effect`
with one record. The 630 movement boundary itself is real in the product
(`replay/input_play.py:218`, `ground_command_point`).

## What is NOT established - corrections

- **The recorded 630 diagnosis is not supported.** In the r2 run only the successful
  cell was instrumented (`source` and `beyond_630: false`); no ring-10-or-less cell was
  clicked or measured. Given the hero at (73,81) (the r2 run and the r1 review agree on
  the stage), the observed mapping from cell to source is `source_y = cell_y*9 - 290`
  (1440x1040, scale 1) - so a ring-10 cell has `source_y <= ~530`, well below 630, and
  at 1280x720 the same cells sit near widget y 325. The claim that r1's rings "only
  produced cells beyond it" is therefore inconsistent with the recorded geometry. r1's
  per-row artifact was overwritten in the reused `runs/re-c602-2759` directory, so the
  r1 no-op cause can no longer be reconstructed: it is **UNKNOWN**. r2's acceptance
  does not depend on this diagnosis, but it must not be repeated as fact in later
  evidence.
- **The second record's distinct-age aging is not observed.** One record existed at
  round 3; the run did not survive another round. Model-proven only, a recorded
  boundary.
- **Process:** 2768's start was recorded late, after the work (fourth late start in
  the session). It is counted once and disclosed; the begin-before-work rule is the
  session's own repeated defect, not a reason to discard the iteration.

## Limits (kept, not waived)

PORT_ONLY value-level hidden-Tk sampling; one admitted save fixture; the elapsed
convention is the port's one minute per round, not native wall-clock timing; the demo
record is not a save record; the projection shares `resolve_entry_cast` with the
product; no pixel capture; the retreat search is bounded to rings 14..3 and to the
registered click.

## Next coherent outcome

RE-C607 r3, same cycle and same outcome: complete per-record aging.
After the round-3 return, cast A, End turn, and if the hero survives to round 4 assert
A is still present and repacked `0x200 -> 0x100` (elapsed 1), provenance aligned and
totals equal to the direct clocked call over `[A]`; then cast B at round 4 and assert
two records with distinct `ticked_round` and packed times, element-wise aligned
provenance and totals equal to the direct call over both; if one more round survives,
assert A removed while B repacks. If the hero dies, assert the recorded death
boundary (held result, one restore, actual damage/LIFE), never a silent pass. A no-op
click is diagnosed from its recorded row data, never recorded as a boundary; the
630 explanation is withdrawn. Keep the lifecycle check.
