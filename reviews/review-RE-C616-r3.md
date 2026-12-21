# Review RE-C616 r3 - interval review at acceptance (2792-2794; 3 of 3 starts used)

**Verdict: ACCEPT 2792, 2793 and 2794. Revise the approach in the
same cycle (RE-C616 r4, N=2, review baseline 2794) instead of
closing. The r3 plan is complete on its own terms - both of its
questions are decided by pre-registered native loads and the port
matches the native worn totals on every load r3 ran - but the
2793 attention load exposed one more observed native/port
worn-group discrepancy inside the same mechanism the cycle owns:
the worn companion 918 (header 8, no requirement block) followed
class-5 742 to the backpack natively while the port drops only
[742]. That is a consumer-visible mis-grouping on exactly the
load class r3 probed, its cause is unestablished, and one bounded
discriminating pass on the demonstrated route can decide it
inside the two starts the hard maximum leaves. Closing now would
spawn a successor cycle for the same wear-gate mechanism - the
fragmentation the r2 review already flagged, and the very reason
r2 revised in place for the 919 edge; r4 is that same decision
for the 918 edge. After r4 the cycle is at the hard maximum and
closes honestly whatever r4 decides.**

## What is actually achieved

- Iteration 2792 (completed, commit 953ff91ed5): read-only offline
  scan of the ten Saves and eleven retained resaves. Worn
  header-10 ammo (10, 919) occurs only in slots 4/5 beside worn
  (3, 713); no retained resave carries worn ammo. Class-5 742
  (attention requirement 10) is worn in slots 2/3/6; class-16
  155's attention word is the sentinel 1, so no class-16
  attention candidate exists in the worn corpus. Three crafted
  loads pre-registered with per-hypothesis RAW group expectations
  before any native run. No native load, no port change.
  `evidence/rl5-c616-r3-offline-scan-preregistration-20261221.json`
- Iteration 2793 (completed, commit 6033122e54): the three
  pre-registered loads, read back from menu-saves as RAW ordered
  groups with world clocks verified. (c) base slot2, sheet
  attention 0: 742 (header 5, attention 10) returned at displayed
  attention 1 while con/dex stayed above their requirements, and
  its worn companion 918 (header 8, no requirement block)
  followed (resave-c 472071b1). (b) control slot5, sheet dexterity
  20: 713 and 919 stay worn (8193f448). (a) slot4 with 713 already
  in the backpack, 919 worn, sheet dexterity 0: 919 stays worn
  (717474b1). So header 10 has no own rule at displayed dexterity
  1 and the ammo follows the header-3 weapon's relocation event.
  Port: `_group_requirement` adds header 5 -> attention;
  `_group_gated_worn_mods` moves worn header-10 records on a
  header-3 relocation, scope header 3 only. Fixture
  `ammo_and_attention_probes`; reported green: test_save_corpus
  25, saved_gate exclusion, test_hero_card 17.
  `evidence/rl5-c616-ammo-follow-and-class5-attention-20261221.json`
- Iteration 2794 (completed, commit 2c171eb60d): pre-registered
  multi-ammo load on a slot1-derived save (919/920/921 moved
  worn, sheet dexterity 0). Resave 0379251d (world clock verified):
  702 in the backpack, 919/920/921 all still worn. A header-4
  relocation does not move worn ammo, unlike the header-3
  relocation in 2791, so the port's header-3 scope matches the
  native totals and no generalisation is supported. No port
  change; test_save_corpus 25 re-run green.
  `evidence/rl5-c616-header4-ammo-negative-20261221.json`

## Independent check performed

I re-read the three evidence files (fact and limits), the r3 plan,
REPORTS (2787-2794), workflow status, the STATE records for
2792-2794 and NEXT, `hero_card._group_requirement` /
`_group_gated_worn_mods`, the `ammo_and_attention_probes` fixture
block and its test pins in `test_save_corpus.py`. Two findings
from my own reads:

