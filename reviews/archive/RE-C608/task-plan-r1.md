<!-- re-plan {"cycle_id":"RE-C608","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 saved owner-item transfer persistence","global_milestone":"G3","baseline_iteration":2771,"review_baseline":2771,"N":6,"latest_review":"reviews/review-RE-C607-r4.md","cycle_hard_max":10,"next_iteration":2772,"review_by_iteration":2778,"review_by_exclusive":true,"review_due_after_iteration":2777,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C608 r1/G3 — One saved owner-item transfer is persisted through the rebuilt save

[Prior review](reviews/review-RE-C607-r4.md) · [r4 plan](reviews/archive/RE-C607/task-plan-r4.md) · [r4 reports](reviews/archive/RE-C607/iteration-reports.md) · [closure](reviews/archive/RE-C607/closure.json)

**RE-C607 closed partial at five starts (2767-2771).** The live cast ledger now
ages on the Training round clock in the consumer: round 2 keeps the repacked
record, round 3 removes it after an executed retreat, a second admitted cast gives
two live records with distinct ages and combined totals equal to the direct
clocked call, and the fatal round-5 response is asserted (round stays 4, LIFE 0,
Training off, the held "hero down" label, snapshot gone, mirror restored). The
older record's removal while the newer repacks stays unobserved: the hero cannot
survive the extra round at LIFE 15. The cast chain has absorbed seven cycles; this
cycle returns to the playable spine.

## The observable gap

The saved owner-item view (`open_saved_owner_items` in `replay/input_play.py`) is
the port's only RL_5 inventory surface: it lists the saved worn records
(`+0x109c`), the backpack records (`+0x10`), packaged names, backpack icons and a
click detail for each line. It is strictly READ_ONLY - the disclaimer says no
actor or world is restored, and a player can neither equip nor unequip.

`replay/save_editor.py` already carries the measured write path:
`NativeSave.move_item(group, index, reference)` rotates one complete record to the
opposite group and adjusts the paired-cell flags, `rebuild()` recompresses the
world, and the slot1 group transfer was matched against native reloads
(`tests/fixtures/slot1_editor_flags.json`). The view already holds the exact
owner records, their references and the slot identity that path needs. Nothing
joins them, and no consumer proves that a moved record persists after the save is
reread.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a WORKING COPY under
`runs/` (the source save is opened read-only and never written):

- **One explicit transfer.** The saved owner-item view offers one action for the
  selected record: move a worn record to the backpack (unequip) and a backpack
  record to the worn group (equip), through the existing measured
  `NativeSave.move_item` transfer - no new save layout, no invented slot rules.
- **The view is rebuilt from a reread.** After the action the section lists and
  counts come from re-reading the rebuilt save, not from a cached list: the
  moved record appears in its new section, both counts change by one, and the
  detail line names the new section.
- **The write is validated before it lands.** The rebuilt world is reread
  (`save_reader.load_world`) and the expected worn/backpack split is confirmed
  in memory before the working copy is replaced; two rebuilds of the same edited
  world are byte-identical.
- **A fresh reader sees the same split.** A new process reading the working copy
  decodes the same worn/backpack counts and the same record reference in the same
  section.
- **Refusals change nothing.** Training on, a moving/turning scene, no working
  copy, a read-only or protected path, or a record the measured transfer rejects
  (`SavError`: group minimum, occupied cell, reference mismatch) leave the file
  bytes (sha256 before/after) and the view unchanged, with the named reason.
- **The round trip preserves the records.** Moving one record out and back gives
  the original worn+backpack record multiset and counts (the per-group order may
  differ and is recorded), and the final file is reread as a valid save.

## Work

1. **Observe first.** Read the view, the `--save-file` load path (the path is not
   kept in state today), and `NativeSave.move_item`/`rebuild`/`install`; on a
   working copy record which slot1 records the measured transfer accepts and
   which it rejects.
2. **Carry the working-copy path and bytes** to the view without changing the
   read-only behaviour when no working copy is supplied.
3. **Wire one action:** selected record -> `NativeSave` over the working copy
   bytes -> `move_item` -> `rebuild` -> reread and compare the expected split ->
   write the working copy -> refresh the view from the reread. Write only the
   working copy; refuse anything outside the admitted `runs/` path.
4. **Guard with the existing admission** (`_saved_inventory_refusal`: settled
   scene, Training OFF, not moving/turning) and assert each refusal with an
   unchanged sha256.
5. **Keep the inspection path intact:** no transfer action without a working
   copy; close/reopen still shows the reread state; the existing detail tags
   still resolve.
6. If the existing read path shows a real defect (stale counts, wrong tag,
   unreachable line), write the failing case first, fix the cause and keep the
   focused check green.

## Verification and limits

Focused checks: `test_journal_hud`, the saved-inventory tests in
`test_skirmish_viewer_path`, and `test_save_corpus` if `save_editor` changes.
Failures, skips, callback errors and actual observations are kept.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; the working
copy is a derived file under `runs/` with its provenance record (like
`save_editor`'s experimental marker); the game's own "return ineligible items to
the backpack" rule is not emulated - only the measured transfer is exercised; no
native reload comparison in this cycle; no pixel capture. The demo/viewer state
is not a live actor restore.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2771**; review baseline **2771** (the factual STATE high-water).
Zero starts consumed of the hard maximum 10; ten remain. N = **6**: one coherent
transfer outcome across the view, the save-edit path and its reread acceptance,
with retry headroom for concrete harness failures. First possible start **2772**;
review after **2777** (exclusive 2778) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
