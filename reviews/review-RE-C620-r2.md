# Review RE-C620 r2 - executed in its stated scope, outcome NOT met: the completed hunt is negative in both r2 slices too (raw template bytes at every alignment, bounded two-feature formulas), so no load can separate candidates; close RE-C620 PARTIAL as a named boundary at two starts and select RE-C621 (2809-2810; 2 of 10 cycle starts consumed)

**Verdict: ACCEPT 2810 as executed and recorded within its
stated scope, but the r2 outcome is NOT met - no mechanism
was bound, no discriminating load was possible, and no port
change was made. Decide close: RE-C620 closes PARTIAL at
two completed starts (2809, 2810) as a named boundary, with
the per-record level requirement left an unbound INFERENCE,
the native effect-source structure unidentified, and the
interim port rule (word + level//4 in `effect_source_mods`,
unchanged since 2800) labelled contradicted below level
20. This closure does not certify the r2 plan's formula
bounds exhaustively: the executed two-feature enumeration
used k in {2,3,5,10} and b in [-10,10] over eleven features
and fit the three thresholds only, where the plan text
named k<=2000, b in [-20,20] and every retained point. It
closes because nothing in the executed family survives,
the raw-byte slice was run exactly as planned, and the
remaining large-k formula space can only manufacture
spurious fits to three thresholds (price-scale magnitudes
divided down) that the plan's own fourth-record rule
declares non-binding without a separable prediction - a
third formula slice would repeat the r1 pattern of
renaming the missing edge. Any future attempt on this leg
needs a new evidence type, selected as RE-C621: static
identification of the native reader that aggregates the
sheet-effect input. G3 stays PARTIAL.**

## What is actually achieved (r2 interval, one start)

- Iteration 2810 (completed): the two slices the r1 review
  found untested (`runs/re-2810/hunt3.py`,
  `evidence/rl5-c620-r2-hunt-negative-20261221.json`).
  (a) Raw template bytes: the whole `items.pak` .itm record
  (155-byte common length over refs 6/76/297/265/381) and
  the extracted native property words (76-byte common
  length) scanned signed at byte, short and dword alignment
  at every byte offset - zero positions bracket req(6) in
  [5,10], req(76)=19, req(297)=20. (b) Two-feature formulas:
  all feature pairs over eleven exposed features (the ten
  of 2809 plus the native-property count), forms f1+f2+b,
  f1-f2+b, f2-f1+b, |f1-f2|+b and (f1+f2+b)//k for k in
  {2,3,5,10}, b in [-10,10] - zero survivors, so no
  candidate predicts a fourth record and no load can
  separate anything. Stop rule applied in the iteration:
  no load, no port change, early review requested.
- Iteration 2809 (r1, preserved verbatim): parsed template
  fields tabulated, saved-side int8/int16 at every offset
  negative, bounded single-feature formulas negative; the
  saved-vs-template source rival refuted as a sole
  explanation by the level dependence itself.

## Independent check performed

I re-read the 2810 evidence record, `runs/re-2810/hunt3.py`
in full, the r2 plan, REPORTS (starts 2809-2810 completed),
workflow status (review pending for the stop-rule blocker;
2809-2810 counted), the r1 review, and the C619 closure.
I re-ran `hunt3.py` read-only: it reproduces the recorded
result exactly (itm record common length 155: 0 hits;
native properties common length 76: 0 hits; two-feature
survivors: 0). Git history confirms `replay/hero_card.py`
was last touched at Iteration2800 (`00cfa92e6`) - unchanged
through 2810 as reported, and the 2810 commit (`1135dc94d7`)
touches no port path.

- **The raw-byte slice is genuinely exhaustive in its
  scope.** Every byte offset of both blobs at all three
  alignments is scanned programmatically; the common-length
  bound (155 / 76) is reported, and parsed template fields
  are encodings inside those same record bytes, additionally
  bracket-tested through the feature table. Zero hits is a
  property of the data, not of a sampling choice.
- **The formula slice is negative only in its executed
  bounds, which are narrower than the plan text.** The
  script enumerates k in {2,3,5,10} (plan: k<=2000),
  b in [-10,10] (plan: [-20,20]), fits the three thresholds
  (plan: also every retained worn/bag point), and adds an
  eleventh feature plus same-feature and absolute-value
  forms the plan did not name. The evidence record states
  the executed scope plainly; the review does not upgrade
  it. What the executed negative does establish: no linear
  two-feature combination of exposed quantities at small
  divisors explains the thresholds, so nothing predicts a
  fourth record. The unexecuted large-k space is not
  claimed negative.
- **No load was possible, correctly.** With zero survivors
  there is no fourth record whose sheet tuple separates
  readings, and refs 6/76/297 were never going to be
  re-swept: narrowing req(6) inside [5,10] is not
  acceptance. The plan's stop rule - an exhaustively
  negative completed hunt ends the leg with no port change
  - is met for the data-hunt scope as executed, with the
  formula-bounds qualification above recorded rather than
  smoothed over.
