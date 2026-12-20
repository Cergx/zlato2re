# RE-C598 · 2026-12-20 · close partial at ten starts

**The saved-inventory interaction works. The final contract is not met.**
STATE is at 2723. All [ten reports](archive/RE-C598/iteration-reports.md)
are completed, none unfinished: 2714–17, 2718–20, 2721–23. The pending
request calls r3 accepted, but [r3](archive/RE-C598/task-plan-r3.md)
requires more than a working list and green tests. This is a PORT_ONLY
shortfall, not a penalty for missing native parity. Close G3 work here;
no extension, renamed inventory cycle or approval request.

## What the player gets

In `--play rl_5 --save-file` with an admitted save, stop moving and leave
Training off. Map inventory (GPanel Object 1) and the saved-records button
open one READ_ONLY window. It separates worn gear from the backpack, uses
packaged names and backpack icons where available, and shows the clicked
text row's section, name, reference, amount and kind. It appends an icon
failure when present. Close or dismiss and reopen; starting Training retires
the window. The secondary button no longer bypasses the Training guard.
Preview wallet no longer opens the fitted L1_3 panel in movement mode.
See [2714](../evidence/rl5-saved-inventory-surface-20261220.json),
[2718](../evidence/rl5-saved-inventory-admission-detail-20261220.json) and
[2721](../evidence/rl5-saved-inventory-record-detail-20261220.json).
No live ownership, equip/use, ammunition sync, appearance selection, save
write, area restore or native tooltip claim.

## What the checks actually observe

- `replay/input_play.py:3360–3509` keys text tags by section and index,
  but the title shows the slot, not a digest. The detail has no displayed
  ordinal or packaged description. `tests/test_skirmish_viewer_path.py:8934–8993`
  selects line 2 from the **button** view and checks `worn:` and `reference=`,
  not exact values. It counts backpack lines and requires at least one named
  line, not all names. No cross-section, duplicate, late-row, text-source
  fault/recovery or ordered independent comparison in that proof.
- [2722](../evidence/rl5-browser-replacement-two-sizes-20261220.json)
  extends 2720 to both sizes. The registered browser commands load slot2;
  the secondary opener shows the slot suffix and **0/2 headings** (8662–8704).
  This distinguishes the 10/124 save, not the two row values. It is not a
  failed replace/retry with a selection held, a HUD selection round trip,
  or a second playable RL_5 save. The 2717 nine-worn control was synthetic.
- At 1280×720 and 1440×1040 the HUD tests exercise reuse, dismissal,
  Training refusal and reopening. The source control replaces the entire
  verdict with false (8780–8796), not a failing archive read. After
  [victory](../evidence/rl5-saved-inventory-after-victory-20261220.json)
  and [defeat](../evidence/rl5-saved-inventory-after-defeat-20261220.json)
  the view opens again. Victory uses the individual switches, counts one
  restore, checks an unmapped window, destroys it and completes a fresh
  order (2585–2692). It does not compare the selected contents before
  and after combat. These are withdrawn Tk commands, not physical input.

[2723 log](../runs/night-autonomy-20261220/2723-final-battery.log): eight
focused files OK, six live-desktop skips in viewer_input_consumer; validator
3,788 files, zero failures. Not `run_all.py`. The Viewer path file alone
took 519.160 s and training_walk 142.721 s. No speedup measured. Repeating
broad runs and splitting sizes, window counts and verification across starts
displaced the joined check identified [at r3](review-RE-C598-r3.md). Use
one route with exact consumer readings and focused adjacent checks in the
same milestone. If inventory is revisited, start with the missing description
and identity in that route, not another window count.

## Next decision

**RE-C599 r1/G2, N=3: select a speaker on the calculated Journey map before
committing to a walk.** Currently right-click rejects actors as non-exits;
left-click commits to approach. Current speaker rows, the selector and Go
already exist. Join those controls through Kotar's farewell, explicit travel
and the priest in one session. This is a new interaction in `--play l1_3`,
not transfer of the RL_5 wallet. The active wear profile remains unproved;
a directory match does not select it. No user help needed. Keep the fixed
09:24:17Z stop and offline restrictions. Parent: align the stale NEXT, note
the narrower 2718/2720–22 proofs without changing the reports, activate and
report C598 only after the required verification gates.
