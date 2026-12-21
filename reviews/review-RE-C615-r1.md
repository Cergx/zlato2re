# Review RE-C615 r1 - interval review on acceptance

**Verdict: ACCEPT the r1 outcome and QUALIFY the cycle - close RE-C615
PARTIAL at two starts (2785-2786). The group check's scope is measured
for the worn set (a per-item explicit requirement with a class-bound
stat) and the port carries it; the trigger-time question is closed as a
boundary by the plan's own stop rule. The bounded successor RE-C616
binds both wear checks to their native code and completes the class
scope offline-first, instead of extending this cycle into a third
successive micro-probe round.**

## What is actually achieved

- Iteration 2785 (completed, commit 84d36e0e5a): offline enumeration of
  the worn set's template requirements found one meaningful
  non-constitution requirement - weapon 702 needs dexterity 13 (265
  constitution 9; 297 attention 10 + constitution 13; 381 constitution
  12; other stats are the 1 sentinel). One native load of a dword-9
  save with sheet dexterity 0 (displayed 2, constitution 13, AC 6,
  LIFE 71) and a menu-save read back as RAW ordered groups put 702 in
  the backpack (8/126, resave-dex0.sav 71638c72) while 297/381/265
  stayed worn. The group check is therefore a per-item explicit
  requirement with a class-bound stat - clothing constitution,
  header-4 weapon dexterity - not all-stats (attention 10 was ignored
  at displayed 1 in C614) and not constitution-only (C614's model).
  Port: `hero_card._group_requirement` / `_displayed_stat` generalised
  from `_displayed_con`, `_group_gated_worn_mods` extended; the
  structural wallet/worn split test now reads raw groups so the gate
  cannot hide it. Reported green: test_save_corpus 25 OK, saved_gate
  exclusion OK, test_hero_card 17 OK.
- Iteration 2786 (completed, commit 1a2aa560b2): one bounded native
  session at sheet dword 8 probed every reachable panel with frame
  evidence - sheet (held I or HUD bag 24,608), spellbook (906,742),
  ESC menu (41,742), close buttons. The sheet's item strip has scroll
  handles but no group separation and no tooltip names a group; no
  backpack view exists among the probed panels. Per the plan's stop
  rule the trigger-time question is closed as a boundary in this
  cycle, with no escalation to live-memory hunting; no port change.
  Operational residue (leftover owned processes terminated by verified
  path, stuck dxwnd copy restored from base) is recorded in the
  evidence file.

The r1 acceptance is met at 2 of 3 starts: both planned items are
addressed (scope measured with the conditional port correction;
trigger time bounded out by its own stop rule), and the 2787
contingency start is not needed. Early review on acceptance is correct
and is not a rename to escape N - the cycle closes honestly.

## Independent check performed

I re-read both evidence files, the fixture's dexterity_probe section,
the 2785 diff (`_group_requirement`, `_displayed_stat`,
`_group_gated_worn_mods`, the raw-groups test change), and
`save_reader._relocate_wear_gate`. The fixture pins the same native
readout independently of the port (candidate groups 297/381/265 worn,
702 backpack at displayed dexterity 2 / constitution 13), and the
relocation test asserts `sorted(_group_gated_worn_mods(worn,
stats_dex)) == [702]` from the fixture's recorded groups, so the port
rule is pinned to the native file outcome, not to itself. The 2786
negative is a bounded session negative (high confidence that no
backpack view was reached among probed panels; not proof none exists),
and it is labelled as such.

## Limits

- Class model confidence is medium: clothing (constitution) positive,
  attention negative, one header-4 weapon (dexterity) positive. Other
  item classes and a weapon's strength requirement are unmeasured; the
  port gates only the measured classes and leaves the rest ungated.
- Trigger time: whether 297 is in the in-memory worn group between
  load and save stays unobserved - the native UI offers no readable
  backpack membership. The port relocates in memory at load, matching
  both measured end readouts (sheet totals and written groups).
- Crafted sheet values are artificial, not admitted game states.
  PORT_ONLY value-level hidden Tk on the port side.
- Three successive cycles (C613-C615) have narrowed this one
  mechanism; that fragmentation is the reason the successor changes
  evidence type (native code) rather than adding a fourth probe round
  on crafted saves.
- G3 remains PARTIAL.

## Next coherent outcome

RE-C616 (G3, baseline and review baseline 2786, N=3 - shorter interval
for the concrete risk that the native routines may not be statically
identifiable): bind both wear checks to their native code and complete
the class scope offline-first - (a) enumerate every wearable template
class and its >1 requirement stats from the item-stats population, so
any class-bound stat beyond clothing/constitution and header-4
weapon/dexterity is named before any probe is designed; (b) locate
the native routines behind the sheet-effect gate and the group
packer on the supported static route and read their call sites, which
decides load-time vs save-pack timing without UI archaeology; (c)
probe an enumerated unmeasured class natively only if (a) finds one
with a distinct >1 requirement and a supported crafted-save placement
exists; (d) correct the port only if the code or a probe contradicts
it, with test_save_corpus / saved_gate / hero_card consumers verified
in the same pass. Stop rule: if the routines are not identifiable and
no enumerated class needs a probe, record the blocker verbatim and
close as a boundary - do not repeat the UI membership hunt or escalate
to live-memory structure hunting. Early review on acceptance.

## User assistance

None required. Nowhere does this cycle depend on the user.
UA-C023-ATTACH remains deferred and optional.
