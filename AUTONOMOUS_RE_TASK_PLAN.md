<!-- re-plan {"cycle_id":"RE-C613","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 load-time wear-gate relocation","global_milestone":"G3","baseline_iteration":2779,"review_baseline":2779,"N":6,"latest_review":"reviews/review-RE-C612-r2.md","cycle_hard_max":10,"next_iteration":2780,"review_by_iteration":2785,"review_by_exclusive":true,"review_due_after_iteration":2784,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C613 r1/G3 - The load-time wear gate moves excluded worn records to the backpack

[Prior review](reviews/review-RE-C612-r2.md) · [r2 plan](reviews/archive/RE-C612/task-plan-r2.md) · [r2 reports](reviews/archive/RE-C612/iteration-reports.md) · [closure](reviews/archive/RE-C612/closure.json)

**RE-C612 closed completed at two starts (2778, 2779).** The saved owner-item
view reports the hero sheet the save would load from ONE `hero_card(world)`
read, excludes load-time-gated records from the worn totals and the priority
input, and its acceptance is exact on a crafted copy (summary both ways, card
totals, priority consumer 62/63, admitted control, no silent fallback). What the
port still does not do is the native CONSEQUENCE of the gate: the native returns
the failing clothing to the backpack at load.

## The observable gap

`replay/hero_card.py:_gated_worn_mods` documents the measured rule: a clothing
item (header class 12/14) is worn at load only when the displayed constitution
reaches `tail[10] + level//4`; below that the native returns it to the
backpack. The port applies the rule only as a filter for the sheet, totals and
the view mark: `replay/save_reader.py:load_hero_inventory` still returns the
record as worn and `load_hero_wallet` does not offer it in the backpack.

Three native re-saves (after native load and menu save without opening the
inventory) pin the real outcome in
`tests/fixtures/slot1_equipment_destination.json`, retained as
`runs/regen-watch/5516-slot15/16/17.sav`:

| sheet dword 1 | constitution | worn | backpack | appended to backpack (worn order) |
| --- | --- | --- | --- | --- |
| 7 | 11 | 8 | 126 | 297, 381 (indices 124, 125) |
| 8 | 12 | 9 | 125 | 297 (index 124; 381 stays worn at 6) |
| 9 | 13 | 10 | 124 | none (297 at 6, 381 at 7 stay worn) |

The port already parses those three saves with exactly these counts and
appended references, so the gap is the load path, not the reader. Trigger time
inside load is not established (the fixture's scope says so).

## Outcome

One loaded-world behavior, offline PORT_ONLY, with NO save rewrite:

- **The load relocates.** For a save whose hero fails the gate, the dropped
  worn records leave the worn group and are appended to the backpack group in
  their worn order; every consumer reads the post-relocation state (wallet
  count/money, worn mods, sheet, priorities).
- **The three native re-saves are the acceptance.** Derived inputs at sheet
  dword 1 = 7/8/9 reproduce the pinned worn/backpack counts (8/126, 9/125,
  10/124) and the ordered appended references ([297,381], [297], []),
  comparing ordered groups by kind, reference and amount as the fixture's
  scope states.
- **The evaluation order is decided by those observations** (one pass over the
  original set versus sequential re-evaluation after each move), recorded in
  the evidence - not tuned per value.
- **The admitted save is the control:** nothing dropped, loaded groups
  unchanged.
- **The consumer agrees.** On a relocated save the saved owner-item view shows
  the moved records in the backpack section, and the sheet and priority equal
  the post-load state. The r2 acceptance is not weakened: if its crafted-copy
  expectations change with the relocation, they are updated to the native
  outcome and the old record is preserved.
- **Read-only file.** The relocation is in-memory on load; the native
  persistence after the game's own save is a recorded boundary, proved by the
  fixture, not by rewriting the save.

## Work

1. Read `replay/save_reader.py:load_hero_inventory`/`_load_hero_owner_items`,
   `replay/hero_card.py:_gated_worn_mods`, `replay/input_play.py:read_save_state`
   and the destination fixture with the three retained saves. Write the RED
   first: at the crafted value the current load keeps the record worn.
2. Implement one relocation function in the load path returning relocated
   (wallet, worn) with the moved records appended in worn order; keep
   `load_hero_wallet`, `load_hero_worn`, `load_hero_worn_mods` and
   `load_hero_inventory` consistent, and keep the saved container order
   available where an ordinal consumer needs it.
3. Decide the gate evaluation order from the three observations and record
   which order reproduces 11/12/13 exactly.
4. Extend the focused hidden test (`-k saved_gate`) with the three
   native-derived observations and the view consumer; keep the r2 assertions.
5. If the sheet or priority changes with the relocation, fix the consumer
   rather than re-pinning; keep the focused checks green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k saved_gate`,
`-k saved_sheet`, `-k worn_effect_detail`, `-k pair_swap`,
`-k transfer_persists`; `tests/test_hero_card.py`, `tests/test_effect_rows.py`,
`tests/test_save_corpus.py` and `tests/test_combat_sim.py` (priority arithmetic)
if those modules change.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture plus one
crafted copy; the three native re-saves provide the native acceptance but the
trigger time inside load is not established; the sheet is the port's derived
formulas; no pixel capture. G3 remains PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2779**; review baseline **2779** (the factual STATE
high-water). Zero starts consumed of the hard maximum 10; ten remain. N =
**6** (the default for an ordinary interval): one bounded outcome from the
native re-save acceptance through the load-path implementation to the
view/sheet/priority consumer. First possible start **2780**; review due when the
sixth start above the baseline is consumed (2785) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
