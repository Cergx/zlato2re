# RE-C605 · 2026-12-20 · r1 interval review

**Verdict: `revise_approach` - keep cycle RE-C605 open as r2.** r1's stated
outcome is achieved at the recorded sample level with qualifications: the
consumer exposes a combined total produced by ONE `hero_card.effect_totals`
call and it equals that call at both sizes with the real worn rows and the live
record. The qualifications below are about what the pins actually prove and
about the untested multi-record aging loop, not about a wrong value.

## Accounting

- Cycle RE-C605: baseline **2763**; **one** unique start counted (2764); hard
  maximum 10, **nine** starts remain unused.
- This interval: review baseline **2763** (covered by the RE-C604 final
  review), **N=6**, one start **2764**, `completed`. No failed, interrupted,
  research-only or unfinished start; no late-recorded start.
- r2 preserves start 2764 and the cycle ID; review baseline **2764**, N=6,
  first possible start **2765**.

## Iteration 2764 - accept with qualifications

Independently checked against commit `501c33e47d` (code and tests, not the
report text):

- `effect_rows.combined_totals` (`replay/effect_rows.py:464-472`) is exactly
  one `hero_card.effect_totals(worn_mods or (), status_records=records)` call;
  it adds no second aggregation.
- `read_save_state` retains `load_hero_worn_mods(world)` read-only as
  `saved_worn_mods` (`replay/input_play.py:912,935-937`) and does not rewrite
  save data.
- The consumer sets `combined_effect_totals` on cast append
  (`replay/input_play.py:4767`) and after every round tick
  (`replay/skirmish_ui.py:1416`), carries it in the Training snapshot
  (`replay/skirmish_ui.py:41-42,66`) and clears it on save load, discard and a
  snapshot-less end (`replay/input_play.py:3073`, `replay/skirmish_ui.py:305,326`).
- The joined hidden test asserts, at both sizes, that
  `combined_after == hero_card.effect_totals(run['worn_mods'],
  status_records=[record])` with the real worn rows and the live record
  (`tests/test_skirmish_viewer_path.py:9679-9686`).

Qualifications:

1. **The model pins test `modifier_value`, not the combined entry point.**
   `test_status_row_modes_aggregate_natively` (`tests/test_hero_card.py:164-183`)
   calls `effect_rows.modifier_value` directly. `combined_totals` and
   `effect_totals` are never called with a replace or no-mode row, so the
   "two partial sums are not equivalent" claim rests on the per-id function,
   not on the aggregation the consumer uses.
2. **The relative pin uses base 10, but the consumer path uses base 0.**
   `effect_totals` passes base `0.0` into `modifier_value`
   (`replay/hero_card.py:236-238`), so a `0x80` row contributes 0 there. The
   pinned "relative 15 from base 10" is a true `modifier_value` property but
   not a value the combined total can show.
3. **The consumer assertion is wiring, and the live case is additive.**
   Equality with the same function proves the call is wired; it does not pin a
   number. The live record (`0x450`) is additive, where the split and the
   combined call coincide by definition; the replace divergence is model-only.
4. **The busy branch records but does not assert the combined value.**
   `combined_after_turn` is stored (`tests/test_skirmish_viewer_path.py:9813-9815`)
   without a comparison, so a refused cast changing it would go unnoticed.
5. **Multi-record aging is untested.** The tick wrapper passes the whole list
   to `tick_timed_durations` (`replay/skirmish_ui.py:1401-1416`), but the
   consumer only ever holds one record, so the native in-branch index walk
   (deleted record, shifted successor processed next) is exercised only
   indirectly by whatever the model tests contain.
6. **Clock gating is not passed.** `combined_totals` calls `effect_totals`
   without phase/hour/minute, while `hero_card.hero_card` passes the save clock
   (`replay/hero_card.py:570-572`). For rows carrying gate bits
   (`0x02/0x04/0x08`) the combined value can differ from the card. Narrow for
   the live `0x450` record and pre-existing for `saved_effect_totals`.
7. PORT_ONLY, value-level, hidden Tk, one admitted save; the elapsed convention
   is the port's one-minute-per-round, not native wall-clock timing; the live
   round-3 removal was not observed in this run (the retreat attempt did not
   survive, so the snapshot restored first).

No prior record needs a factual correction; the evidence limits already state
the synthetic pins and the single-record boundary.

## Next coherent outcome

**RE-C605 r2/G4, N=6, review baseline 2764: several live records age through
the native loop and the combined total follows every kept record.** Drive the
documented native index walk with explicit hand-built expectations for mixed
`0x20` (both duration branches) and `0x10` records, including a deletion that
must not skip the shifted successor; after every tick assert the combined total
equals the single `hero_card.effect_totals(worn, kept_records)` call. Run the
real consumer wrapper on that list, assert the busy-branch combined value is
unchanged by a refusal, pin replace/no-mode/max-absolute through `effect_totals`
itself, caption the base-10 relative pin as a `modifier_value` property, and
observe the live round-3 removal when the retreat survives (record the boundary
otherwise). Fix any port defect RED-first; no pool edits and no fake product
records.
