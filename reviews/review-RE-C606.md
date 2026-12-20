# Review RE-C606 r1/G4 - early interval review on acceptance

**Verdict: ACCEPT r1; close RE-C606 as completed at one start (2766).**

## What was actually delivered

Iteration 2766 (commit `e128317ea7`, `evidence/rl5-shared-save-clock-20261220.json`)
closed the one behavior gap the RE-C605 final review named: the combined
worn+status aggregation called `hero_card.effect_totals` with its default clock
while the hero card passes the save clock, so a status row carrying a gate bit
could disagree with the card.

Independently checked in the sources, not only in the report:

- `replay/effect_rows.py`: `combined_totals`/`active_totals` take keyword-only
  `phase/hour/minute` (defaults unchanged) and forward them to the single
  `effect_totals` call. No second aggregation and no second clock source.
- `replay/input_play.py`: `read_save_state` derives the clock once from
  `load_info_clock(world)` + `day_night(...)` into `saved_effect_clock`. This is
  exactly `hero_card.hero_card`'s derivation (`_clock[4]`, `_clock[5]`,
  `_clock[6]` -> phase, hour, minute) with the same `(0.0, 0, 0)` fallback. The
  cast append and the round tick both pass that triple; nothing re-derives it
  per tick.
- The row gate (`_row_gate`) matches every pinned case: `0x02` needs phase 1.0,
  `0x04` needs 0.0, `0x08` is a `[start,end]` hour window with minute bounds at
  both edges (`0x0C000A00` = 10:00-12:00: hour 9 out, 11 in, 10:00 in, 12:01
  out), and `0x40` is ungated.
- Lifecycle: the combined total is carried by the Training snapshot and popped
  with the ledger on save load, discard and a snapshot-less end; a save load
  discards an old snapshot, so a stale clock cannot be restored over a new save.

The evidence's consumer claim is backed by the registered hidden-Tk assertions
at both sizes: the observed clock equals the independently re-derived save
clock, and the consumer's combined value equals the direct clocked call; the
live `0x450` record stays `{19: 16}`.

## Limits (kept, not waived)

- No castable entry in the admitted save carries a clock gate bit
  (`0x02`/`0x04`/`0x08`), so the gated cases are model-level only. This is
  correctly recorded rather than worked around by seeding product state.
- The live round-3 removal and a second live record remain unobserved; the
  elapsed convention is the port's one minute per round, not native timing.
- PORT_ONLY value-level comparison; the projection shares `resolve_entry_cast`
  with the product; no pixel capture; the demo record is not a save record.
- Qualification: the hour-window pin drives `effect_totals` directly (the
  combined entry point is pinned for day/night). This is adequate because
  `combined_totals` is now a pure forwarder, but it is not an independent
  end-to-end pin of every gate through the consumer.

## Next coherent outcome

RE-C607 r1/G4: make live aging a hard acceptance - survive to round 3 in
Training with the record alive, assert the round tick removes it with the totals
recomputed (combined == the direct worn-only clocked call), and, if a second
cast is admitted in the same run, assert per-record deltas and provenance
alignment. This is the boundary every review since C602 named, and the only one
reachable without seeding product state.
