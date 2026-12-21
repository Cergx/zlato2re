# Review RE-C614 r1 - interval review on acceptance

**Verdict: ACCEPT the r1 outcome and QUALIFY the cycle - close RE-C614
PARTIAL at three starts (2782-2784). The same-load native discrimination
decided 297 vs 381, the port's group relocation now follows the measured
native rule, and the consumers are verified. Two recorded boundaries
remain for RE-C615: the exact trigger time of each check inside load, and
whether the group check tests template requirement stats other than
constitution.**

## What is actually achieved

- Iteration 2782 (research-only, commit 6d86a9b75): the then-current
  offline session instruction blocked the native route; per the plan's
  pivot rule the blocker was recorded, crafted dword 7/8/9 saves were
  staged under `runs/re-2782/`, and both hypotheses were pre-registered
  at dword 8. No gate change. That expired session limit did not carry
  into 2783/2784, which ran under standing authorization.
- Iteration 2783 (commit a66b43f81a): one native load at sheet dword 8
  (displayed constitution 12) and one at dword 9 (13), each read both
  ways - sheet numeric fingerprint and menu-save read back as RAW
  ordered groups. The frames are pixel-identical to the retained
  `ac_con_remeasure` con8/con9 frames (3c13d23a / f84d8753). The written
  saves show two different native checks on the same load: sheet effects
  keep an item iff displayed constitution >= tail[10] + level//4
  (297 kept, 381 dropped at displayed 12), while the group packer keeps
  it iff displayed constitution >= the explicit template requirement
  (297: 13 -> backpack, 381: 12 -> worn; 9/125). The plan's disagreement
  rule was followed: the port was corrected to the file outcome -
  `hero_card._group_gated_worn_mods` now drives
  `save_reader._relocate_wear_gate`; the sheet-effect gate is unchanged;
  the saved owner view label now reads "effect rows excluded at load";
  `ac_con`'s worn_297/worn_381 labels were corrected in place as effect
  inferences. The retained 5516 destination record stands as the group
  truth, reproduced twice.
- Iteration 2784 (commit 2cf1fafe7d): the dword-7 control completes the
  triple on both readouts (sheet con 11 / dex 20 / int 9; resave both
  relocated, 8/126), and the attention probe (displayed attention 1,
  below 297's attention requirement 10, constitution 13) relocated
  nothing - the group check did not act on attention in that measured
  case. The fixture (`tests/fixtures/dword8_same_load_wear.json`) was
  extended with dword7 and attention_probe, and the relocation test
  pins both.
- Checks reported green: test_save_corpus 25 OK (floor raised to 25),
  saved_gate exclusion 1 OK, test_hero_card 17 OK, test_effect_rows,
  test_wear_resource_contract, test_training_tryon OK; validator 3850
  files, 0 failures. Two red tests in `test_save_editor.py`
  (test_sheet_energy_and_worn_controls,
  test_slot1_injured_pair_only_worn_amounts_differ) fail identically
  with the pre-C614 relocation logic monkeypatched back - verified
  unrelated to this cycle, and recorded as such rather than fixed here.

The r1 acceptance is met: native discrimination done, port corrected to
the measured file outcome, relocation test re-pinned with no named
contradiction branch, consumers verified. The fourth start (2785) was a
contingency and is not needed; early review on acceptance is correct.

## Independent check performed

I re-read both evidence files, the fixture, the two gates
(`hero_card._gated_worn_mods` / `_group_gated_worn_mods`,
`save_reader._relocate_wear_gate`), the relocation test's same-load and
attention-probe pins, and the 2783 session notes. The two rules fit all
three native loads (7/8/9) on both readouts exactly, and the frame
hashes independently tie this session to the retained ac_con frames.
I also read the captured dword-8 sheet frame itself: it shows stats and
the paper doll but no backpack list, so backpack membership immediately
after load is not readable from that screen - the trigger-time question
cannot be settled by re-reading retained frames, and a live in-memory
owner-group read would need located/validated live structures that do
not exist in the current harness. That is why trigger time goes to the
successor as a scoped question with a stop rule (native inventory UI
membership, differential across loads whose file membership differs),
not as a promise.

## Limits

- Trigger time: at dword 8 the sheet applies 297's effect row while the
  same load's written save holds 297 in the backpack. Whether the group
  relocation happens at load or only when the save is packed is
  unestablished; the port relocates in memory at load, which matches
  both measured end readouts (sheet totals and written groups) but is
  not proven for in-memory membership between load and save.
- Other requirement stats: only constitution has positive group-side
  observations (297/381 across 7/8/9), plus one negative attention
  probe. Whether the group check also tests strength, dexterity,
  wisdom, intellect or luck requirements is unmeasured; the port's
  group gate is constitution-only on that evidence.
- Only refs 297/381 have group-side native observations; the
  generalization to other clothing rests on the template requirement
  reading. The dword-8 weight over capacity (48.2/46.2) remains an
  unproven correlation, not a cause.
- Crafted sheet values are artificial, not admitted game states.
  PORT_ONLY value-level hidden Tk on the port side.
- G3 remains PARTIAL.

## Next coherent outcome

RE-C615 (G3, baseline and review baseline 2784, N=3): settle the group
check's scope and timing under standing native authorization in the
disposable runtime - (a) other-stat probes on the demonstrated
2784 route (crafted dword-9 saves with each other template requirement
stat of 297/381 zeroed, menu-save RAW group readback); (b) one
trigger-time session: native inventory/backpack membership right after
load, before any save, differential between loads whose written-save
membership differs (dword 8 vs 9), with an explicit stop rule - if
membership is not readable after that session, record the blocker and
close the question as a boundary rather than escalating to live-memory
structure hunting inside this cycle; (c) port correction only if an
observation indicates one (multi-stat gate or save-time relocation),
with the relocation test and saved_gate/hero_card consumers re-verified
in the same acceptance pass. Early review on acceptance.

## User assistance

None required. Nowhere does this cycle depend on the user.
UA-C023-ATTACH remains deferred and optional.