- **2793's class-5 result is exact, its companion follow is a
  remaining total mismatch.** On probe (c) the native worn group
  went from [249, 215, 6, 155, 742, 918, 380] to
  [249, 215, 6, 155, 380]: native worn losses [742, 918]. The
  port drops [742] only - `_group_requirement(918)` is None
  (header 8 unmapped) and the implemented follow fires only for
  worn header-10 records on a header-3 relocation. The test pins
  the native candidate groups and the synthetic header-3 follow,
  but no assertion equates the port's total drop set with the
  native total on probe (c), so the mismatch is silent. The
  fixture conclusion records it honestly ("the same follow
  family, unmeasured for header 5"); 2793's limits say the same.
  This is structurally identical to the 919 residue that
  justified r3 at the r2 review.
- **The follow is pairing-scoped, not general.** Measured events:
  header-3 relocation -> worn header-10 ammo follows (2791);
  header-5 relocation -> worn header-8 companion follows (2793c);
  header-4 relocation -> worn header-10 ammo does not follow
  (2794). A general "companions follow any gated record" rule is
  already refuted by 2794, and a general own-rule for header 10
  is refuted by 2793(a). What remains undecided is only whether
  918's follow is event-bound like 919's (pre-bagged 742 leaves
  918 worn) or an own header-8 rule at displayed attention 1 -
  one discriminating load, on the slot2 placement route already
  demonstrated for moving 330 worn (2791) and pre-bagging 713
  (2793a).

## Qualifications

- 2792 is a scan, correctly labelled: whole-corpus facts from one
  parser, no native observation. Its class-16 negative is a
  corpus fact (the only worn class-16 exemplar, 155, carries the
  sentinel attention word); class-16 templates with attention
  above the sentinel exist (98-item class, 2787 enumeration) but
  none is worn in the corpus, so class 16 rests on the class-5
  measurement plus that boundary, named.
- 2793's ammo-follow mechanism is medium confidence by its own
  labelling: one positive event (2791), one negative (a), one
  control (b), and the ammo-to-weapon association is read from
  no binding field. 2794 strengthens the header-3 scope with a
  direct negative on header 4; it does not identify the binding.
- 2794 rests on one header-4 weapon and one crafted ammo set.
  High confidence for that case; the port correctly claims no
  more.
- Trigger time inside load remains a named boundary: no
  requirement-vs-displayed-stat comparator was identified in
  either module (2790) and no in-memory group membership between
  load and save is observable on the resave route. r4 does not
  re-open the static hunt or the UI hunt.
- Classes 9/15/17 (and header 8 beyond the single 918 exemplar)
  carry no requirement block and remain unmeasured as families;
  only a non-requirement rule like the two measured follows
  could move them, and r4 probes the one measured instance
  (918), not each class. The class model stays exemplar-based:
  code for the packer was not recovered in any revision.

## Next coherent outcome (r4, same cycle, final interval)

RE-C616 r4 (G3, baseline 2786, review baseline 2794, N=2 - the
two starts the hard maximum of 10 leaves after 8 consumed; first
possible start 2795; review due after 2796 or earlier on
acceptance/blocker; counted starts max 10 of hard 10):

1. **Decide the 918 dependency natively.** Offline first: scan
   the corpus and retained resaves (including 2793's) for any
   already-discriminating worn-918 case. Then pre-register and
   run the discriminating crafted loads on the demonstrated
   slot2 route: (a) base slot2 with 742 placed in the backpack
   and 918 worn, sheet attention 0 (displayed 1, con/dex above
   their requirements as in 2793c) - 918 stays worn => the
   follow is bound to 742's relocation event; 918 still moves
   => header 8 has its own rule at these stats, whose stat
   this interval does not decide; (b) control with 742 and 918
   both worn at sheet attention high enough to keep 742
   (displayed >= 10) - both stay worn. Menu-save RAW groups
   decide, world clock verified (second confirmation click
   per the 2793 method note). Pre-registration and loads may
   share one start (the 2794 pattern). If no supported
   placement for 918 worn without worn 742 exists, record that
   blocker verbatim for this leg and carry the boundary.
2. **Correct only what the decision indicates.** If 918 follows
   742's relocation event, extend `_group_gated_worn_mods` so a
   worn header-8 record follows a relocated header-5 record -
   scope the measured pair only (header 8 on header 5),
   mirroring the header-10-on-header-3 scope; no general
   companion rule (2794 refutes it for header 4). Re-pin
   fixture/test to native total worn-group losses on probe
   (c) ([742, 918]) and the new loads, and keep test_save_corpus
   / saved_gate / test_hero_card green in the same pass. If
   918 moves on its own, make no port change: record the
   deciding observation and carry the mismatch as a named
   boundary with its stat undecided.

Stop rule for r4: at most two starts, then mandatory close at
the r4 review (hard maximum reached) with G3 PARTIAL and the
remaining boundaries named - trigger time, classes 9/15/17 and
header-8 beyond 918, the unread companion binding, and the
exemplar-based class model. No live-memory escalation, no
re-opened static search, no per-class probing beyond 918, no
third start under any outcome.

## User assistance

None required. Nowhere does this cycle depend on the user.
UA-C023-ATTACH remains deferred and optional.
