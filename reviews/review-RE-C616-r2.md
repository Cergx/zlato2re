# Review RE-C616 r2 - interval review at acceptance (2790-2791; 2 of 3 starts used)

**Verdict: ACCEPT 2790 and 2791, with one qualification on 2791's
"equal to the native worn losses" wording. Revise the approach in
the same cycle (RE-C616 r3, N=3, review baseline 2791) instead of
closing. The r2 plan is complete on its own terms - the static route
was finished in both modules and recorded as a bounded negative,
both unmeasured classes were probed natively and the port corrected,
consumers green - but the class-3 probe exposed one observed
native/port worn-group discrepancy inside the same mechanism: the
worn ammo record 919 (header 10) followed its weapon to the
backpack natively while the port leaves it worn. That is a
consumer-visible mis-grouping on exactly the load class r2 probed,
its cause is unestablished, and one bounded discriminating pass can
decide it. Closing now would spawn a successor cycle for the same
wear-gate mechanism (the fragmentation the r1 review already
flagged at four cycles); revising in place keeps one cycle, one
reporter at the eventual close, and 5 starts of headroom.**

## What is actually achieved

- Iteration 2790 (completed, commit 8b753edf34): static completion
  in both modules. Server (srv_p3): across the seven template
  requirement offsets only FUN_14047784 (.inv generation parser) has
  a comparison-shaped multi-offset read; the worn-container +0x109c
  path FUN_1401ec40 is another hero save serializer ending in
  FUN_1401d84c. Client (cli_p): the seven-offset signature is shared
  by hundreds of copy/display functions (incl. the stat snapshot
  FUN_1201b034, so it does not discriminate); of the readers that
  CMP all seven fields, FUN_120661cc is an icon renderer and
  FUN_120ac164 has no wear-gate shape. No requirement-vs-displayed-
  stat comparator feeding a group write was identified; trigger time
  inside load stays a named boundary, per the r2 plan. No product
  change. `evidence/rl5-c616-static-completion-negative-20261221.json`
- Iteration 2791 (completed, commit c4bb934077): offline placement
  scan (authoritative Saves corpus == disposable base, ten saves,
  read-only) found worn class-3 record 713 in slots 3-6 and bag
  class-13 record 330 in slot2. Native load 1 (base slot4, sheet
  dexterity 0, displayed 1): menu-save RAW groups worn 0 / backpack
  25, with 713 (header 3, template dexterity 5) and worn ammo 919
  (header 10, no requirement block) in the backpack (resave
  bcefc9ed). Native load 2 (base slot2 with 330 moved worn, sheet
  constitution 1, displayed 5): worn 6 / backpack 80, with 330
  (header 13, constitution 9) and 380 (header 14, constitution 12)
  returned (resave 4c66ce2d). Port: `hero_card._group_requirement`
  now covers headers 11/12/13/14 -> constitution and 3/4 ->
  dexterity; fixture `class3_probe`/`class13_probe`; test pins.
  Reported green: test_save_corpus 25, saved_gate, test_hero_card
  17. `evidence/rl5-c616-class3-class13-group-gate-20261221.json`

## Independent check performed

I re-read both evidence files in full (including the long `fact`
strings), the r2 plan, REPORTS (2787-2791), workflow status, the
STATE records for 2790/2791 and NEXT, `hero_card._group_requirement`
and `_group_gated_worn_mods`, the `class3_probe`/`class13_probe`
fixture blocks and their test pins in `test_save_corpus.py`, and the
2787 enumeration table (`runs/re-2787/class_enumeration.json`) for
every remaining worn-observed class. Two findings from my own reads:

- **The 2791 equality claim is narrower than its wording.** The
  evidence says the port drop sets [713] and [330, 380] are "equal
  to the native worn-group losses (the native additionally moved
  the ammo 919, which the port leaves worn)". For class 13 that is
  exact (native worn losses are precisely 330 and 380). For class 3
  it is not: the native worn group went from [713, 919] to empty,
  so the native worn losses are [713, 919] while the port drops
  only [713]. The gated-requirement drops are equal; the total
  worn-group outcome is not. The port today mis-groups a worn
  header-10 ammo record on a low-dexterity class-3 load. This is
  the one open defect r3 exists to decide, and the 2791 wording
  should not be quoted without the parenthetical.
