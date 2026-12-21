# Review RE-C621 r1 - executed in its stated scope, outcome NOT met: the anchored census identified the modifier admission predicate and its sheet-object context, but the record container, operand semantics and cache provider stay unbound and no classified path reproduces the retained readouts; in-cycle revision to r2 (2811-2814; 4 of 4 interval starts used, 4 of 10 cycle starts consumed)

**Verdict: ACCEPT 2811-2814 as executed and recorded within
their stated scopes, but the r1 outcome is NOT met - no
reader was identified in the plan's sense (a classified
path whose compares reproduce every retained readout,
verified by offline replay), no discriminating load was
possible, and no port change was made. Decide
`revise_approach`: keep RE-C621 open as r2 (same cycle,
same outcome - bind the reader or close the leg - with
the approach narrowed to completing the census's own
unresolved anchors), preserving starts 2811-2814. The
stop rule is NOT yet earned. The census found, beyond
the positive controls, the manager's per-record
admission predicate FUN_1400dec0 and proved its context
is the sheet object itself; but the container that
appends the 20-byte modifier records, the meaning of
the sheet fields the predicate compares against
(+0x2c/+0x30 pair, +0x3c float), and the provider behind
the sheet-cache reload all stay unlocated, and the
offline replay the plan requires was never performed.
The predicate's packed 4-bit   window fields cannot
directly carry the inferred 19/20 thresholds, which
refutes only the unscaled reading; the scaled-quantity
reading and the outside-the-predicate reading both stay
live (2814). Closing PARTIAL now would certify a
completed negative census that was not run - the
evidence records themselves say the census is in
progress (2811, 2812), the container unlocated (2813),
and the census negative only "so far in its executed
scope" (2814) - the same premature closure the C620 r1
review refused. r2 completes exactly those named
anchors (operand writers and float globals, record
appender, cache provider) and then applies the plan's
replay gate; if that completed census shows no path
fitting all retained points, the leg closes as a named
boundary at the r2 review with no port change and no
third census slice. G3 stays PARTIAL. The port rule
(word + level//4 in `effect_source_mods`, unchanged
since 2800) matches every level-20 point and stays
interim, labelled contradicted below level 20; the
clothing load-time relocation gate is a separate
measured check and is not implicated. This leg has now
consumed C619 (10 starts) + C620 (2) + C621 r1 (4); r2
is the last census extension for it - its review closes
RE-C621 honestly in every outcome.**

## What is actually achieved (r1 interval, four starts)

- Iteration 2811 (completed): first anchored pass
  (`evidence/rl5-c621-anchored-census-first-pass-20261221.json`).
  FUN_14007e20 = sheet cache reload: copies 0x47 dwords
  from a vtable-slot-+4 provider into this+0x50, then
  calls slots +0xc/+0x10 on this+0x40; provider
  unresolved, no compares. FUN_14050dd0 = status/ctx
  merge over actor+0x110c records (count +0x14f4,
  bitmask DAT_14088dc4+0x2568/+0x256c) - container
  source the status list, not worn/backpack.
  FUN_14007fb0 = modifier manager: filters records by
  id (param_2) over bitmask sets, calls FUN_1400dec0.
  No aggregation reader identified yet.
- Iteration 2812 (completed): displayed-constitution
  getter FUN_1400d610 = cached sheet dword this+0x54
  (from the FUN_14007e20 cache) + modifier id 7 via
  FUN_14007fb0, rounded (FUN_1400619c) and clamped to
  DAT_1407fb64+0x8c - anchoring sheet aggregation on
  the modifier manager. FUN_1403210c = save loader
  (Saves/slot_%d.sav); FUN_1401ec40 = serializer of
  this+0x4c/0x658/0x1528 - neither an aggregation
  reader on this reading. Container populating the
  modifier records unlocated.
- Iteration 2813 (completed): predicate FUN_1400dec0
  identified - per record, flag bits at record+8
  (bits 2/4 require the ctx+0x3c float to equal two
  globals; bit 0x200 rejects) and, when bit 8 is set,
  a packed window at record+0xc compared against
  ctx+0x2c/+0x30. Operand semantics, ctx identity and
  the appending container unbound. No load, no port
  change.
- Iteration 2814 (completed): call-site listing for
  the willpower getter FUN_1400d5a8 (modifier id 8)
  shows ECX=this, base float at [ESP], id 8 at [ESP+4]
  - the predicate's ctx is the sheet object itself, so
  the window compares against sheet-object
  +0x2c/+0x30 and flags against +0x3c. With 4-bit
  window fields against inferred thresholds 19/20,
  either those fields hold scaled quantities or the
  level dependence lives outside this predicate -
  unbound. No classified path reproduces the retained
  readouts; census negative so far in its executed
  scope.

