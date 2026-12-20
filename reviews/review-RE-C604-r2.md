# RE-C604 · 2026-12-20 · r2 interval review

**Verdict: `close_completed` - accept RE-C604 and close it.** r2's declared
outcome is achieved with honest limits: the live status record now feeds the
ported hero-card reader, the named bonus survives the live repack and reverts
when the record expires on the model with the real record. The remaining edges
are the boundaries the plan explicitly allowed and the PORT_ONLY limits already
recorded; no new evidence would change that verdict, so a further test-only
revision of this cycle is not justified.

## Accounting

- Cycle RE-C604: baseline **2761**; unique starts **2762** and **2763**, both
  `completed`; hard maximum 10, **eight** starts remain unused.
- This interval: review baseline **2762**, **N=6**, one start **2763**,
  `completed`. No failed, interrupted, research-only, unfinished or
  late-recorded start.
- Close range **2762-2763**. Cycle RE-C604 keeps its ID and both starts; no
  budget is erased or renamed.

## Per-iteration verdict

### [2763](../evidence/rl5-effect-totals-reader-20261220.json) - accept with qualifications

Independently checked against the checkout (commit `c94bc7be74`):

- `replay/effect_rows.py:464-472` `active_totals(records)` calls
  `hero_card.effect_totals([], status_records=records)` - the same aggregation
  as the save-backed card, over empty worn rows, imported lazily.
- `replay/input_play.py:4754-4762` computes the total when the five-dword record
  is appended through `status_append`; `replay/skirmish_ui.py:1389,1402,1409`
  recomputes it after every round tick, and the per-record round delta keeps
  provenance aligned. The Training snapshot captures/restores it
  (`skirmish_ui.py:39-40,63`) and a save load, discard or snapshot-less end
  clears it (`:301,321`).
- `tests/test_skirmish_viewer_path.py:9663-9690` asserts the record against the
  entry's independent declaration (idspec, flags|0x400), the `0x100` repack,
  `tick_timed_durations` at elapsed 1 and 2, `effect_totals([], status_records=
  after_turn) == {19: 16}`, the reversion to `{}`, the busy attempt keeping the
  record and selection, and the Training off/on restore. The RED first step is
  preserved: the consumer exposed `None` before the join.

Qualifications (limits, not defects):

1. The worn rows are empty by plan: this is the same aggregation as the save
   card, but the demo record is not a save record and the worn-only total stays
   a separate field. A combined native aggregation over real worn rows is not
   exercised.
2. The live round-3 removal is unobserved: the retreat cells were refused at
   this stage, so the plan's allowed boundary applies and the reversion is
   proven on the ported reader with the real record at elapsed 2. The elapsed
   convention is the port's (one minute per combat round), not native wall time.
3. The per-record tick wrapper does not exercise the native multi-record index
   dance in the consumer; the model loops in `combat_sim` cover the list case.
4. PORT_ONLY, value-level sampling, hidden withdrawn Tk, one admitted save
   fixture; the projection shares `resolve_entry_cast` with the product.

No correction is needed to the 2763 record or report.

## Next coherent outcome

**RE-C605 r1/G4, N=6, review baseline 2763: the worn sheet and the live status
record aggregate once, natively.** The split `saved_effect_totals` +
`demo_cast_effect_totals` can disagree with the single native
`hero_card.effect_totals(worn, status_records)` call when a status row is a
REPLACE or RELATIVE row: separate sums are not the native semantics. Compute
and expose the combined total from one call over the real worn rows and the
live records, keep the two partial values as provenance, and assert the
replace/relative cases with synthetic rows while the additive `0x450` case
stays the live one. Details: [plan r2 archive](archive/RE-C604/task-plan-r2.md)
and the successor plan in `AUTONOMOUS_RE_TASK_PLAN.md`.

## Limits

PORT_ONLY, value-level, hidden Tk, withdrawn windows, one admitted save
fixture. No native turn, draw or spellbook; no game, DXWnd or runtime access in
this cycle. G4 remains PARTIAL.
