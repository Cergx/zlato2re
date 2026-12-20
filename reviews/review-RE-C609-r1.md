# Review RE-C609 r1/G3 - interval review on acceptance

**Verdict: ACCEPT r1's primary outcome; QUALIFY the unproven edges.
CLOSE RE-C609 COMPLETED at one start (2775) and open RE-C610.**

## What was actually delivered

- Iteration 2775 (commit `af0ab5903a`,
  `evidence/rl5-paired-side-swap-20261220.json`): the saved owner-item view
  names a selected worn accessory's paired cell from that record's own
  `flags` (`rings`/`bracelets` left/right, or `no side flag`) and enables one
  `Swap <pair> sides` action only on a working copy under `runs/`. Invoking
  it runs a fresh `NativeSave` -> `swap_worn_pair(pair)` -> two identical
  rebuilds -> a `load_world` reread that requires the same reference order,
  the same side multiset and a changed side assignment -> temp file +
  `os.replace` -> `read_save_state` and a view rebuild.
- Both sizes (1280x720, 1440x1040): the rings pair (233 right, 236 left) is
  exchanged to left/right, the rebuilt detail line says `rings left`, the
  working copy's sha256 changes, and a fixture outside `runs/` keeps the
  action disabled with unchanged bytes.
- Checks run by the iteration: `pair_swap` 1 OK (16 s), `saved_owner` 4 OK,
  `transfer_persists` 1 OK, `test_save_editor` 24 OK, `journal_hud` 10 OK.
  This review does not rerun them.

## Independently checked

- `tests/test_skirmish_viewer_path.py:9323-9521`: the joined hidden test
  asserts the action state/text, the before/after detail lines, a changed
  sha, at least two windows, the preserved worn reference order and count,
  and the exchanged side bits (`[2,1]` -> `[1,2]`) decoded from the working
  copy. The fixture-outside-`runs/` branch asserts `disabled` and the
  unchanged source sha.
- `replay/input_play.py:3642-3698`: `swap_selected_pair` keeps the shared
  admission and the `runs/` path guard, validates rebuild equality and the
  reread before `os.replace`, and catches BOTH `SavError` module instances
  (`save_reader` and `replay.save_reader`) - the defect class fixed at 2774
  does not recur here by reading.
- `replay/save_editor.py:136-160`: `swap_worn_pair` refuses unknown pairs,
  post-move calls, ambiguous flags, and an empty pair before mutating the
  world copy; `tests/test_save_editor.py:166-214` pins both pairs against
  the native fixture hashes and the empty/duplicate/ambiguous refusals as
  atomic.
- Fixture decode (independent read of
  `tests/fixtures/skirmish/rl5-viewer-slot1.sav`): 10 worn records; rings 233
  `0x8002006c` (right) and 236 `0x8001002c` (left); bracelets 6 `0x8020c`
  (right) and 76 `0x4002c` (left); every paired record carries exactly one
  side and both pairs are occupied. `saved_worn_mods` follows the same
  container order (rows per record 6/3/4 for 233/6/76; kind 9 reference 922
  has none). Clock `(phase 1.0, 20:46)`; the worn-only totals are identical
  with and without the clock (19 effects), matching the aggregation's gate
  applying only in the status-record branch.

## Limits that remain (qualified)

- The paired-cell refusal through the view is NOT observed: both pairs are
  occupied and every paired record has a side flag, so neither `both
  paired cells are empty` nor `ambiguous` is reachable from the admitted
  save. The handler's refusal path is supported by reading plus the
  `NativeSave` unit tests, not by a consumer observation.
- Only the rings pair is exercised through the view; the bracelets mapping
  (`0x40000`/`0x80000`) is covered only at `NativeSave` level, although the
  fixture carries both bracelet records.
- The plan's "fresh Python process decodes the same exchanged flags" was not
  delivered: the post-run decode is `read_save_state` in the same process
  (independent of the Tk view, not of the interpreter).
- The admission refusal in the swap handler is untested; during Training
  the view is retired, so movement-in-progress is the plausible route.
- PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; no
  native reload comparison; the swap is the measured editor operation, not
  a recovered gameplay equip rule. G3 remains PARTIAL.

## Decision

The r1 primary outcome - a worn accessory's paired side visible and one
validated swap persisted through the view - is achieved and honestly
bounded, and no new evidence suggests a defect in the untested edges (the
refusals are atomic at the measured editor and the view catches both error
classes by reading). A second revision would be test-only on a working
feature with no verdict-changing evidence, so the cycle closes COMPLETED
with the qualified limits above, not native parity.

**Next coherent outcome - RE-C610 r1/G3.** The saved owner-item view should
report what the selected worn record actually does: its own modifier rows
(effect, amount, mode) and the worn set's combined effect totals from the
same single native aggregation the Training UI consumes, bound by the saved
container ordinal and checked against an independent decode and a direct
`hero_card.effect_totals` call. Plan written with N=6, baseline 2775.