## Independent check performed

I re-read the four evidence records, REPORTS (starts
2811-2814 completed, no failed/interrupted starts),
workflow status (review pending for RE-C621 r1 at N=4;
4 counted starts), the r1 plan, the C620 r2 review and
closure, and STATE through Iteration 2814. I verified
the decisive static claims directly in the retained
Ghidra logs under `runs/re-2811/`: the FUN_1400dec0
decompilation (flag bits 2/4 against the ctx+0x3c float
and globals _DAT_1408dc68/_DAT_1408dc64, bit 8 enabling
the record+0xc nibble window against ctx+0x2c/+0x30,
bit 0x200 rejecting), the FUN_14007fb0 decompilation
(records of stride 0x14: +0 id matched to param_2, +4
value, +8 flags, +0xc window; admitted values summed
or percent-scaled by flag bits 0x40/0x80/0x100), and
the FUN_1400d5a8 listing (MOV ECX,EBX before the
FUN_14007fb0 call - ctx is the sheet object). Git
history confirms the four commits (eb52b82b, 0d0e8188,
07084b80, 6a4828d5e5) touch only REPORTS, STATE and
the evidence records - `replay/hero_card.py` still
carries word + level//4 (unchanged since 2800) and no
port path was touched, as reported. `python
tools/validate_evidence.py` was re-run at this review
(result recorded in the receipt handoff).

- **The progress is real and converging, not repeated
  equivalent failure.** Each start narrowed the chain:
  controls classified (2811) -> getter anchors
  aggregation on the manager (2812) -> admission
  predicate structure (2813) -> ctx identity (2814).
  The predicate decode above is a direct reading of
  the decompilation: the window is a lexicographic
  pair interval (low pair from record bytes 1/0
  against ctx+0x2c, high pair from bytes 3/2), each
  field a low nibble. That is why the unscaled reading
  fails against thresholds 19/20 - and only that
  reading is refuted.
- **The plan's identification test is not met.** The
  r1 plan requires a classified path (container
  source, row source, every level/con compare) whose
  compares reproduce every retained readout - worn 6
  applied from level 10, worn 76 first at 19, bag 297
  only at 20, all excluded at level 4 (2800-2808), the
  2796/2797 level-20 controls, base slot1 at level 20
  - verified by offline replay over the retained
  tuples. No container source is classified (the
  appending writer of the stride-0x14 records is
  unlocated: worn, backpack, status and ctx sources
  all remain possible), no compare against hero level
  or a constitution word has been bound to this path,
  the FUN_14007e20 cache provider - which could itself
  aggregate or filter item effects into the cached
  base dwords before any modifier sum - is unresolved,
  and no replay was performed. `FUN_1404c048`, called
  by the manager to grow its result list, is also
  unclassified.
- **Why the stop rule is not earned, and why this is
  not a second static slice.** The r1 stop rule ends
  the leg on a *negative anchored census*: no further
  reader beyond the controls, or none fitting all
  points. Here the census was truncated by the
  interval budget mid-chain, with three named
  classification leftovers that are the r1 plan's own
  promised work (container source, compares, replay),
  not a new subsystem: (A1) writers of sheet
  +0x2c/+0x30/+0x3c and the values of
  _DAT_1408dc64/_DAT_1408dc68 - clock pair, scaled
  level quantities, or something else; (A2) the
  appender of the manager's records - worn, backpack,
  both, or status-only; (A3) the cache provider behind
  FUN_14007e20. Each discriminates: if A1 shows a
  temporal pair and A2 a status-only container, the
  predicate is not the level gate and the census for
  a level reader in this machinery is genuinely
  negative; if A1/A2 bind level-derived operands fed
  from worn records, the path can be replayed. Closing
  now would discard a live, bounded lead and certify
  the unrun completion as negative - precisely the
  C620 r1 pattern. Equally, r2 is bounded: A1-A3 plus
  the replay gate, and nothing else; no formula hunt,
  no level sweep, no wear-check re-search (2790
  stands), no UI hunt (2786 stands).
- **No load and no port change are justified yet.**
  The plan permits at most one discriminating load
  only if rival *bound* readings survive identification
  and disagree about a sheet tuple; no bound reading
  exists yet, so there is nothing to separate. The
  interim port rule stays as labelled; no candidate
  fitting all points exists to swap to.

## Qualifications

- Leg (a) (passing backpack wearables do not
  contribute, decided 2799) and leg (b)
  (dexterity/attention failing records sheet-vacuous
  in all 24 saves - unobservable boundary) stand as
  closed in C619 r1; C621 re-opened neither. The
  bag-side con conjunct (word+5 vs displayed>=12)
  remains indistinguishable from the corpus and was
  not discriminated.
