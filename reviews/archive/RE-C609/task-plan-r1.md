<!-- re-plan {"cycle_id":"RE-C609","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 saved owner-item paired accessory side and swap persistence","global_milestone":"G3","baseline_iteration":2774,"review_baseline":2774,"N":4,"latest_review":"reviews/review-RE-C608-r2.md","cycle_hard_max":10,"next_iteration":2775,"review_by_iteration":2779,"review_by_exclusive":true,"review_due_after_iteration":2778,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C609 r1/G3 — A worn accessory's paired side is shown and swapped through the saved view

[Prior review](reviews/review-RE-C608-r2.md) · [r2 plan](reviews/archive/RE-C608/task-plan-r2.md) · [r2 reports](reviews/archive/RE-C608/iteration-reports.md) · [closure](reviews/archive/RE-C608/closure.json)

**RE-C608 closed completed at three starts (2772-2774).** The saved
owner-item view persists one measured transfer between the worn and backpack
groups on a working copy under `runs/`, validates the rebuilt save before the
atomic replace, rebuilds itself from the reread, and round-trips the original
records with an exact per-group order. A refused transfer is observed through
the view with unchanged bytes, unchanged text and no rebuild, and a real defect
was fixed (the handler missed the second `SavError` module instance). The
remaining branches are unreachable through the registered controls; the
PORT_ONLY limits stay.

## The observable gap

The saved owner-item view now moves records between the worn and backpack
groups, but it says nothing about the paired screen cells that rings and
bracelets occupy. `replay/save_editor.py` carries the measured semantics:
`_PAIRED_CELLS` = rings (kind 17, left 0x10000, right 0x20000) and bracelets
(kind 15, left 0x40000, right 0x80000), matched against native reloads
(`tests/fixtures/slot1_paired_cells.json`), and `NativeSave.swap_worn_pair(pair)`
exchanges the two sides without reordering records. No consumer uses that
operation and the read path does not expose the side flags at all, so a player
can neither see which side a worn accessory occupies nor change it.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a WORKING COPY under
`runs/` (the source save is opened read-only and never written):

- **The paired side is visible.** The detail line of a selected worn
  ring/bracelet record names the paired cell it occupies (`rings left`,
  `rings right`, `bracelets left`/`right`), read from that record's owner flags;
  a worn record of a paired kind without a side flag says `no paired cell`
  instead of guessing. Other records keep their existing detail line.
- **One explicit swap.** Selecting a worn accessory whose pair has an occupied
  cell enables one action naming the pair. Invoking it runs a fresh
  `NativeSave` over the working-copy bytes -> `swap_worn_pair(pair)` -> two
  byte-identical `rebuild`s -> a `load_world` reread confirming the two records'
  side flags exchanged while the worn count and record order are unchanged ->
  temp file + `os.replace` -> `read_save_state` reread rebuilding the view. The
  working copy's sha256 changes, the reopened detail names the exchanged sides,
  and a fresh Python process decodes the same exchanged flags.
- **Refusals change nothing.** A pair with no occupied cell (or flags the
  measured editor rejects as ambiguous) leaves its named refusal in the detail
  line, the working copy's sha256 unchanged, the view text unchanged and no
  window rebuilt.
- **The read path stays.** Without a working copy the swap action stays
  disabled; close/reopen still shows the reread state; the transfer action and
  its test are unchanged.

## Work

1. **Observe first.** Read the owner-record flags of the admitted fixture and
   list which worn records are rings/bracelets, which side each occupies and
   whether a pair has no occupied cell (the natural refusal). Keep the
   observed rows for the evidence.
2. **Carry the side from the read path.** Extend the saved-state read (or the
   view's own owner-record walk) so each worn entry keeps its paired-cell side
   without changing the existing section ordinals, references or tags.
3. **Wire one action** through the same validated persistence sequence as the
   transfer: fresh editor per invocation, two identical rebuilds, reread check
   of the exchanged flags and unchanged order/count before the atomic replace,
   then the read_save_state rebuild. Write only the working copy under `runs/`.
4. **Guard with the existing admission** (`_saved_inventory_refusal`: settled
   scene, Training OFF, not moving/turning) and the `runs/` path guard; assert
   the refusal with an unchanged sha256 and an unchanged view.
5. **One focused hidden test** for acceptance + refusal at both sizes
   (`-k pair_swap`); keep `-k transfer_persists` green and untouched.
6. If the read path shows a real defect (wrong side, stale flags after a
   transfer), write the failing case first, fix the cause and keep the check
   green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k pair_swap` and
`-k transfer_persists`; `tests/test_save_editor.py` if `save_editor` changes.
Failures, skips, callback errors and actual observations are kept.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; the working
copy is a derived file under `runs/` with its provenance record; the swap is the
measured editor operation, not a recovered gameplay equip rule - the game's own
paired-cell effect on the played character is not emulated or claimed; no native
reload comparison in this cycle; no pixel capture. The demo/viewer state is not a
live actor restore. G3 remains PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2774**; review baseline **2774** (the factual STATE high-water).
Zero starts consumed of the hard maximum 10; ten remain. N = **4**: one bounded
outcome across the side-flag read, the swap action and its refusal, with retry
headroom for the hidden-Tk harness; the interval is short because the harness
and the measured operation already exist. First possible start **2775**; review
after **2778** (exclusive 2779) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