- **The remaining classes reduce offline to two decidable
  questions.** From the 2787 table (1848 templates, 0 errors):
  class 5 (33 items) and class 16 (98 items, 18 with a requirements
  block) exceed the sentinel only on attention; classes 8 (1 item),
  9 (3), 10 (3), 15 (100) and 17 (53) have no requirement block at
  all, so no requirement-vs-stat rule can gate them - yet 919
  (class 10) demonstrably moved. So after r2 the group packer is
  known to contain at least one non-requirement rule (whatever
  moved 919), and the only requirement-side question left among
  worn-observed classes is whether attention gates classes 5/16
  (attention is measured negative on class 12/297 at displayed 1).
  Probing each remaining class individually would spend the cycle
  confirming a table that already excludes con/dex candidates;
  probing the two real questions (the 919 dependency, and attention
  on 5/16 if a placement exists) is the bounded equivalent.

## Qualifications

- 2790 is a bounded negative, correctly labelled: high confidence
  that the check is not a plain seven-offset comparator in the
  analysed function set; it may read a single class-indexed field,
  be inlined, or live outside the signature. Trigger time (load
  path vs equip/save-pack path) remains undecided by code and
  unobserved in memory. r3 does not re-open the static hunt.
- Class 3 and header 13 each rest on one crafted artificial load
  (one exemplar record each). The exemplar pattern across
  11/12/13/14 -> constitution and 3/4 -> dexterity is now five
  headers measured, which is strong for the family claim, but no
  header has a second exemplar or a boundary pair (just-below /
  just-at requirement) except 297/381.
- The 919 cause is wholly open: weapon-dependency (ammo follows
  its unequipped weapon), an own rule for header 10, or a
  worn-group effect of the emptying group are all consistent with
  the single observation. The port's "unproven dependency, not
  gated" comment records this honestly; what it does not record is
  that the port's worn outcome differs from native on this load.
- Classes 0/1/2 (strength/dexterity) and 6/7 (wisdom/intellect/
  strength) carry >1 requirements but never appear worn in the
  ten-save corpus; they stay a named boundary, not silently
  ungated-by-proof.

## Next coherent outcome (r3, same cycle)

RE-C616 r3 (G3, baseline 2786, review baseline 2791, N=3, starts
2787-2791 preserved; first possible start 2792; review due after
2794 or earlier on acceptance; counted starts max 8 of hard 10):

1. **Decide the 919 dependency natively.** Offline first: mine the
   corpus and every retained resave (2783-2785, 2788, 2791) for
   worn header-10/ammo records, their accompanying weapons and
   stats, to find whether any retained load already discriminates
   (e.g. a weapon relocated while its ammo stayed worn, or ammo
   worn without its weapon). Then discriminating crafted loads on
   the demonstrated route, pre-registered before loading:
   (a) slot4 base with 713 placed in the backpack and 919 worn
   alone at sheet dexterity 0 - if 919 stays worn, it follows
   713's relocation event; if it still moves, header 10 has its
   own rule; (b) slot4 with sheet dexterity high enough to keep
   713 (displayed >= 5) - control that both stay worn. Menu-save
   RAW groups decide. If no supported discriminating placement
   exists, record the blocker and carry the boundary.
2. **Settle the attention question for 5/16 only if a placement
   exists.** Offline scan for a worn class-5 or class-16 record
   whose template attention requirement exceeds a craftable
   displayed attention; if one exists, one native load decides
   whether attention gates outside class 12. If none exists,
   record it - classes 5/16 then rest on the 297 inference, named.
3. **Correct only what the decisions indicate.** If 919 follows a
   gated weapon relocation, extend the port's group relocation so
   a header-10 record worn with a relocated weapon follows it (and
   check the class-4/702 case in retained resaves for the same
   dependency before generalising); if header 10 has its own rule,
   pin that rule as measured. Re-pin fixture/test to the native
   worn-group outcomes (total losses, not only gated drops) and
   keep test_save_corpus / saved_gate / test_hero_card green in
   the same pass. If the dependency is disproven and the port
   already matches native totals, record the agreement.

Stop rule for r3: if the offline scan finds no discriminating
placement for 919 and no attention placement for 5/16, record both
blockers verbatim and close the cycle at the r3 review with G3
PARTIAL and the boundaries named - no live-memory escalation, no
repeated UI hunt, no per-class probing of 8/9/15/17 (the table
excludes requirement candidates there; only a non-requirement rule
like 919's could move them, and 919 is the probe for that family).

## User assistance

None required. Nowhere does this cycle depend on the user.
UA-C023-ATTACH remains deferred and optional.
