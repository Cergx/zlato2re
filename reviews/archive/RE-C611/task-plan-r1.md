<!-- re-plan {"cycle_id":"RE-C611","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 saved hero sheet detail","global_milestone":"G3","baseline_iteration":2776,"review_baseline":2776,"N":6,"latest_review":"reviews/review-RE-C610-r1.md","cycle_hard_max":10,"next_iteration":2777,"review_by_iteration":2782,"review_by_exclusive":true,"review_due_after_iteration":2781,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C611 r1/G3 - The saved owner-item view reports the hero sheet the save would load

[Prior review](reviews/review-RE-C610-r1.md) · [r1 plan](reviews/archive/RE-C610/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C610/iteration-reports.md) · [closure](reviews/archive/RE-C610/closure.json)

**RE-C610 closed completed at one start (2776).** The saved owner-item detail
named a worn record's effective modifier rows and one summary line carried the
worn set's totals from a single clocked `hero_card.effect_totals` call, bound
by saved container ordinal and checked against an independent decode and a
direct call, with unchanged working-copy bytes. The review qualified two
gaps: the plan promised a per-row "mode" the read path does not carry, and the
view aggregates the raw worn set while the played card applies the load-time
constitution gate first. PORT_ONLY limits stay.

## The observable gap

The saved owner-item view shows raw worn rows and their sum, but not what the
loaded hero actually gets. Two concrete disagreements are possible today:

- The played `hero_card(world)` first applies `_gated_worn_mods`: a clothing
  record whose displayed constitution fails the native load-time gate is
  returned to the backpack, so neither its rows nor its intrinsics apply.
  The view uses `saved_worn_mods` directly, so it can name rows and totals the
  loaded hero does not have.
- The player sees no sheet result at all - maximum LIFE, ENERGY, AP, AC,
  capacity, immunities or named bonuses - although `read_save_state` already
  reads the hero card for the cast inputs.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a WORKING COPY under
`runs/` (the source save is opened read-only and never written):

- **The view uses the loaded worn set.** A gated clothing record's detail line
  names it as not worn at load (with the gate reason) instead of listing its
  rows, and no gated row contributes to the worn-set totals. `saved_worn_mods`
  keeps its raw container order so the section ordinals of the existing
  transfer and swap actions are unchanged.
- **One sheet summary from one card read.** A summary reports the loaded
  sheet's maximum LIFE, ENERGY, AP, AC and capacity, its immunities and its
  named worn bonuses, computed from ONE `hero_card(world)` read of the same
  bytes and equal field by field to an independent direct call.
- **The exclusion is proven where the fixture is silent.** The admitted save
  drops nothing (recorded), so the gated-record path is proven by a focused
  unit check with a synthetic clothing worn set whose gate refuses, asserting
  the record is excluded from both the detail source and the totals while the
  ungated set keeps it - the same shared helper the view uses.
- **Read-only and unchanged lifecycle.** The working copy's sha256 is
  unchanged by opening the view and selecting records; the transfer and swap
  tests stay green and untouched; the view still closes cleanly.

## Work

1. **Observe first.** Record the admitted fixture's `hero_card` output
   (dropped references, derived stats, immunities, bonuses) and confirm that
   the raw and gated worn totals agree there. Keep the observed values for
   evidence.
2. **Carry the card, not a reshaped list.** Extend `read_save_state` with the
   loaded card's relevant fields (effective totals, derived sheet, bonuses,
   gated/dropped references) while keeping `saved_worn_mods` in raw container
   order. If the dropped references are not exposed, add them to the card
   return or recompute the same gate from its stats and level.
3. **Render.** Mark a gated record in its detail line, exclude it from the
   totals, and add one compact sheet summary; name unknown effect ids
   numerically instead of guessing.
4. **One focused hidden test** (`-k saved_sheet`) at both sizes plus the
   synthetic gate unit check: card equality, gated exclusion, unchanged sha,
   no callback errors.
5. If the view and the card disagree, write the failing case first, fix the
   cause and keep the check green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k saved_sheet`,
`-k worn_effect_detail`, `-k pair_swap`, `-k transfer_persists`;
`tests/test_hero_card.py` and `tests/test_effect_rows.py` if those modules
change.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; the gate
exclusion is unit-proven but not observable on the admitted save; the sheet is
the port's derived formulas, not a native observation; no native reload
comparison; no pixel capture. G3 remains PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2776**; review baseline **2776** (the factual STATE
high-water). Zero starts consumed of the hard maximum 10; ten remain. N =
**6** (the default for an ordinary interval; the hard maximum is 10): one
bounded outcome across the gated worn set, the sheet summary and the
hidden-Tk harness. First possible start **2777**; review after **2782**
(exclusive 2783) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
