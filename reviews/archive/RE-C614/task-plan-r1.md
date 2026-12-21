<!-- re-plan {"cycle_id":"RE-C614","revision":1,"status":"active","type":"native discriminating measurement + load-time wear-gate correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2781,"review_baseline":2781,"N":4,"latest_review":"reviews/review-RE-C613-r2.md","cycle_hard_max":10,"next_iteration":2782,"review_by_iteration":2785,"review_by_exclusive":true,"review_due_after_iteration":2784,"operator_loop_command_required":true,"authorized_game_sessions":4,"planned_game_sessions":2,"game_sessions_max":4,"game_launch_allowed":true,"game_launches_max":12} -->
# RE-C614 r1/G3 - One native load at displayed constitution 12 decides 297 vs 381

[Review r2](reviews/review-RE-C613-r2.md) · [C613 closure](reviews/archive/RE-C613/closure.json) · [C613 r2 plan](reviews/archive/RE-C613/task-plan-r2.md) · [C613 reports](reviews/archive/RE-C613/iteration-reports.md)

**RE-C613 closed PARTIAL at two starts (2780, 2781).** The load path relocates
gated clothing to the backpack in memory (worn order, wallet/worn delegate,
file untouched; admitted control 10 worn / 124 backpack) and crafted frames
at sheet dword 1 = 7/9 match the retained native re-saves (`[297, 381]`,
`[]`). At dword 8 the port appends 381 while the retained native re-save
appended 297, and the `ac_con_remeasure` frame set - the ported rule's
source - says the opposite of that save at the same displayed constitution
12. r2 pinned both sides in the tests and bounded the attribution: the
retained data cannot discriminate which experiment is wrong. At displayed
12 the port may relocate the wrong reference. That is the defect this
cycle decides and, if needed, fixes.

## The contradiction

| observation | input | 297 | 381 |
| --- | --- | --- | --- |
| native re-save (direct group read) | sheet dword 8, displayed con 12 | backpack | worn |
| native frame (visual paper doll) | sheet 8, displayed con 12 | worn | dropped |
| port `_gated_worn_mods` (words 297:7, 381:8, offset 5) | displayed con 12 | kept | dropped |

The three destination frames together fit 297 requiring 13 and 381
requiring 12 exactly (11: both drop; 12: only 297 drops; 13: none) - the
swapped assignment. That stays a hypothesis from three points until a
native measurement decides it. Alternative explanations the same-load
observation separates: the destination experiment's staging/trigger, or a
native-internal trigger time (relocation evaluated at a moment when the
displayed constitution differs from the sheet frame's).

## Outcome

One coherent pass - native discrimination, minimal correction, consumer
acceptance:

- **One native load, both observations on the same load.** Stage the
  crafted sheet-dword-1 = 8 save (the admitted slot1 fixture via
  `NativeSave.set_sheet_dword(1, 8)`, staged under `runs/<id>/` into the
  disposable runtime), load it natively, then (a) open the sheet and
  record the numeric fingerprint - displayed con/dex/int, resists, AC,
  LIFE - which distinguishes 297's int+2 row (effect 9) from 381's dex+2
  row (effect 10) and resist intrinsics, not only the paper doll; and
  (b) menu-save without reloading and read the re-saved file back by
  ordered groups (kind, reference, amount): appended refs and worn set.
  Dword 7/9 controls in the same session if the route allows.
- **Decide, then correct minimally.** If both observations agree the port
  is wrong, fix the gate at its source (requirement-word assignment,
  effect/stat mapping, or offset - whichever the pair plus the retained
  7/9 points actually implicate; the 380/371 level points must still fit).
  If both agree the port is right, record the retained destination
  observation as superseded by this same-load measurement and leave the
  gate unchanged. If the two observations on the same load disagree,
  that itself decides trigger-time: record the fingerprint and the file
  split, and correct the port to the file outcome the native save
  produces (the load path's consumer-visible result), bounding the
  frame-side difference explicitly.
- **Tests re-pinned to the single native expectation.** The relocation
  test's dword-8 branch becomes the measured native value (no named
  contradiction branch remains); the bound test is retired or rewritten
  to the deciding observation. Port output is never re-pinned as native
  without the native record beside it.
- **Consumers verified in the same pass.** The saved view's gated test
  and the sheet/totals/priority assertions stay green on the corrected
  (or confirmed) gate; test_hero_card and test_effect_rows run if the
  gate reader or effect mapping changes.

## Work

1. Re-read the r2 review, both fixtures (`ac_con_remeasure.json`,
   `slot1_equipment_destination.json`), `_gated_worn_mods` and the two
   tests. Recheck STATE mode, STOP, owner and workflow status at `begin`;
   stage the dword-8 save (and 7/9 controls) under `runs/<id>/`.
2. Native same-load discrimination in the disposable runtime: sheet-frame
   numeric fingerprint first, then menu-save and direct ordered group
   read of the re-saved file. Record numbers and hashes, not only the
   visual doll. Clean up owned processes; keep artifacts under
   `runs/<id>/`.
3. Apply the minimal correction the observation indicates (or record the
   confirmed gate / superseded destination record), and re-pin the tests
   to the single native expectation with the deciding record cited.
4. Run the focused checks (below) and record in evidence which native
   observation decided, what changed in the port (or that nothing did),
   and the remaining limits.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if the gate
reader or effect mapping changes.

Native observations are from the disposable runtime on a crafted copy;
the crafted sheet is artificial, not an admitted game state. The frame
fingerprint is numeric; any purely visual identification stays labelled
visual. PORT_ONLY hidden-Tk sampling on the port side. G3 remains PARTIAL
until the corrected relocation matches the deciding native record and the
consumers stay green.

Withdraw root and children before updates. Runtime mutations only under
`runtime/disposable/work`; staged saves and run artifacts only under
`runs/<id>/`. Verify focus on the disposable game window before any input;
never input to another window. No authoritative or legacy writes, no
visible-window work outside the disposable game, no legacy access, no
push, no game data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE mode
at `begin` (standing authorization), not inherited from RE-C613 r2's
offline-only session limit; the game-session counts above are a work
estimate, not the authorization. If the live mode at `begin` forbids the
native route, record the blocker and pivot to the useful offline residue
rather than launching anyway. Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2781**; review baseline **2781** (the factual STATE
high-water). Zero starts consumed in this cycle; hard maximum 10.
N = **4** - a shorter interval for this concrete risk: one start for the
native discrimination, one for the correction, one for consumer
acceptance, and one contingency for a failed native staging route.
First possible start **2782**; review due when the fourth start above 2781
is consumed (2785) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
