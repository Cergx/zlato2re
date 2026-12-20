<!-- re-plan {"cycle_id":"RE-C608","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 saved owner-item transfer persistence","global_milestone":"G3","baseline_iteration":2771,"review_baseline":2773,"N":3,"latest_review":"reviews/review-RE-C608-r1.md","cycle_hard_max":10,"next_iteration":2774,"review_by_iteration":2777,"review_by_exclusive":true,"review_due_after_iteration":2776,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C608 r2/G3 — The saved owner-item transfer refuses without writing and its round trip order is exact

[Review r1](reviews/review-RE-C608-r1.md) · [r1 plan](reviews/archive/RE-C608/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C608/iteration-reports-r1.md) · [revision closure](reviews/archive/RE-C608/revision-r1-to-r2.json)

**r1 delivered at two starts (2772-2773) and is accepted by the r1 review.**
The saved owner-item view now carries a selected record's section ordinal
and reference and one transfer action, enabled only for a working copy under
`runs/`. Invoking it runs `NativeSave.move_item` -> two byte-identical
`rebuild`s -> a `load_world` reread that confirms the split and the moved
reference -> temp file + `os.replace` -> a `read_save_state` reread that
rebuilds the view. At both client sizes the working-copy sha changes, an
independent reread and a fresh process see the same split, and the round trip
through the rebuilt view restores the original worn+backpack multiset and
counts. A save outside `runs/` keeps the action disabled with unchanged bytes.

## The remaining gap

The transfer handler catches `SavError` and returns before any write
(`replay/input_play.py:3528-3594`), but no consumer observes that refusal:
the r1 test only proves the disabled action for a save outside `runs/`. The
plan's refusal item also names a record the measured transfer rejects
(`replay/save_editor.py:164-257`: occupied clothing/paired cell, group
minimum, reference mismatch). And the round-trip check compares only the
record multiset; `move_item` rotates the source span and appends to the
destination, so the per-group order is deterministic and should be asserted
rather than left as "may differ".

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a WORKING COPY under
`runs/`:

- **A refused transfer changes nothing.** Select a record the measured
  transfer rejects - or, when every worn record is accepted, make the
  selection stale with one direct measured transfer on the working copy -
  invoke the action and assert: the detail line names the refusal reason,
  the working copy's sha256 equals its pre-invoke value, the open view's
  text and counts are unchanged (no rebuild), and no extra window is created.
- **The round trip's per-group order is exact.** After moving one record out
  and back, the worn sequence equals the original minus that record with it
  appended at the end, and the backpack sequence equals the original; the
  multiset assertion stays.
- **Recorded boundaries stay.** The Training-on/moving admission branch is
  unreachable through the registered controls (Training retires the view; an
  open view blocks ground commands), and the "no working copy" branch is
  unreachable because the viewer always passes `--save-file`.

## Work

1. Read the transfer handler and the r1 test; decide whether a worn record
   of the fixture is rejected by the measured transfer (the r1 acceptance
   loop already probes records). Prefer that natural refusal.
2. If every worn record is accepted, prepare the stale selection
   deterministically: after clicking the line, apply one direct
   `NativeSave.move_item` to the working copy so the view's cached
   ordinal/reference no longer match; keep the pre-invoke bytes for the hash
   comparison.
3. Assert the refusal through the registered controls: text starts with
   `Transfer refused:`, sha unchanged, view text/counts unchanged, window
   count not increased.
4. Assert the exact per-group sequences after the round trip against the
   expected order computed from the original parsed save; keep the multiset
   check.
5. Do not re-prove already delivered behavior beyond the focused test.

## Verification and limits

Focused check: `python tests/test_skirmish_viewer_path.py -k
transfer_persists`. Keep failures, skips, callback errors and actual
observations.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; the
working copy is a derived file under `runs/` with its provenance record; the
game's own "return ineligible items to the backpack" rule is not emulated -
only the measured transfer is exercised; no native reload comparison in this
cycle; no pixel capture. The demo/viewer state is not a live actor restore.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. Protect immutable inputs and unrelated
changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2771**; review baseline **2773** (the factual STATE
high-water). Two starts consumed (**2772-2773**) of the hard maximum 10;
eight remain. N = **3**: first possible start **2774**, review after **2776**
(exclusive 2777) or earlier on acceptance. The smaller interval is deliberate:
two bounded refusal/order assertions with retry headroom for a hidden-Tk
harness failure.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
