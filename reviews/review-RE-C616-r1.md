# Review RE-C616 r1 - interval review at N=3 spent

**Verdict: ACCEPT 2787 and 2788; QUALIFY 2789. Revise the approach in
the same cycle (RE-C616 r2, N=3, review baseline 2789) instead of
closing. The r1 outcome is not complete: enumeration named two probe
candidates (class 3 dexterity, class 11 constitution), only class 11
was probed, and the static binding searched Server.dll only. The
plan's stop rule ("routines not identifiable AND enumeration names no
probe candidate") does not fire, because a named candidate remains.
Both remaining edges are bounded and discriminating, so they belong
in this cycle as r2, not in a fifth successive wear-gate cycle.**

## What is actually achieved

- Iteration 2787 (completed, commit 7819ad9e79): every `.itm` member
  of items.pak parsed through `load_item_stats` - 1848 templates,
  0 errors (`runs/re-2787/class_enumeration.json`). Among the
  worn-observed classes (3, 4, 5, 8, 9, 10, 11, 12, 14, 15, 16, 17)
  the >1 requirement stats are attention (negative, C614),
  constitution (11/12/14, all 40 items each) and dexterity (3: 26
  items, 4: 25 items). Classes 6/7/0-2 carry other requirements but
  never appear worn in the corpus.
- Iteration 2788 (completed, commit 1ca5079a6e): native load of a
  crafted sheet-constitution-1 save (`runs/re-2788-crafted-con1.sav`
  93b6b22f); sheet displayed constitution 3; menu-save RAW groups
  worn 7 / backpack 127 with 265 (header 11, constitution 9)
  relocated, 702 kept at displayed dexterity 20
  (`runs/re-2788-resave-con1.sav` 648421c9). Port:
  `hero_card._group_requirement` now covers headers 11/12/14 for
  constitution; fixture `class11_probe`; test pins [265, 297, 381]
  at sheet constitution 1. Reported green: test_save_corpus 25,
  saved_gate, test_hero_card 17.
- Iteration 2789 (completed, commit 35c653ed4c): static pass on
  srv_p3 anchored at the BT_HERO magic (VA 0x1408ffac, two code
  xrefs): FUN_14031b64 is the save writer (BT_HERO via
  FUN_1401e690/FUN_1401e340; the +0x109c worn container is
  serialized whole) and FUN_1403210c a slot loader (record
  deserializer FUN_140588c8). A seven-offset template signature
  census found 15+ sharing functions; neither path calls them; no
  requirement check was found in the writer's call graph. The
  wear-check routine itself was NOT identified; Client.dll was not
  searched. No product change.

## Independent check performed

I re-read all three evidence files, `hero_card._group_requirement`
and `_group_gated_worn_mods`, the enumeration table for classes
3/11/13, the `dword8_same_load_wear.json` fixture (dexterity_probe,
class11_probe) and the pinning test in `test_save_corpus.py`. Two
additional facts from my own reads:

- Header 13 is not a footnote: the enumeration table shows
  constitution >1 on all 40 header-13 templates (values 6-20,
  examples 328-336). Header 13 never appears worn in the corpus, so
  it fell outside the worn-observed intersection the 2787 report
  summarized - but as a clothing-family header with a full
  constitution requirement column, its ungated status in the port
  (`_group_requirement` covers 11/12/14 only) is an unmeasured
  correctness question of the same kind class 11 posed.
- Neither checked-in fixture save (rl5-viewer-slot1, ilon-turn)
  contains a class-3 or class-13 record worn or in the backpack
  (verified by parsing both through `load_hero_inventory`). The
  worn-observed class-3 placements live in the authoritative Saves
  corpus 2787 intersected; a class-3 probe base must be located
  there offline first. No class-13 placement is known anywhere.

## Qualifications

- 2789's writer/loader identification is high-confidence code-read;
  its consequence is only medium confidence, and the evidence file
  says so: "an inlined check inside the writer is not excluded."
  Serializing the current containers whole is consistent with the
  port's load-time relocation, but it is equally consistent with
  relocation at equip/sheet-recalc time. Trigger time is therefore
  still not bound by code; it is bounded, not decided.
- The seven-offset census sharing functions (15+) were enumerated
  but their callers were not examined. One of them may be the wear
  check called from neither the writer nor the loader (e.g. an
  equip path). Client.dll - where a UI-side sheet gate would live -
  was not searched at all. The static route is half-run, not closed.
- Class model confidence after 2788: constitution positive on
  11/12/14, dexterity positive on 4, attention negative. Class 3
  (dexterity 26/42) and header 13 (constitution 40/40) are
  enumerated, plausible, and unmeasured; the port gates neither.
  If either is gated natively, every low-stat save carrying one is
  mis-grouped by the port today.
- Fragmentation: C613-C616 have narrowed this one mechanism over
  four cycles. Closing C616 now would spawn a fifth; revising in
  place keeps one cycle, one reporter at the eventual close, and
  the remaining work named above.

## Next coherent outcome (r2, same cycle)

RE-C616 r2 (G3, baseline 2786, review baseline 2789, N=3, starts
2787-2789 preserved; first possible start 2790; review due after
2792 or earlier on acceptance):

1. **Complete the static binding.** (a) Server: examine the callers
   of 2789's seven-offset sharing functions for a
   requirement-vs-displayed-stat comparison feeding a group write
   or the sheet-effect gate (tail[10] + level//4). (b) Targeted
   Client.dll search (anchored, not broad) for the same templates'
   requirement reads. A recovered routine + call site decides
   trigger time and may supply the class/stat table; label
   code-read confidence separately from native-observed.
2. **Probe only what code leaves open.** Locate a class-3 worn
   placement in the authoritative Saves corpus (offline parse,
   read-only); probe class 3 (dexterity) and header 13
   (constitution) in one crafted native load if supported
   placements exist (header 13 only via a placement validated
   offline first - a corpus record or a reference placement the
   port rereads correctly; if none exists, record that blocker
   for header 13 alone). Sheet dexterity 0 / constitution 1 with
   702/265 controls, per the 2785/2788 precedents; menu-save RAW
   groups decide each class.
3. **Correct only what evidence indicates.** Extend
   `_group_requirement` to measured classes only (e.g. 3 ->
   dexterity, 13 -> constitution) if a probe or the code table
   gates them; leave ungated what is measured ungated; re-pin
   fixture/test and keep test_save_corpus / saved_gate /
   hero_card green in the same pass.

Stop rule for r2: if the completed static search identifies no
routine in either module and the probe locates no placement, record
the blockers verbatim and close the cycle at the r2 review with the
boundaries named - no live-memory escalation, no repeated UI hunt,
no fourth probe design. Early review on acceptance (both classes
measured or code-decided, consumers green).

## User assistance

None required. Nowhere does this cycle depend on the user.
UA-C023-ATTACH remains deferred and optional.
