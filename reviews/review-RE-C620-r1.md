# Review RE-C620 r1 - executed in its tested scope, outcome NOT met: the hunt is negative for parsed fields, saved sub-dword alignments and single-feature formulas, but raw template bytes and multi-feature formulas were not tested; in-cycle revision to r2 (2809; 1 of 4 interval starts used, 1 of 10 cycle starts consumed)

**Verdict: ACCEPT 2809 as executed and recorded within its
tested scope, but the r1 outcome is NOT met and the stop rule
is NOT yet earned. Decide `revise_approach`: keep RE-C620 open
as r2 (same cycle, same outcome - complete the offline hunt,
take at most one discriminating load on a fourth record, and
correct the port only to a mechanism bound that way),
preserving start 2809. 2809 refuted, programmatically, the
saved-side sub-dword slice and the bounded single-feature
formula slice, and tabulated the parsed template fields -
none brackets req(6) in [5,10], req(76)=19, req(297)=20.
But plan step (a) promised the raw `items.pak` template
records at byte/short/dword alignment, and `runs/re-2809/hunt2.py`
scans only the parsed fields `load_item_stats` exposes; the
evidence record itself states raw bytes were represented
only through the parsed fields and multi-feature formulas
were not enumerated. Closing now would certify an
"exhaustively negative" hunt that was not run, and would
rename the identical missing slices to escape the interval.
r2 completes exactly those two untested slices - raw
template bytes at every alignment and bounded two-feature
formulas - under the same fourth-record and no-sweep rules;
if that completed hunt is again negative, or produces only
fits that no load can separate, the leg closes as a named
boundary at the r2 review with no port change. G3 stays
PARTIAL. The port rule (word + level//4 in
`effect_source_mods`, class-scoped worn gate) is unchanged
since 2800, matches every level-20 point, and stays interim,
labelled contradicted below level 20; the clothing load-time
relocation gate is a separate measured check and is not
implicated by these readouts.**

## What is actually achieved (r1 interval, one start)

- Iteration 2809 (completed): offline hunt for refs
  6/76/297/265/381 against req(76)=19, req(297)=20,
  req(6) in [5,10] (`runs/re-2809/hunt2.py`,
  `evidence/rl5-c620-hunt-negative-20261221.json`).
  (a) Every numeric field exposed by the parsed item stats
  tabulated (word, need, class/kind headers, price, weight,
  template id, template-row counts and magnitude sums).
  (b) int8/int16 at every byte offset of the 0xc0 saved
  records and their extras: no alignment brackets the
  thresholds. (c) Bounded single-feature formulas
  floor((x+b)/k) over ten features (k<=2000, b in [-20,20]):
  no candidate fits, so none predicts a fourth record.
  The saved-rows vs template-rows rival does not explain
  the split: ref 76's template rows applied at level 20
  only, ref 6's saved rows from level 10. Stop rule applied
  in the iteration: no load, no port change.

## Independent check performed

I re-read the 2809 evidence record, `runs/re-2809/hunt2.py`,
the r1 plan, REPORTS (start 2809 completed), workflow status
(review pending for the stop-rule blocker; 1 counted start),
and the prior review `reviews/review-RE-C619-r3.md`. I
re-ran `hunt2.py` read-only: it reproduces the recorded
result exactly (parsed-field table as recorded; no
sub-dword alignment brackets the thresholds; no
single-feature formula fits). Git history confirms the port
paths were last touched at Iteration2800 (`00cfa92e6`) -
unchanged through 2809 as reported.

- **The tested slices are genuinely negative.** The
  sub-dword scan is programmatic over every offset of both
  regions, and the single-feature enumeration is
  programmatic over its stated bounds. The parsed-field
  table was printed rather than bracket-tested by the
  script, but the printed values themselves (words 13/3/7,
  weights 1/1/88, prices 180/29570/300, row counts 0/2/0
  for refs 6/76/297) contain no bracketing field, and the
  same quantities enter the programmatic formula search.
- **Two promised slices were not tested.** Plan step (a)
  named "the raw `items.pak` template records at byte,
  short and dword alignment" alongside the parsed fields;
  the script never reads raw template bytes. Plan step (c)
  named formula candidates from exposed quantities without
  bounding them to one feature; the script tested only
  single-feature forms. The evidence confidence note says
  both limits plainly. The negative is therefore scoped,
  not exhaustive, and the plan's stop rule ("an
  exhaustively negative completed hunt") is not yet met.
- **The per-record requirement remains an inference.** The
  exact values req(76)=19 and req(297)=20 are conditional
  on that shape, which the retained readouts (levels
  4/10/15/18/19/20) support but no bound field or formula
  yet explains. The source rival is refuted as a sole
  explanation by the level dependence itself (76's
  template rows apply at 19/20 and not below; 6's saved
  rows apply from level 10), but that refutation binds no
  replacement mechanism.
- **The shipped rule is wrong below level 20 on measured
  points** and right at every measured level-20 point. No
  candidate fitting all points exists yet, so no interim
  swap is made in this revision.

## Qualifications

