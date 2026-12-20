<!-- re-plan {"cycle_id":"RE-C612","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 gated saved sheet observation","global_milestone":"G3","baseline_iteration":2777,"review_baseline":2777,"N":6,"latest_review":"reviews/review-RE-C611-r1.md","cycle_hard_max":10,"next_iteration":2778,"review_by_iteration":2783,"review_by_exclusive":true,"review_due_after_iteration":2782,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C612 r1/G3 - The saved view's gated-record exclusion is observed end to end

[Prior review](reviews/review-RE-C611-r1.md) · [r1 plan](reviews/archive/RE-C611/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C611/iteration-reports.md) · [closure](reviews/archive/RE-C611/closure.json)

**RE-C611 closed completed at one start (2777).** The saved owner-item view
reports the hero sheet the save would load from ONE `hero_card(world)` read,
excludes load-time-gated records from the worn totals, marks a gated record
and keeps raw container order, with unchanged working-copy bytes at both
sizes. The review qualified three things: the synthetic unit check asserts
only the shared helper's return, not the detail source or the totals; the
view's gated branch is dead on the admitted fixture; and `saved_effect_totals`
still feeds turn priorities from the RAW worn set. PORT_ONLY limits stay.

## The observable gap

On the admitted save nothing fails the load-time constitution gate, so the
gated state of the view is never observed: the marked detail line, the reduced
totals, the exclusion count and the priority aggregation are all exercised
only in their ungated form. A working copy under `runs/` whose hero
constitution is lowered is a legitimate read-only target: `NativeSave` can set
one sheet dword and rebuild deterministically, and the viewer opens it with
`--save-file`. The r1 unit check also stops one line short of the consequence
it claims: an offline decode already shows the low-constitution worn set drops
clothing 297/381 and changes the totals (effect 28 -3 -> -10; 43/45/9/10
disappear), yet no assertion compares the gated and raw aggregation.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a CRAFTED WORKING COPY
under `runs/` (the admitted save is read-only and never written):

- **The gated exclusion is observed.** The crafted copy's hero constitution is
  lowered by `NativeSave.set_sheet_dword(1, value)` (the smallest documented
  value that drops a non-empty clothing set, verified with
  `_gated_worn_mods`; two rebuilds identical). In the view a gated record's
  detail line reads `not worn at load: constitution gate` with no rows, the
  exclusion count names the dropped references, and the worn-set totals equal
  the gated aggregation and differ from the raw one.
- **The sheet still matches the card.** The summary equals an independent
  `hero_card(world)` call on the MODIFIED world field by field (maximum
  LIFE/ENERGY/AP, AC, capacity, immunities, named bonuses), and the sheet's
  effect totals equal the card's.
- **One set for every consumer.** `saved_effect_totals` (the turn-priority
  input) aggregates the same gated set as the view and the card; the hero
  priority is checked against the card totals input. If the initiative total
  does not change on this crafted copy, assert the totals input identity and
  record the boundary instead of a changed priority.
- **The helper consequence is pinned.** The unit check asserts
  `effect_totals(kept) ==` the gated aggregation, `!=` the raw aggregation, and
  that no dropped reference contributes a row to the detail source - the
  assertion RE-C611's plan promised.
- **Read-only and unchanged lifecycle.** The crafted copy's sha256 is
  unchanged by opening the view and selecting records; the view closes cleanly;
  the unmodified admitted save still drops nothing and its totals stay equal
  to the raw aggregation (regression control).

## Work

1. **Craft and verify the copy.** `NativeSave(admitted_bytes)` →
   `set_sheet_dword(1, value)` → two identical `rebuild()` results → write
   under `runs/<id>/`. Record the source digest, the chosen value, the rebuilt
   digest and the dropped references from `_gated_worn_mods` with the parsed
   stats and level.
2. **Keep the raw ordinals.** `saved_worn_mods` and the worn record count stay
   unchanged, so the transfer/swap ordinals of the existing tests are
   untouched; the gated set is a filter, not a rewrite.
3. **One set for the priorities.** Feed `saved_effect_totals` from the gated
   aggregation (or record exactly why the priority path must stay raw, with the
   observed priority values).
4. **One focused hidden test** (`-k saved_gate`) at both sizes plus the unit
   extension: marked gated line, gated totals, card equality, exclusion count,
   unchanged sha, clean close, no callback errors.
5. If the view and the card disagree, write the failing case first, fix the
   cause and keep the check green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k saved_gate`,
`-k saved_sheet`, `-k worn_effect_detail`, `-k pair_swap`,
`-k transfer_persists`; `tests/test_hero_card.py` and `tests/test_effect_rows.py`
if those modules change.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture plus one
crafted copy derived from it; the crafted copy is an artificial sheet, not an
admitted game state; the sheet is the port's derived formulas, not a native
observation; no native reload comparison; no pixel capture. G3 remains
PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2777**; review baseline **2777** (the factual STATE
high-water). Zero starts consumed of the hard maximum 10; ten remain. N =
**6** (the default for an ordinary interval; the hard maximum is 10): one
bounded outcome across the crafted gated copy, the observed exclusion and the
consumer consistency. First possible start **2778**; review after **2783**
(exclusive 2784) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
