# Review RE-C611 r1/G3 - early interval review on acceptance

**Verdict: ACCEPT r1's primary outcome; QUALIFY its gate proof (the synthetic
check stops at the shared helper, the consumer's gated rendering is unexercised)
and one internal disagreement it leaves. CLOSE RE-C611 COMPLETED at one start
(2777) and open RE-C612.**

## What was actually delivered

- Iteration 2777 (commit `d0576453cf`,
  `evidence/rl5-loaded-sheet-view-20261220.json`): `read_save_state` now also
  carries `saved_hero_sheet` from the `hero_card(world)` read it already makes
  for the cast inputs - level, maximum LIFE/ENERGY/AP, AC, capacity,
  immunities, named worn bonuses, effect totals and the dropped references -
  while `saved_worn_mods` keeps raw container order.
- The saved owner-item view excludes the dropped references from the worn-set
  totals, marks a selected gated record as `not worn at load: constitution
  gate` instead of listing rows, and adds one sheet summary label.
- Both sizes (1280x720, 1440x1040) on a working copy under `runs/`: the
  summary equals an independent `hero_card` call field by field, the totals
  equal the gated aggregation, the admitted fixture drops nothing (recorded),
  and the working copy's sha256 is unchanged.
- Checks run by the iteration: `saved_sheet` 1 OK (10 s), `worn_effect_detail`
  1 OK, `pair_swap` 1 OK, `transfer_persists` 1 OK, `test_effect_rows` 35 OK,
  `test_hero_card` 17 OK. This review does not rerun them.

## Independently checked (offline reads only)

- `replay/input_play.py:934-968`: one `hero_card(world)` call feeds both the
  cast tuple and the sheet; the gate is recomputed with
  `parse_hero_core(world)['stats']` and `_card['level']` - exactly the
  arguments `hero_card` itself passes at `replay/hero_card.py:553-556`
  (`level = xp_to_level(core['xp'])`, then `_gated_worn_mods(worn_mods,
  core['stats'], level)`), so the recomputation cannot drift from the card.
- `replay/input_play.py:3441-3452`: `gated_mods` filters raw `worn_mods` by the
  dropped reference set and the single clocked `effect_totals` call uses it;
  `:3643-3652` marks a dropped reference instead of rows; `:3756-3775` renders
  the summary from the card's derived maxima, immunities and bonuses.
- Fixture decode (`tests/fixtures/skirmish/rl5-viewer-slot1.sav`, my own
  offline read): stats `(8,11,20,13,9,7,11)`, level 20, 10 worn modifier rows,
  `_gated_worn_mods` drops nothing; the card's derived LIFE 80, AC 13,
  capacity 48.0; totals cover 19 effect ids. Gated and raw totals are equal
  here, as recorded.
- Synthetic low-constitution set (same worn rows, con -1000): the helper drops
  clothing 297/381 and the totals really change - `effect_totals(raw)` has
  effect 28 at -3, 43 at 2, 45 at 8, 9 and 10 at 2; the gated aggregation has
  28 at -10 and none of 43/45/9/10. So the consumer consequence is directly
  observable with one extra line in the unit check.

## Qualified

- **The gate proof stops at the helper.** `test_hero_card.py:194-214` asserts
  only the helper's return (`dropped_low` non-empty, disjoint from kept, count
  matches). The r1 plan's outcome promised the check would assert exclusion
  from both the detail source and the totals; neither `effect_totals` nor the
  detail path is called. My decode above shows the assertion is cheap and
  would catch a real regression, so this is a proof-strength gap, not a
  delivered proof of the plan's wording.
- **The view's gated branch is dead on the admitted fixture.** No test selects
  a gated record or observes the exclusion count; the new view test opens the
  view but selects nothing and does not assert a clean close (it destroys the
  Toplevel itself). The wiring is code-visible and correct as read, but
  unproven by execution.
- **One read state, two totals.** `saved_effect_totals`
  (`replay/input_play.py:915,960`) still aggregates the RAW worn set and feeds
  `skirmish_priorities` (`:972-987`). On a save with gated clothing the turn
  priority would use rows the loaded card discards, while the view and the
  sheet use the gated set. Nothing is dropped on this fixture, so no
  disagreement is observable here.
- PORT_ONLY value-level hidden Tk; one admitted save fixture; the sheet is the
  port's derived formulas, not a native observation; no native reload
  comparison. G3 remains PARTIAL.

## Decision

The primary outcome - the view reporting the sheet the save would load, with
the loaded worn set for the totals and one card-derived summary, bound to the
same bytes and leaving them unchanged - is achieved and honestly bounded at
one start. The qualifications are not a wrong result, and they cannot be
settled by another pass over the same admitted fixture: the fixture drops
nothing. They share one coherent successor outcome - observe the gate end to
end on a crafted working copy - which is new work, not a test-only revision of
this one. The cycle therefore closes COMPLETED with the limits above, not
native parity.

**Next coherent outcome - RE-C612 r1/G3.** Craft a working copy under `runs/`
from the admitted save whose hero constitution makes a clothing record fail
the load-time gate (`NativeSave.set_sheet_dword(1, value)`), and in the
withdrawn production viewer at both sizes observe the gated record marked as
not worn at load, absent from the totals, and the sheet summary equal to an
independent `hero_card` call on the modified world - with the crafted copy's
sha256 unchanged by viewing and the priorities aggregated from the same gated
set. Plan written with N=6, baseline and review baseline 2777.
