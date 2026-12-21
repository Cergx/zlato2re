# Review RE-C616 r4 - interval review at acceptance; cycle closure (2795; 9 of 10 starts used)

**Verdict: ACCEPT 2795 and the r4 outcome. Close RE-C616 PARTIAL
at nine of the hard maximum ten starts; select RE-C617 (G3) for
the trigger-time discrimination below. r4's single question is
decided: worn companion 918 (header 8) follows class-5 742's
relocation event - it is not an own header-8 rule - and the port
now carries exactly that measured pair. The cycle's port matches
native TOTAL worn losses on every measured load (dword 7/8/9
triple, header-4 dexterity, header-11/13 constitution, header-3
dexterity with its header-10 ammo follow, class-5 attention with
its header-8 companion follow, and the header-4 ammo negative).
The second r4 start (2796) is deliberately unspent: acceptance
was met in one start and the r4 plan required this review to
close the cycle, so spending it would manufacture work. G3 stays
PARTIAL: what remains is the timing of the relocation inside
load (named boundary through four revisions), the exemplar-based
class model (packer code not recovered), and classes 9/15/17
plus header 8 beyond 918 unmeasured.**

## What is actually achieved (r4 interval)

- Iteration 2795 (completed, commit 43fb6f5243): the two
  pre-registered native loads on the demonstrated slot2 route,
  RAW groups from menu-saves with world clocks verified.
  (a) 742 moved to the backpack, 918 worn, sheet attention 0:
  resave worn 6 [249, 215, 6, 155, 918, 380] / backpack 80
  (runs/re-2795-resave-a.sav 649b9a1f, clock 11:59 29.09.1124) -
  918 STAYS worn. (b) control at sheet attention 20: 742 and 918
  both worn (2045f721). Port: `_group_gated_worn_mods` also moves
  worn header-8 records when a header-5 record is relocated -
  the measured pair only (2794 refuted a general companion
  rule). Fixture d_918_event / e_control; test pins the pair at
  low and high attention (test_save_corpus 25 OK, saved_gate OK,
  test_hero_card 17 OK as reported).
  `evidence/rl5-c616-918-event-bound-20261221.json`

## Independent check performed

I re-read the 2795 evidence file, the r4 plan, REPORTS
(2787-2795), workflow status, the STATE records for 2792-2795
and NEXT, and `hero_card._group_requirement` /
`_group_gated_worn_mods` plus the 918 pins in
`test_save_corpus.py`. Two findings from my own reads:

- **The port now equals native totals on the class-5 load.**
  `_group_gated_worn_mods` drops 742 by its own attention rule
  (header 5 -> attention, requirement 10 > displayed 1) and then
  adds worn header-8 records via the header-5 branch - drop set
  [742, 918], matching the native worn losses on 2793c. The
  scope is the measured pair: the header-10 follow fires only
  on a header-3 relocation (2794's header-4 negative is
  preserved) and the header-8 follow only on header 5. No
  general companion rule is implemented, correctly.
- **Event-binding is decided, the pairing mechanism is not.**
  2795(a) is the discriminating negative (918 worn alone stays
  worn at displayed attention 1) and (b) keeps both at high
  attention; with 2793c's positive, the event-bound reading is
  high confidence for these loads. But no save field binding
  918 to 742 was read - the association is inferred from the
  co-relocation pattern, exactly as the evidence record labels
  it. Confidence attaches to the outcome on these loads, not
  to a recovered mechanism.

## Qualifications

- 2795 rests on one companion pair (918 on 742) on crafted,
  artificial saves. Header 8 beyond 918, and classes 9/15/17
  (no requirement block), stay unmeasured as families; only a
  measured follow pair could move them, and none is claimed.
- Classes 11/12/13/14 -> constitution, 3/4 -> dexterity, 5 ->
  attention rest on measured exemplars per class (2788, 2791,
  2793), not on recovered packer code: the static route in both
  modules (2789-2790) found the writer/loader paths but no
  wear-check routine, and class 16's attention reading still
  rests on the sentinel-word inference plus the class-5
  measurement. The port docstring says "measured classes only";
  that is the honest label.
- Trigger time inside load remains the cycle's largest named
  boundary, and it is not cosmetic: the port relocates gated
  records in memory at load (2780), so its loaded sheet/totals
  exclude them immediately, while the retained dword-8 native
  record (2783) has the sheet APPLYING the group-dropped 297's
  effect row after load even though the written save holds 297
  in the backpack. End readouts (file groups) match; the
  between-load-and-save in-memory membership - and therefore
  which worn effects the native hero carries during play after
  such a load - stays unobserved. The UI route was bounded out
  (2786) and the static route was negative (2790); neither is
  re-opened as-is in the successor.
- Crafted sheet values are artificial, not admitted game
  states. PORT_ONLY value-level hidden-Tk verification on the
  port side throughout. No user action was ever required.

## Cycle disposition

RE-C616 closes PARTIAL (G3). Nine starts consumed
(2787-2795, all completed; r1-r3 accepted at their reviews);
the tenth start is unspent by the r4 acceptance decision, not
by failure. Closure archives preserve the final r4 plan and
the full reports verbatim; no accounting is reset by rename -
this is a genuine close at the hard-max trajectory the r4 plan
itself mandated.

## Next coherent outcome (RE-C617, G3, N=3, baseline 2795)

Decide the trigger time of the group relocation with a
discriminating native observation that already exists on the
demonstrated route - the sheet-effect fingerprint between load
and save (2783 method), not another panel hunt and not a
live-memory escalation:

1. Pre-register, from retained 2783-family records, the load
   settings where the two native checks disagree by construction
   (group gate drops a record whose effect row the sheet gate
   passes, e.g. 297 at displayed constitution 12) and state both
   hypotheses with expected sheet fingerprints: if the sheet
   applies the group-dropped record's effects BEFORE any
   menu-save, relocation is at save-pack time and the port's
   load-time in-memory relocation strips worn effects too early
   - a consumer-visible defect in the loaded sheet/totals.
2. Run the pre-registered native load(s): capture the sheet
   fingerprint after load and before any save, then menu-save
   and read RAW groups (world clock verified, second
   confirmation click per the established method note).
3. Correct only what the decision indicates: if save-pack
   timing is decided, move the port's relocation to save-pack
   (keep written groups in memory at load for sheet/totals, pack
   gated records out on write), re-pin fixture/test and keep
   test_save_corpus / saved_gate / test_hero_card green in the
   same pass. If the sheet already excludes the record before
   save, the port's load-time model matches and no change is
   made - the boundary closes as decided, not carried.

Stop rule: if the sheet fingerprint cannot discriminate (no
retained or freshly loadable setting separates the checks
before save), record that blocker verbatim and close the
question as a boundary in this cycle - no debugger/memory
escalation, no repeated static search, no per-class probing
beyond the one discriminating setting. N=3 is the shorter
bounded interval: one pre-registered discrimination pass on a
demonstrated route, with the conditional correction merged
into the same pass (the 2793/2795 pattern); review early on
acceptance. Runtime scope is derived afresh from AGENTS.md and
the live STATE mode at begin under standing authorization; the
session counts in the plan are estimates, not authorization.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
