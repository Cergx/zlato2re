# Review RE-C613 r2 - interval review on acceptance

**Verdict: ACCEPT the r2 outcome and QUALIFY the cycle - the contradiction is
pinned first-class and the attribution is bounded from retained data, but the
port's load-time gate may still relocate the wrong reference at displayed
constitution 12. Decision: close RE-C613 PARTIAL at two starts (2780, 2781);
RE-C614 discriminates natively.**

## What is actually achieved

- The load path relocates gated clothing to the backpack in memory (worn
  order; `load_hero_wallet`/`load_hero_worn` delegate; the save file is never
  rewritten); the admitted control is unchanged at 10 worn / 124 backpack.
- Crafted frames at sheet dword 1 = 7/9 reproduce the retained native
  re-saves exactly (appended `[297, 381]` and `[]`); at dword 8 the port
  appends `[381]`.
- r2's two acceptance items are met at one start (2781): the relocation test
  names both sides at dword 8 (port `[381]`, retained native re-save `[297]`)
  so either value moving fails loudly, with no skip, xfail or loosened
  comparison; and the attribution is bounded from retained data - at the
  retained dword-8 save the port sees level 20 (`xp_to_level`), 10 worn
  records, displayed constitution 12 for both candidates, requirement words
  (297: 7, 381: 8) and offset `level//4 = 5`, hence its drop set `[381]`.
- Focused checks green: test_save_corpus 25 (both new assertions),
  test_hero_card OK, saved_gate 1 OK (26 s); validator 3847 files, 0 failures
  at the time.

## Independent check performed

I re-read the gate (`replay/hero_card.py:_clothing_requirement`,
`_displayed_con`, `_gated_worn_mods`), both fixtures and the two tests.
At displayed constitution 12 the two native sources genuinely disagree:
the `ac_con_remeasure` threshold point (sheet 8) records 297 worn / 381
dropped with resists 22/19/17 and dex 20, while the direct native re-save
`5516-slot16` (sheet dword 1 = 8, counts 9/125) has 297 appended to the
backpack and 381 worn at group 2 index 6. The three destination frames
together fit the swapped assignment (297 requiring 13, 381 requiring 12),
but that remains an attribution hypothesis from three points, not a
measured requirement. The 2781 bound is accurate: the frame files exist
and hash-match the fixture (the identification of the worn items on the
paper doll stays labelled visual), the re-save is a direct group read,
and the retained data cannot discriminate which experiment is wrong.
No further offline item genuinely binds this further: re-decoding the
retained saves re-checks staging inputs both sides already agree on,
and the frame's recorded numbers are already the ported rule's source.
The discriminating observation is a new native one.

One accounting defect is preserved honestly: the 2781 finish recorded
2780's report body once (wrong `--body` file). REPORTS keeps that original
verbatim with an explicit correction section carrying the correct 2781
report; both start/report markers are present and complete, so accounting
is intact and the archive below preserves the defect as recorded.

## Limits

- At displayed constitution 12 the port may relocate the wrong reference
  (381 instead of 297, or correctly, if the destination experiment's
  staging was flawed); the gate, template words and relocation are
  unchanged pending discrimination.
- The native re-saves are untracked under `runs/`; the trigger time of the
  relocation inside load is unknown; the `ac_con_remeasure` attribution
  is visual; the crafted frames are artificial copies.
- One-pass and sequential evaluation remain indistinguishable on this save.
- PORT_ONLY value-level hidden Tk on the port side; G3 remains PARTIAL.

## Next coherent outcome

RE-C614 (G3, baseline and review baseline 2781, N=4): one native load of the
crafted sheet-dword-8 save in the disposable runtime, observed both ways on
the SAME load - the sheet frame's numeric fingerprint (displayed
con/dex/int, resists, AC, LIFE, which distinguish 297's int+2 row from
381's dex+2 row and resist intrinsics) and a menu-save afterwards read back
by ordered groups - with dword 7/9 controls in the same session if the
route allows. That single-load pair discriminates attribution from
trigger-time/staging. Then the minimal gate correction if the native pair
so indicates (or the destination record marked superseded if it does not),
the relocation test re-pinned to the single native expectation, and the
saved_gate / hero_card consumers verified in the same acceptance pass.
Runtime scope is derived afresh from `AGENTS.md` and the live STATE mode at
`begin` (standing authorization; disposable runtime only), not inherited
from r2's offline-only session limit. Early review on acceptance.

## User assistance

None required. The deciding measurement runs under standing authorization
in the disposable runtime; it is a recorded boundary, not a request.