- Leg (a) (passing backpack wearables do not contribute,
  decided 2799) and leg (b) (dexterity/attention failing
  records sheet-vacuous in all 24 saves - unobservable
  boundary) stand as closed in C619 r1; r1 did not re-open
  them. The bag-side con conjunct (word+5 vs displayed>=12)
  remains indistinguishable from the corpus and is not a
  side goal of r2 unless a discriminating load implicates
  it.
- Crafted sheet constitution/xp and file-edited saves are
  artificial, not admitted game states. One native load at
  most in r2; sheet before any save; picker clock verified.
- PORT_ONLY on the port side; the native structure behind
  the effect rule stays unidentified. Trigger time stays a
  named boundary (2786 UI route, 2790 static route, 2796
  sheet route all stand); no debugger/memory escalation,
  no wear-check static re-search and no UI hunt are
  selected. The class model stays exemplar-based (classes
  9/15/17 and header 8 beyond 918 unmeasured).
- No user action was ever required.

## Cycle disposition

RE-C620 stays OPEN. r1 is superseded by r2 under
`revise_approach`; start 2809, its report and count are
preserved verbatim (archives
`reviews/archive/RE-C620/task-plan-r1.md` and
`iteration-reports-r1.md`); no reporter, no closure, no
rename. N=2 for r2 - for the concrete risk that the
completed hunt (raw template bytes, bounded two-feature
formulas) is again exhaustively negative or yields only
spurious fits that no fourth-record load can separate;
review early on acceptance or on that stop-rule blocker,
and on that blocker the cycle closes PARTIAL at the r2
review instead of extending. Nine starts remain under the
hard maximum, but they are a ceiling, not a quota: unused
r2 starts are not spent once acceptance or the stop rule
is reached.

## Next coherent outcome (RE-C620 r2/G3, N=2, review baseline 2809)

Complete the two untested hunt slices, then correct the
port only to a mechanism bound that way, in the same pass:

1. **Offline completion first, before any load.**
   (a) Raw template bytes: obtain the raw `items.pak`
   template record bytes for refs 6/76/297/265/381 through
   the same pak reader the parsed stats use, and scan
   signed byte/short/dword values at every byte offset
   (report per-ref record lengths and the common-length
   bound), bracket-testing req(6) in [5,10], req(76)=19,
   req(297)=20 and recording each hit's predictions for
   refs 265/381. (b) Programmatic bracket test of every
   numeric parsed field (2809 tabulated them; r2 records
   the test, not only the table). (c) Bounded two-feature
   formulas floor((x+y+b)/k) and floor((x-y+b)/k) over
   ordered pairs of the same ten features, k<=2000,
   b in [-20,20], fitting all three thresholds and every
   retained worn/bag point at levels 4/10/15/18/19/20.
   The saved side is not re-hunted: 2805 (dword) and 2809
   (sub-dword) together cover it. A candidate survives
   only if it also predicts a fourth, different informative
   record (265/381 or another named record with a retained
   or stageable sheet tuple) and surviving candidates
   disagree about that record or its staging - a fit to
   6/76/297 alone is not a binding. Pre-register survivors
   with full expected sheet tuples before any load. If
   nothing survives, record that verbatim and apply the
   stop rule without loading: the completed scope (raw and
   parsed template data, saved data at every alignment,
   single-feature and bounded two-feature formulas) is
   then exhausted, and any future attempt needs a new
   evidence type, not another hunt.
2. **At most one discriminating native load**, only if
   step 1 leaves candidates a load can separate: on the
   fourth record (or a staged record whose source type
   crosses the readings), at the level/setting where the
   candidates predict different sheet tuples, one variable
   changed, predictions written before the load covering
   every live reading (raw-field hits, two-feature
   survivors, the per-record inference). Sheet captured
   after load, before any save; picker world clock verified
   per the established method. No further level-only sweep
   on refs 6/76/297, no debugger/memory escalation, no
   wear-check static re-search (2790 stands), no renewed
   UI hunt (2786 stands); trigger time is not re-opened.
   Runtime scope derives afresh from `AGENTS.md` and the
   live STATE mode at `begin` under standing authorization;
   if the live mode forbids the native route, record the
   blocker and finish the offline leg rather than launching
   anyway. Session counts in the plan are estimates, not
   authorization.
3. **Correct only the discriminated scope.** If a mechanism
   binds (candidate survives the completed hunt and the
   load confirms it), first verify offline that it fits
   every retained point; then apply it as one rule over
   record fields in `effect_source_mods`, and in the
   worn-row application only where implicated - no
   per-reference constants and no bracket/threshold table
   for refs 6/76/297. The clothing load-time relocation
   gate (`_gated_worn_mods`) stays unchanged unless the
   load implicates it. A worn-side-only binding corrects
   the worn side only; the bag side keeps its current form,
   labelled, until its con conjunct is discriminated.
   Re-pin affected fixtures/tests and execute the saved-view
   consumer at both window sizes on a save where the
   correction changes the sheet: totals equal an independent
   `hero_card` call, base slot1 at level 20 unchanged. If
   no candidate survives step 1, or the load contradicts
   every pre-registered reading, make no port change on
   that leg and close it as a named boundary at the r2
   review: the per-record level requirement stays an
   unbound inference, the native effect-source structure
   stays unidentified, and the interim port rule stays
   labelled contradicted below level 20. The file-group
   worn/backpack lists and the load-time relocation stay
   unchanged in every outcome.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
