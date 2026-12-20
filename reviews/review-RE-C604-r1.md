# RE-C604 · 2026-12-20 · r1 interval review

**Verdict: `revise_approach` - keep cycle RE-C604 open as r2.** r1's core result
is accepted at the recorded sample level: the cast effect is now the native
five-dword status record, aged by the battle round clock through
`tick_timed_durations`, repacked live and expired on the ported model. Two
recorded boundaries are narrower than the evidence: the port DOES own a
status-record stat reader, and the live removal at the round boundary was not
observed. r2 joins the live record to that reader and pushes the expiry through
the live round clock when the hero survives.

## Accounting

- Cycle RE-C604: baseline **2761**; **one** unique start counted (2762); hard
  maximum 10, **nine** starts remain unused.
- This interval: review baseline **2761**, **N=6**, one start **2762**,
  `completed`. No failed, interrupted, research-only or unfinished start; no
  late-recorded start.
- r2 preserves start 2762 and the cycle ID; review baseline **2762**, N=6,
  first possible start **2763**.

## Per-iteration verdict

### [2762](../evidence/rl5-effect-record-duration-20261220.json) - accept with qualifications

Independently checked against commit `88c4845159`:

- `input_play.run_demo_cast` stores the declared row through
  `effect_rows.status_append` (cap `STATUS_CAP=50`) as `(19, 16, 1104, 0x200,
  -1)`; the entry provenance is a parallel side table, not part of the native
  shape (`replay/input_play.py:4748-4762`).
- `SkirmishUI.finish` calls `_tick_demo_effects` (`replay/skirmish_ui.py:1454`),
  which ticks each stored record through `tick_timed_durations` with
  `elapsed = round - ticked_round` and keeps the provenance aligned
  (`replay/skirmish_ui.py:1375-1403`). The Training snapshot captures and
  restores both lists (`:36-38`, `:58-60`); save load, discard and a snapshot-less
  Training end clear them (`:296-297`, `:315-316`).
- The joined consumer test pins the five-dword shape and its `idspec`/`flags`
  against the entry's independent declaration, the `0x100` repack after the
  round-2 NPC turn with provenance kept, the model boundary (`elapsed` 1 keeps
  `0x100`, `elapsed` 2 removes), and the off/on lifecycle
  (`tests/test_skirmish_viewer_path.py:9628-9677`).

Qualifications:

1. **"No stat reader consumes the record" holds only inside the RL_5 demo
   consumer.** The port owns the native reader: `hero_card.effect_totals` /
   `effective_stats` aggregate status rows through `effect_rows.ctx_effect_records`
   (FUN_14050dd0) and `modifier_value` (FUN_14007fb0); `_BONUS_FIELDS` maps id 19
   to `resist_chopping`, and flags `0x450` pass `_row_gate` with an additive
   `+16`. Checked directly: `effect_totals([], status_records=[(19, 16, 1104,
   0x200, -1)]) == {19: 16}` and `worn_bonuses` names `resist_chopping 16`; the
   repacked `0x100` record still gives 16; an empty list gives `{}`. The demo
   record is simply not joined to that reader.
2. **The removal is model-only.** `elapsed` 2 is proven with the real record on
   the ported model; the live second round is lethal and Training restores the
   snapshot first, so the live removal is a boundary. A non-lethal second NPC
   turn was already demonstrated in this project (retreat routes, iterations
   2739/2742), so it is reachable rather than impossible.
3. **The per-record wrapper does not exercise the native index dance** on a
   multi-record list in the consumer; it is safe for one record at a time and
   the model tests cover the loop.
4. PORT_ONLY, value-level, one admitted save fixture; the elapsed convention is
   the port's (one minute per combat round), not native wall-clock timing.

## Corrections

- r1's boundary "no stat reader" is corrected to "no RL_5 consumer joins the
  record to the existing ported reader". The stored record, its repack, the
  provenance and the lifecycle claims stand.

## Next coherent outcome

**RE-C604 r2/G4, N=6, review baseline 2762: the live record feeds the ported
stat reader and expires.** Join `demo_cast_effects` at read time to
`hero_card.effect_totals` (status-record contribution beside the existing worn
totals, no competing ledger, no mutation of the save data), show
`resist_chopping 16` while the record lives and after the `0x10` repack, and its
reversion when the record is removed - live at round 3 if the hero survives the
second NPC turn, otherwise at the recorded boundary with the real record on the
model. Keep the Training lifecycle, busy/unaffordable refusals and the matched
busy/quiet NPC turn unchanged. Details: [plan r2](AUTONOMOUS_RE_TASK_PLAN.md).

## Limits

PORT_ONLY, value-level, hidden Tk, withdrawn windows, one admitted save fixture.
No native turn, draw or spellbook; no game, DXWnd or runtime access in this
cycle. G4 remains PARTIAL.
