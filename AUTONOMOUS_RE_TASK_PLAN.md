<!-- re-plan {"cycle_id":"RE-C605","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training cast effect aggregation","global_milestone":"G4","baseline_iteration":2763,"review_baseline":2763,"N":6,"latest_review":"reviews/review-RE-C604-r2.md","cycle_hard_max":10,"next_iteration":2764,"review_by_iteration":2770,"review_by_exclusive":true,"review_due_after_iteration":2769,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C605 r1/G4 — The worn sheet and the live record aggregate once, natively

[Prior final review](reviews/review-RE-C604-r2.md) · [Prior closure](reviews/archive/RE-C604/closure.json) · [Prior reports](reviews/archive/RE-C604/iteration-reports-r2.md)

**RE-C604 closed completed at two starts (2762-2763).** The applied cast effect
is the native five-dword status record, aged by the battle round clock, joined
to the ported hero-card reader (`{19: 16}` `resist_chopping`), repacked live and
reverted at expiry on the model with the real record.

## The observable gap

The consumer keeps two separate totals:

- `saved_effect_totals` = `hero_card.effect_totals(worn_mods)` - worn rows only
  (`replay/input_play.py:913-934`);
- `demo_cast_effect_totals` = `hero_card.effect_totals([], status_records)` -
  status rows only (`replay/effect_rows.py:464-472`).

The native card aggregates them in ONE call:
`effect_totals(worn_mods, status_records=_status)` (`replay/hero_card.py:571`).
Per `modifier_value` (`FUN_14007fb0`, `replay/effect_rows.py`), `0x40` is
additive, `0x80` is relative (`amount * 0.01 * base`) and `0x100` is replace
(later rows keep the max-absolute; any replace discards the additive sum). For
purely additive rows the two partial sums coincide with the combined call; for a
replace or relative status row they do not. The split is therefore a recorded
risk, not an equivalent decomposition. Worn rows are non-empty in the admitted
save (slot1 has ten worn records); only the status-only call uses empty rows.

## Outcome

At 1280x720 and 1440x1040, in the [withdrawn production viewer](tests/test_skirmish_viewer_path.py)
with `--play rl_5 --training-mode full`, the consumer exposes the combined
native total for the real worn rows plus the live record, and that value equals
the single `hero_card.effect_totals(worn_mods, status_records=records)` call -
not merely the sum of the two partials. Replace and relative semantics are
pinned with synthetic rows at the model level.

## Work

1. **Reproduce first.** With the real worn rows and the live record, find or
   construct an id/flags case where the sum of the two partials differs from
   the native combined call (a `0x100` replace status row on an id present in
   the worn rows is the expected shape). Retain the failing comparison; do not
   edit pools or the save to force it - a model-level synthetic row is allowed
   when the admitted save has no overlapping id.
2. **One aggregation.** Compute the combined total once from
   `hero_card.effect_totals(worn_mods, status_records=records)` and expose it
   beside the existing partial values. Keep the partials as provenance and
   inputs; do not mutate save data and do not add a competing record store.
3. **Live additive case.** With `elem_brick_wall` the combined total for id 19
   is the worn contribution plus 16 while alive, unchanged after the `0x100`
   repack (flags unchanged), and back to the worn-only value when the record is
   removed at elapsed 2 on the model with the real record. State the elapsed
   convention; do not claim native wall-clock timing. Live round-3 removal stays
   a boundary if no admitted retreat survives.
4. **Replace and relative.** Model-level rows: a status `0x100` row replaces a
   worn value instead of adding; a `0x80` row scales the base; a row with no
   mode bits contributes nothing; a replace row discards a prior additive sum.
   Assert the combined call's exact value in each case.
5. **Lifecycle and refusals stay.** The Training snapshot captures/restores the
   combined total; a save load, discard or snapshot-less end clears it. Busy and
   unaffordable casts change no record, total, pool, LIFE, mirror or index and
   keep the selection; the matched busy/quiet NPC turn remains equal.
6. **Update tests honestly.** Extend the joined `per_entry_cast_chain`
   consumer test with the combined assertion and keep the model-level magic
   tests. An assertion that a field merely exists is not enough.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect retain a failing consumer case, fix the
cause and show it green at both sizes with focused viewer, skirmish UI, magic
entry, hero-card and Training movement checks as affected. A fixture or model
test cannot replace the registered controls and their settled results.

No seeding, forced turns, invented targets, pool edits to make a refused entry
affordable, changes to spell rules, costs or RNG. The projection shares
`resolve_entry_cast` with the product: this is a wiring proof, not independent
spell math, a native draw or general spellbook support. The demo record is not a
save record; the per-record tick wrapper does not exercise the native
multi-record index dance. PORT_ONLY, value-level sampling, no pixel capture.
Keep C8 parked without a sourced Client idle draw. No Journey, inventory, wear
or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. No night window is open; none is assumed. Protect
immutable inputs and unrelated changes. No game data, PNGs, dumps or saves in
commits.

## Accounting

Cycle baseline **2763**; review baseline **2763** (the RE-C604 final review
covered 2763). This is a fresh cycle: no start is inherited and the hard maximum
of 10 applies from zero. N = **6**. First possible start **2764**; review after
**2769** or earlier on acceptance, material invalidation, a necessary protected
change or repeated equivalent failures without a useful alternative.

Count failed and interrupted starts against the hard maximum of 10. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
