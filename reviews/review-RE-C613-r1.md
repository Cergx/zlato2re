# Review RE-C613 r1 - interval review on material invalidation

**Verdict: QUALIFY - the in-memory relocation is observed, but the plan's native
acceptance holds for 2 of its 3 pinned frames and the dword-8 contradiction is
unresolved. Decision: revise the approach within RE-C613 (r2, N=3, review
baseline 2780); no gate change.**

## What is actually achieved

- `load_hero_inventory` applies the load-time constitution gate in memory:
  failing clothing leaves the worn group and is appended to the backpack group
  in worn order; `load_hero_wallet`/`load_hero_worn` delegate to it, so every
  consumer reads the relocated state, and the save file is never rewritten.
- Admitted control: unchanged 10 worn / 124 backpack.
- Crafted frames at sheet dword 1 = 7/8/9: worn/backpack 8/126, 9/125, 10/124
  with appended `[297,381]`, `[381]`, `[]`.
- Focused checks are green: test_save_corpus 24, saved_gate 1, saved_sheet 1,
  worn_effect_detail 1, pair_swap 1, transfer_persists 1, test_hero_card 17,
  test_effect_rows 35, test_combat_sim 136.

## The unresolved contradiction (checked against the fixtures)

- `tests/fixtures/slot1_equipment_destination.json` (a direct group read of the
  native re-saves): dword 8 / constitution 12 appends `[297]`; 381 stays worn
  at group 2 index 6.
- `tests/fixtures/ac_con_remeasure.json` (a visual paper-doll frame set):
  sheet_con 8 / displayed con 12 has `worn_297: true`, `worn_381: false`.
- The port follows the frame set: at dword 8 it appends `[381]`.
- Taken together the three destination frames fit 297 requiring 13 and 381
  requiring 12 exactly (11 drops both, 12 drops only 297, 13 drops none) - the
  swap of the current template words. That is an attribution hypothesis from
  three points, not a measured requirement.

## Independent check performed

I compared the destination fixture's ordered rows and `appended_refs` with the
`ac_con_remeasure` threshold points and `worn_gating_rule` text. The
contradiction is real at displayed con 12 and both sides are native
observations. The destination side is a direct save read (no icon
identification); the frame side identifies the worn items visually. The r1
evidence's claim is accurate and does not overstate: "PROVEN at the ported
load path on the crafted frames; the native acceptance matches 2 of 3".

## Limits

- Resolving dword 8 needs a new native measurement (another load/save frame or
  a template-word read); this offline cycle cannot run one.
- The native re-saves are untracked under `runs/`; the trigger time inside load
  is unknown; the crafted copy is artificial.
- One-pass and sequential evaluation are indistinguishable on this save, so the
  order remains undecided by the data.

## Next coherent outcome

r2 pins the contradiction as a first-class fixture-backed test (both values
named at dword 8) and bounds the attribution from retained data only - the
dword-8 save's level, worn set and displayed con, the retained frame artifacts
and the template words - recording either a proved misattribution or the honest
bound that retained data cannot discriminate and the exact new measurement
that would decide. The gate, the template words and the relocation stay
unchanged; the port's own output is never re-pinned as native.

## User assistance

None required. The remaining decision needs a new native measurement, which is
a recorded boundary, not a request.
