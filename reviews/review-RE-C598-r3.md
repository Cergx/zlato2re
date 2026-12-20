# RE-C598 · 2026-12-20 · extend_budget

**Keep G3 open for selected-record inspection.** This is an unmet part of
[the r2 contract](archive/RE-C598/task-plan-r2.md), not a new feature cycle.
[Seven starts](archive/RE-C598/iteration-reports-r2-to-r3.md), 2714–2720,
all completed, three in r2, none unfinished. STATE is at 2720; its NEXT is
stale. The interval was spent; the helper now reports `review_pending`.
Keep baseline 2713. **r3: review baseline 2720, N=3, review by 2723**.
Close honestly at ten even if partial. No reset, reporter, user action or
extension of the 09:24:17Z deadline.

## What the player can do

- [2718](../evidence/rl5-saved-inventory-admission-detail-20261220.json)
  fixed a real Training bypass. The movement Viewer's secondary opener and
  Object 1 both use `_saved_inventory_refusal`; only the hit needs the
  GPanel source. The disabled Text now lists backpack labels with raw
  fields, as well as worn names. In `tests/test_skirmish_viewer_path.py`
  (8928–8963), the check counts `kind=0x` lines and requires **at least
  one** without `[unnamed template]`. It does not verify each name, order,
  or amount. No selected detail or digest appears in `open_saved_owner_items`
  (`replay/input_play.py:3360–3479`). A slot name alone is not identity.
- [2719](../evidence/rl5-saved-inventory-after-defeat-20261220.json) adds
  useful symmetry at both sizes, not new gameplay. A withdrawn window after
  restore does not establish its contents. Victory still uses six switches,
  counts the post-restore window and destroys it directly (2585–2692).
  It does not join a pre-battle inspection to the same restored selection.
- [2720](../evidence/rl5-saved-inventory-browser-replacement-20261220.json)
  removes the automatic fitted toggle on movement-wallet preview. Keep this
  fix: there is no generic panel to hide on this route. The browser test
  (8576–8698) actually drives Preview wallet, then **Show saved owner-item**
  at **1280×720 only**. It checks the title suffix and 0/2 headings, not
  the reported item values, the digest, old selection retirement or the HUD.
  This is a different wallet, not an RL_5 area load or a second playable
  battle save. The HUD test still forces the whole source predicate false
  and checks a synthetic nine-worn heading, not ordered contents.

## Decision and handoff

The missing consumer is feasible without a wear-profile join or Journey.
`read_save_state` already hashes the bytes; `save_reader.py:335–365` retains
kind, reference and signed amount in both groups. Use section and ordinal
within that snapshot for identity, UID only for packaged text. A stale label
can survive a failed lookup if the detail is updated piecemeal. Exercise
real read failures: for example `PakError` is not a `ValueError` and is not
caught by the current list-name fallback. This is a static risk, not a
reported failure. Preserve raw inspection and support recovery.

Use the remaining starts for the [joined interaction](../AUTONOMOUS_RE_TASK_PLAN.md),
not further isolated window counts. Reuse 2720's distinguishing slot and the
victory driver, with one contained widget reader for both. Correct the scope
of the 2718/2720 summaries in factual STATE without changing old reports.
No measured performance blocker or speedup. Keep the existing single name
pass and icon reuse; resolve descriptions on selection, not once per row on
open. PORT_ONLY, not live gear, native UI parity or persistence.
