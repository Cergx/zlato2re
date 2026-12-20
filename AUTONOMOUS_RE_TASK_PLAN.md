<!-- re-plan {"cycle_id":"RE-C610","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 saved owner-item effect detail","global_milestone":"G3","baseline_iteration":2775,"review_baseline":2775,"N":6,"latest_review":"reviews/review-RE-C609-r1.md","cycle_hard_max":10,"next_iteration":2776,"review_by_iteration":2781,"review_by_exclusive":true,"review_due_after_iteration":2780,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C610 r1/G3 - The saved owner-item view reports a worn record's modifiers and the worn set's effect totals

[Prior review](reviews/review-RE-C609-r1.md) · [r1 plan](reviews/archive/RE-C609/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C609/iteration-reports.md) · [closure](reviews/archive/RE-C609/closure.json)

**RE-C609 closed completed at one start (2775).** The saved owner-item view
names a worn ring/bracelet record's paired screen cell from its own flags and
swaps that pair on a working copy under `runs/` through a fresh
`NativeSave.swap_worn_pair`, two identical rebuilds and a `load_world` reread
of the exchanged sides with unchanged order and count before the atomic
replace; the view is rebuilt from the reread and both sizes are covered. The
review qualified the unproven edges: the paired-cell refusal is unreachable in
the admitted save, only the rings pair runs through the view, and the
fresh-process decode was not delivered. PORT_ONLY limits stay.

## The observable gap

The saved owner-item view shows a worn record's name, reference, amount,
kind, icon state and paired cell, but nothing about what the accessory does:
its compiled modifier rows (effect id, amount, mode) and the worn set's
combined effect totals are not shown. The data already exists read-only -
`read_save_state` retains `saved_worn_mods` in saved container order and the
save clock - and the same native aggregation (`hero_card.effect_totals` via
`effect_rows.combined_totals`) already backs the Training UI. A player
inspecting a saved accessory therefore cannot see its effect, although the
view is the one place the saved records are read.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, with `--save-file` pointing at a WORKING COPY under
`runs/` (the source save is opened read-only and never written):

- **The selected worn record's modifiers are visible.** Its detail line
  names each modifier row of that record - effect id and short name, amount
  and mode - from the same `_effective_rows` selection the stats use (rings
  and bracelets take their template rows; other kinds their saved rows). A
  worn record without rows says so explicitly.
- **The worn set's totals are one native call.** One summary line reports the
  worn set's effect totals from exactly one `hero_card.effect_totals(
  saved_worn_mods)` call, each effect id with its short name and total. It
  equals an independent direct call over the same rows, and the number of
  aggregated rows equals an independent decode of the save's worn container.
- **The binding is by record, not by accident.** The selected record's saved
  container ordinal indexes `saved_worn_mods`; the test independently decodes
  the container order and asserts `(kind, reference)` at every ordinal - a
  mismatch is a real defect: write the failing case first, fix the cause.
- **Read-only.** The working copy's sha256 is unchanged by opening the view
  and selecting records, the transfer and swap actions and their tests are
  unchanged, and the view still closes cleanly.
- The save clock is passed to the call site like the Training UI does, and
  the recorded fact is that worn-only rows are not clock-gated by the native
  aggregation (verified on the fixture: identical totals with and without the
  clock) - no gate is claimed.

## Work

1. **Observe first.** Decode the admitted fixture's worn container order,
   each record's rows and the template-vs-saved source per kind; list which
   effect ids appear and their totals. Keep the observed rows for evidence.
2. **Carry the rows into the view** from `saved_worn_mods` by section
   ordinal, keeping the existing section ordinals, references and tags.
3. **Render** the selected record's rows in the detail line and one worn-set
   totals summary from a single aggregation call; name unknown effect ids
   numerically instead of guessing.
4. **One focused hidden test** (`-k worn_effect_detail`) at both sizes:
   independent decode equality, direct-call equality, unchanged sha, no
   callback errors, and the no-rows record's explicit line. Keep
   `-k pair_swap` and `-k transfer_persists` green and untouched.
5. If the ordinal binding or a total disagrees with the independent call,
   write the failing case first, fix the cause and keep the check green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k
worn_effect_detail`, `-k pair_swap`, `-k transfer_persists`;
`tests/test_effect_rows.py` and `tests/test_hero_card.py` if those modules
change.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; the
rows are read-only save data plus template inputs, not the played character's
live effective state; no native reload comparison; no pixel capture; the
clock gate is recorded as not applying to worn-only rows. G3 remains PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2775**; review baseline **2775** (the factual STATE
high-water). Zero starts consumed of the hard maximum 10; ten remain. N =
**6** (the default for an ordinary interval; the hard maximum is 10): one
bounded outcome across the row binding, the detail rendering and the combined
totals, with retry headroom for the hidden-Tk harness. First possible start
**2776**; review after **2781** (exclusive 2782) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
