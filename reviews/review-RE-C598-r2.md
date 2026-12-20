# RE-C598 · interval review · 2026-12-20 · extend_budget

Keep G3 open. [Four starts](archive/RE-C598/iteration-reports-r1-to-r2.md),
2714–2717, all completed, none unfinished. STATE is at 2717; replace its
stale r1 NEXT, not the high-water. The helper now says `review_pending`,
not `review_due`. Preserve baseline 2713. **r2: review baseline 2717, N=3,
review by 2720** (at most seven of ten starts used then). No reset,
activation, reporter or user action. No change to the 09:24:17Z deadline.

## What the evidence supports

[2714](../evidence/rl5-saved-inventory-surface-20261220.json) and
[2715](../evidence/rl5-saved-inventory-lifecycle-20261220.json) establish a
usable PORT_ONLY snapshot entry at both sizes: the Object 1 hit creates a
withdrawn window, repeated hit does not create another, WM dismissal works,
Training ON retires it and OFF permits reopening. [2716](../evidence/rl5-saved-inventory-after-victory-20261220.json)
adds a counted victory restore, a new window and fresh movement to (69,86).
[2717](../evidence/rl5-saved-inventory-live-state-20261220.json) distinguishes
nine worn records after synthetic removal from the original ten. This is
saved Viewer state, not a live actor, current ammo or persistence.

The [r1 acceptance](archive/RE-C598/task-plan-r1.md) is not complete:

- In `tests/test_skirmish_viewer_path.py:8540–8784` the HUD test computes
  `expected` but checks only the synthetic heading. The separate button
  test compares section counts using the product parser, not row identity,
  values, scroll access or packaged detail. The source control replaces the
  whole availability predicate with false. It proves refusal downstream of
  that result, not a changed source read. The victory test (2585–2692) uses
  six flags, counts a Toplevel and destroys it directly. It does not compare
  that snapshot with a pre-battle view in the same Viewer.
- `replay/input_play.py:7294–7321` guards the hit. The secondary button
  (11417–11422) calls `open_saved_owner_items` directly; its entry checks
  wallet and reuse, not Training or motion (3355–3368). Retiring an old
  window on Training ON does not prevent reopening via that command. This
  is a static path to exercise, not a reported runtime reproduction.
- The initially disabled button was the **window opener**, now enabled for
  the explicit save. The saved Text lists worn names and backpack icons;
  it has Close, not a disabled per-row detail button. The current-owner
  selector requires another binding. Reuse the packaged UID lookups, not
  that owner or its native claims.

## Decision

Finish inspection of the **right saved row** before and after a change of
context. Let the player select an item and read its packaged description,
with the save and section still clear. Use the same guarded entry from
both controls. Do not spend a start on defeat symmetry: r1 required one
natural finish. Journey is a different outcome.

Browser replacement is not wholly untested. `_wallet_scenario` and
`test_wallet_replaces_the_hero_data_during_training` already drive the
Treeview, wallet callback, failure and return with local slots. They check
installed data and combat, not HUD-selected content. The two fixture owners
are equal; use slot and digest for identity and a separate discriminating
row control. Hide the generic preview the callback opens. `_hidden_run`
withdraws Tk, not every browser Toplevel: contain those and error dialogs
before running browser paths. No inference about historical desktop exposure.

Reuse that route and the victory driver instead of more isolated window
counts. No measured performance blocker or speedup; resolve text on selection,
not by scanning both tables for each of 134 rows on every open. See the
[revised plan](../AUTONOMOUS_RE_TASK_PLAN.md) for acceptance and boundaries.
