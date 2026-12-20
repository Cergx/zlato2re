# Review RE-C607 r1/G4 - early interval review on acceptance

**Verdict: QUALIFY r1; revise the approach inside the same cycle (RE-C607 r2).**
The round-2 aging is real and asserted, but the plan's primary acceptance - the
live round-3 removal - was not observed, and the recorded boundary is not yet
supported: every one of the 149 preview-admitted retreat clicks executed
nothing at all.

## What was actually delivered

Iteration 2767 (commit `a185df45c3`, `evidence/rl5-live-aging-boundary-20261220.json`,
reproduction `python tests/test_skirmish_viewer_path.py -k per_entry_cast_chain`)
delivered, at 1280x720 and 1440x1040 in the withdrawn RL_5 Training viewer:

- **Round 2 after the first NPC response**: the live record is
  `(19, 16, 1104, 0x100, -1)`, the provenance list is aligned on
  `elem_brick_wall`, `demo_cast_effect_totals == {19: 16}`, and
  `combined_effect_totals` equals the direct clocked
  `hero_card.effect_totals(worn, status_records, phase, hour, minute)` call.
- **Model pins with the real record**: elapsed 1 repacks `0x200 -> 0x100`,
  elapsed 2 removes the record, and the stat reader returns `{}`.
- **Lifecycle**: Training off restores the pre-ON ledger, a fresh ON starts empty.

Independently checked: the assertions are real comparisons, not echoes
(`tests/test_skirmish_viewer_path.py` lines ~9690-9710), and the run artifacts
(`runs/re-c602-2759/entry-chain-{1280x720,1440x1040}.json`) carry the same
record, totals and combined values at both sizes.

## What is NOT established (the reason for r2)

- **The live round-3 removal.** The retreat search previewed 416 cells over
  rings radius 10..3 through the product's own `preview_command`; 149 were
  admitted and every admitted cell was clicked through the registered ground
  binding. The recorded result per row: `moved: false`, `walk: false`,
  `ap_before == ap_after == 38`, `click_error: null`, and an unchanged label
  (`turn=hero`, LIFE 15, AP 38) at both sizes. So the data does NOT show "no
  admitted route survives"; it shows that the click route executed no command
  at all. A preview-admitted cell that produces no walk, no AP change and no
  refusal text is an inconsistency of the harness (coordinate mapping, stale
  widget, or a product guard) that must be diagnosed, not recorded as a
  boundary. Until then the hero's LIFE 15 and the lethality of the second
  response remain unmeasured.
- **The second live record.** Item 3 was never attempted; there is no evidence
  either way.

Structural qualification: the test's live-removal assertions are guarded by
`if live is not None and live['training'] and live['hero_alive']`, so the
primary acceptance silently degrades to "boundary recorded" whenever the
retreat does nothing. r2 must make a no-op route impossible to pass as a
boundary.

Minor: the run artifacts were written into the reused `runs/re-c602-2759`
directory, so the file name does not carry the 2767 identity; read them by
content, not by name.

## Limits (kept, not waived)

PORT_ONLY value-level hidden-Tk sampling; one live record; the retreat search is
bounded to rings 10..3 and to the registered click; the model expiry is not a
live battle observation; the elapsed convention is the port's one minute per
round; the demo record is not a save record; the projection shares
`resolve_entry_cast` with the product; no pixel capture; one admitted save
fixture.

## Next coherent outcome

RE-C607 r2, same cycle and same outcome: make the retreat route execute and then
observe the live removal. First diagnose the no-op click (`lmb_ground_point`
result, `skirmish_owns_ground`, the `run_skirmish_move` refusal or
`movement.route_error`, and the actual `image_rect` against the test's
`widget_map_view` mapping) and either fix the test mapping or record the product
refusal with its exact reason. Then, after a retreat that really starts and
settles a walk, End turn and assert round 3 with the hero alive: `records == []`,
`sources == []`, `totals == {}` and `combined == the worn-only clocked call`.
If the second response is lethal on every executed retreat, record that boundary
with per-row executed/refused evidence - only after real attempts - and keep the
model proof. A second effect-declaring cast, if admitted, gets its own aging and
alignment assertion. Keep the lifecycle check.