- Crafted sheet constitution/xp and file-edited saves
  behind the retained readouts are artificial, not
  admitted game states; no load happened in C621 r1
  (all four starts static/offline).
- PORT_ONLY on the port side; the native structure
  behind the effect rule stays unidentified - the
  predicate, getter and ctx identity are PROVEN_STATIC
  structure, not yet shown to be the worn-item
  aggregation input. Trigger time stays a named
  boundary (2786, 2790, 2796 stand). The class model
  stays exemplar-based (classes 9/15/17 and header 8
  beyond 918 unmeasured); packer code not recovered.
- The clothing load-time relocation gate
  (`word + level//4` against the ac_con frames) is a
  separate measured check and stays unchanged;
  nothing in r1 implicates it.
- The leg's start cost is now material (C619 10 +
  C620 2 + C621 r1 4 = 16 starts on one fidelity
  defect, against a port rule that is correct at every
  measured level-20 point). That is why r2 carries the
  hard close rule below rather than another open
  interval: one bounded completion pass, then closure
  in every outcome. No user action was ever required.

## Cycle disposition

RE-C621 stays OPEN as r2 under `revise_approach`: same
cycle ID, baseline 2810 preserved, review baseline
2814, starts 2811-2814 preserved verbatim (archives
`reviews/archive/RE-C621/task-plan-r1.md` and
`iteration-reports-r1.md` written before any live-file
edit; revision disposition in
`reviews/archive/RE-C621/revision-r1-to-r2.json`). No
reporter for the superseded r1 revision; REPORTS is
not reset - only its header metadata advances to
revision 2 / review_baseline 2814 / N=4. The r2 review
closes RE-C621 honestly in every outcome (completed
only if a bound mechanism is corrected and verified
with consumer acceptance; otherwise PARTIAL): a
completed-negative A1-A3 census ends the leg as a
boundary with no third census slice, and unused
ceiling starts are surrendered, not transferred. A
mechanism bound inside r2 but not yet corrected becomes
the successor's outcome on the cited binding evidence -
a genuinely different outcome, not a renamed census.

## Next coherent outcome (RE-C621 r2/G3, N=4, baseline 2810 preserved, review baseline 2814)

Complete the census anchors, then bind or close - in
one pass:

1. **A1 - operand semantics.** Writers of sheet-object
   +0x2c/+0x30 (the window pair) and +0x3c (the float),
   and the values of _DAT_1408dc64/_DAT_1408dc68, from
   the sheet getter family's neighbourhood and any
   writer census that reaches them. Classify what
   quantities the pair and float carry (clock/date,
   scaled level, other), with the writer paths as
   evidence. A1 alone can kill the predicate-as-level-
   gate reading.
2. **A2 - record appender.** Writers of the manager's
   stride-0x14 record list (id +0, value +4, flags +8,
   window +0xc) and classification of FUN_1404c048.
   Classify the container source: worn, backpack,
   both, status/ctx only, or spell-origin - from the
   appending paths, not resemblance.
3. **A3 - cache provider.** Resolve the FUN_14007e20
   vtable-slot-+4 provider for sheet objects (the
   this+0x40 object's slot) and what fills the 0x47
   cached dwords at +0x50: does any path there consume
   worn/backpack containers or compare against level
   or a constitution word?
4. **Replay gate.** Only if A1-A3 yield a candidate
   path, replay it offline against every retained
   readout (worn 6 from level 10, worn 76 at 19, bag
   297 only at 20, all excluded at level 4, 2796/2797
   level-20 controls, base slot1). Pre-register rival
   readings before any load. If no candidate fits all
   points, record the completed negative census
   verbatim, make no port change, and request early
   review to close C621 PARTIAL - no further slice.
5. **Conditional load and correction, merged.** At
   most one discriminating native load, only if bound
   rivals survive the replay and disagree about a
   sheet tuple: predictions for every live reading
   written before the load, one variable changed,
   sheet captured after load and before any save,
   picker world clock verified by the established
   method. Runtime scope derives afresh from AGENTS.md
   and the live STATE mode at `begin` under standing
   authorization; session counts are estimates, not
   authorization. No debugger/memory escalation, no
   wear-check static re-search (2790 stands), no UI
   hunt (2786 stands); trigger time is not re-opened;
   no level-only sweep on refs 6/76/297. Correct only
   a bound mechanism (no per-reference constants, no
   bracket/threshold table), worn-side only if only
   the worn side binds; bag con conjunct stays
   labelled unless discriminated; relocation gate
   unchanged unless implicated. Re-pin fixtures/tests
   and execute the saved-view consumer at both sizes:
   totals equal an independent `hero_card` call, base
   slot1 at level 20 unchanged. Early review on
   acceptance - do not spend starts to fill N.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
