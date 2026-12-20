# RE-C603 · 2026-12-20 · r1 interval review

**Verdict: accept r1's outcome and close RE-C603 as `completed`.** The single
start 2761 covers the r1 route at the recorded sample level: the resolver's
declared effect row now reaches the consumer, is stored with the entry's
identity and is preserved/restored by the Training lifecycle. The honest limits
are real but are exactly the ones the plan allowed to be recorded rather than
asserted. The next cycle takes up the remaining boundary: the recorded effect
is inert - nothing consumes its packed duration.

## Accounting

- Cycle RE-C603: baseline **2760**; **one** unique start counted (2761);
  hard maximum 10, **nine** starts remain unused.
- This interval: review baseline **2760**, **N=6**, one start **2761**,
  `completed`. No failed, interrupted, research-only or unfinished start.
- No late-recorded start in this cycle.

## Per-iteration verdict

### [2761](../evidence/rl5-cast-effect-ledger-20261220.json) - accept with qualifications

Independently checked against commit `a14bdc7004`:

- `scenario_demo.spell_cast_projection` now returns `effect_row`, `side_row`
  and `result_flags` beside the existing fields.
- `input_play.run_demo_cast` appends one copy-on-write record
  `{entry, idspec, amount, flags, packed_time, source}` (plus the side row when
  present) only on an admitted cast; the spellbook choice is still consumed
  only then.
- `skirmish_ui` captures the ledger by reference in the Training snapshot and
  restores it; this is safe only because every write replaces the list. A save
  load, a discard and a Training end without a snapshot remove it.
- The viewer test derives the record's `idspec` and `flags` from the entry's
  independently loaded declaration (`flags | 0x400`), asserts `amount > 0` and
  `packed_time > 0`, checks the earlier casts appended nothing, the busy
  attempt after the effect kept exactly one record and the selection while the
  NPC turn completed, and the off/on lifecycle.

Qualifications:

1. **Wiring proof, not independent spell math.** The projection shares
   `resolve_entry_cast` with the product; the record is compared with the
   declaration, not with a second independent calculation. No native draw
   (`amount_draw=0`) and no native turn.
2. **The consumer assertion is partial on values.** `idspec` and `flags` are
   compared exactly with the declaration, but `amount` and `packed_time` are
   only positive-checked; their exact values (16, `0x200`) are pinned in the
   model-level `test_magic_entries`, not in the consumer test. This is
   acceptable but should not be overclaimed.
3. **The ledger is inert.** It is a bespoke dict, not the native five-dword
   status record read by the ported `effect_rows` tick and modifier readers.
   The packed duration is stored and nothing expires or consumes it - the
   report records that boundary honestly. Row flags `0x450` include the `0x10`
   duration bit, so the ported `tick_timed_durations` would read `0x200` as
   two minutes and remove the record on expiry; that consumer does not exist
   yet.
4. Withdrawn-viewer, value-level, PORT_ONLY; one admitted save fixture.

## Corrections

- None. No earlier claim of this cycle needed correction.

## Cycle outcome

`completed` for the r1 target "apply an executed cast's effect, not only its
pools" at the recorded sample level. G4 remains PARTIAL: the effect's duration
and stat consumption, connected progression and the ending, and native
draw/turn comparison remain open. C8 stays parked.

## Next coherent outcome

**RE-C604 r1/G4, N=6, review baseline 2761: make the applied cast effect a live
status record with the ported duration tick, not an inert ledger entry.**
The port already has the native record model (`effect_rows.status_append`,
`status_remove_at`, `tick_timed_durations`, `ctx_effect_records`,
`modifier_value`). The r1 record should enter that model, be repacked while
alive and disappear at expiry, with the Training lifecycle and refusals
unchanged. This is the exact boundary r1 recorded, so no new semantic is
invented: if the ported readers have no consumer for `IDSPEC_HACKING_RES`, the
plan requires recording that boundary rather than inventing a stat effect.