- **The per-record requirement remains an inference.** The
  exact values req(76)=19 and req(297)=20 are conditional
  on that shape, which the retained readouts (levels
  4/10/15/18/19/20) support but no bound field or formula
  explains. The shipped rule is wrong below level 20 on
  measured points and right at every measured level-20
  point; no candidate fitting all points survived to swap
  to, so no interim change is made on closure either.

## Qualifications

- Leg (a) (passing backpack wearables do not contribute,
  decided 2799) and leg (b) (dexterity/attention failing
  records sheet-vacuous in all 24 saves - unobservable
  boundary) stand as closed in C619 r1; neither C620
  revision re-opened them. The bag-side con conjunct
  (word+5 vs displayed>=12) remains indistinguishable from
  the corpus and was not discriminated.
- Crafted sheet constitution/xp and file-edited saves are
  artificial, not admitted game states; no load happened
  in C620 at all (both iterations offline).
- PORT_ONLY on the port side; the native structure behind
  the effect rule stays unidentified - that identification
  is the successor's whole point, by static evidence, not
  by another data hunt. Trigger time stays a named
  boundary (2786 UI route, 2790 static route, 2796 sheet
  route all stand). The class model stays exemplar-based
  (classes 9/15/17 and header 8 beyond 918 unmeasured).
- The clothing load-time relocation gate (`word +
  level//4` against the ac_con frames) is a separate
  measured check and stays unchanged; nothing in C620
  implicates it.
- No user action was ever required.

## Cycle disposition

RE-C620 is CLOSED PARTIAL at two completed starts
(2809-2810), final revision r2, archives
`reviews/archive/RE-C620/task-plan-r2.md` and
`iteration-reports-r2.md` written verbatim before the
REPORTS reset, closure in
`reviews/archive/RE-C620/closure.json`. The cycle used 2
of its 10-start ceiling; that ceiling was never a quota,
and the remaining eight starts are surrendered with the
leg, not transferred. One closed-cycle reporter is
required for RE-C620. The next coherent outcome is
RE-C621 (below), a genuinely different evidence type:
identifying the native aggregation reader statically is
not a rename of the hunt, because the hunt's population
(record bytes and exposed quantities) is now exhausted in
its executed scopes and the reader is a different object -
the code that decides which records' rows enter the sheet
aggregation at all.

## Next coherent outcome (RE-C621/G3, N=4, baseline/review baseline 2810)

Identify the native effect-source aggregation reader by
static evidence, then bind or close - in one pass:

1. **Anchored static census first, no load before it.**
   Positive controls are the already-mapped aggregation
   machinery: the Server modifier manager FUN_14007fb0
   and its ctx-list merge FUN_14050dd0 (status records),
   the sheet getter family (FUN_1400d610 and peers via
   FUN_14007e20 reload), and the BT_HERO paths from
   2789/2790 (loader FUN_1403210c, container serializer
   FUN_1401ec40) - reused, not re-searched as a wear
   check. Census the aggregation paths that consume
   worn/backpack containers and classify each: container
   source (worn, backpack, both), row source (saved
   records, template rows, ctx list), and every compare
   against level or a constitution word. The reader is
   identified only if a path exists whose compares can
   reproduce the retained readouts (worn 6 from level 10,
   worn 76 first at 19, bag 297 only at 20, all excluded
   at level 4; level-20 controls 2796/2797; base slot1);
   classify by offline replay over the retained sheet
   tuples before any load. If the anchored census finds
   no further aggregation reader, or none fits all
   retained points, record that verbatim and request
   early review to close C621 PARTIAL as a boundary - no
   second static slice, no formula hunt, no level sweep.
2. **At most one discriminating native load**, only if
   step 1 leaves rival readings a load can separate: on
   the record or staging where candidates predict
   different sheet tuples, one variable changed,
   predictions for every live reading written before the
   load, sheet captured after load and before any save,
   picker world clock verified by the established method.
   Runtime scope derives afresh from `AGENTS.md` and the
   live STATE mode at `begin` under standing
   authorization; session counts are estimates, not
   authorization. No debugger/memory escalation, no
   wear-check static re-search (2790 stands), no UI hunt
   (2786 stands); trigger time is not re-opened.
3. **Correct only the bound mechanism.** If the reader
   binds (identified statically, fits every retained
   point offline, and confirmed by the load where a load
   was needed), apply it as one rule over record fields
   in `effect_source_mods`, and in the worn-row
   application only where implicated - no per-reference
   constants, no bracket/threshold table for refs
   6/76/297. The clothing relocation gate stays
   unchanged unless the load implicates it; a worn-side
   binding corrects the worn side only, and the bag con
   conjunct stays labelled until discriminated. Re-pin
   affected fixtures/tests and execute the saved-view
   consumer at both window sizes on a save where the
   correction changes the sheet: totals equal an
   independent `hero_card` call, base slot1 at level 20
   unchanged. If nothing binds or the load contradicts
   every reading, make no port change and close the leg
   as a named boundary at the C621 review.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
