# Review RE-C619 r3 - executed as planned, outcome NOT met: brackets closed (req(76)=19, req(297)=20) with no field bound; cycle CLOSED PARTIAL at the hard maximum (2805-2808; 10 of 10 cycle starts consumed)

**Verdict: ACCEPT 2805-2808 as executed and recorded, but the
r3 outcome is NOT met. Decide `close_partial`: RE-C619 closes
PARTIAL at its hard maximum (starts 2799-2808, all completed),
final revision 3. The r3 work closed the per-record brackets
exactly for refs 76/297, but bound no mechanism: the raw-record
field hunt was negative in its tested scope, no port change
was made, and the shipped rule still matches level-20 points
only. Extending this cycle is impossible (10 of 10 starts) and
renaming it would escape the hard maximum; the genuinely
untested hunt scope (template-side and sub-dword fields,
formula candidates against the now-exact values) is selected
as the next cycle RE-C620 with a materially different method:
no further level-only sweep on refs 6/76/297. G3 stays PARTIAL.
The port rule (word + level//4 in `effect_source_mods`, with
the class-scoped worn gate) stays in place interim, labelled
contradicted at low level; the clothing load-time relocation
gate is a separate measured check and is not implicated by
these sheet readouts.**

## What is actually achieved (r3 interval)

- Iteration 2805 (completed): offline hunt over the raw
  0xc0 saved records of refs 6/76/265/297/381 - no
  dword-aligned position in the fixed record part brackets
  the thresholds, and no informative level-20 record separates
  word+5 from displayed>=12
  (`evidence/rl5-c619-field-hunt-negative-20261221.json`).
  The negative is scoped: sub-dword and template-side fields
  were explicitly untested.
- Iteration 2806 (completed): L15 native load read the
  pre-registered both-above-15 tuple (6 applied, 76/297 not);
  brackets req(76)/req(297) narrowed to [16,20]
  (`evidence/rl5-c619-l15-native-load-20261221.json`).
- Iteration 2807 (completed): L18 native load, again the
  pre-registered both-not tuple; brackets [19,20]
  (`evidence/rl5-c619-l18-native-load-20261221.json`).
- Iteration 2808 (completed): L19 native load read the
  pre-registered split tuple (76 applied, 297 not):
  req(76) = 19 and req(297) = 20 under the per-record
  inference; req(6) remains in [5,10]
  (`evidence/rl5-c619-l19-native-load-20261221.json`).

## Independent check performed

I re-read the four r3 evidence records, the active REPORTS
(starts 2799-2808, all completed), the r3 plan, workflow
status (review pending, 10 counted starts), and the port
paths `replay/hero_card.py` (`effect_source_mods`,
`_con_word`, `_gated_worn_mods`) and
`replay/save_reader.py` (`load_hero_effect_mods`). Git history
confirms the port paths were last touched at Iteration2800
(`00cfa92e6`) - unchanged through 2801-2808 as reported.

- **The exact values are conditional on the inference
  shape.** L18 excludes both 76 and 297; L19 admits 76 (wisdom
  9) and excludes 297 (intelligence 9). Under a per-record
  level requirement that is exactly req(76)=19, req(297)=20.
  The readouts themselves do not exclude a derived formula or
  a source-based reading that reproduces the same pattern;
  the hunt for the binding data is what remains open.
- **No field is bound.** The 2805 hunt covers dword-aligned
  small integers in the fixed part of the saved record only.
  Template-side data (the `.itm`/`items.pak` record behind
  each reference) and byte/short alignments were not tested,
  and no formula candidate was fitted against the brackets -
  which have now become exact values, a materially stronger
  fitting target than the [11,20] brackets the hunt used.
- **The shipped rule is wrong below level 20 on measured
  points** (worn 6/76 at level 4; worn 76 and bag 297 at
  levels 10/15/18; bag 297 at level 19) and right at every
  measured level-20 point. No candidate fitting all points
  exists yet, so no interim swap is made in this close.

## Qualifications

- **Fragmentation in r3, honestly named:** the plan allowed
  one discriminating load and a second only where a different
  level separates live readings. 2806/2807/2808 were three
  successive level-only loads. Each was pre-registered and
  each narrowed the brackets, and the L19 split was needed
  to separate 76 from 297 - but collectively they were a
  threshold sweep that spent 3 of the interval's 4 starts
  without binding a mechanism. RE-C620 forbids repeating
  that shape on the same three references.
- Leg (a) (passing backpack wearables do not contribute,
  decided 2799) and leg (b) (dexterity/attention failing
  records sheet-vacuous in all 24 saves - unobservable
  boundary) stand as decided in r1; r3 did not re-open them.
  The bag-side con form (word+5 vs displayed>=12) remains
  indistinguishable from the corpus (2805).
- Crafted sheet constitution/xp and file-edited saves are
  artificial, not admitted game states. One native load per
  leg; sheet before any save; picker clock verified.
- PORT_ONLY on the port side; the native structure behind
  the effect rule stays unidentified. Trigger time stays a
  named boundary (2786 UI route, 2790 static route, 2796
  sheet route all stand); the class model stays
  exemplar-based (classes 9/15/17 and header 8 beyond 918
  unmeasured). No debugger/memory escalation was used or is
  selected.
- No user action was ever required.

## Cycle disposition

RE-C619 is CLOSED PARTIAL. Final revision 3; starts
2799-2808 (all completed, none failed/interrupted) preserved
verbatim in `reviews/archive/RE-C619/task-plan-r3.md` and
`iteration-reports.md`; closure in
`reviews/archive/RE-C619/closure.json`. The hard maximum of
10 unique starts is reached, so no extension or in-cycle
revision is available; one closed-cycle reporter is required
for RE-C619.

## Next coherent outcome (RE-C620 r1/G3, N=4, baseline/review baseline 2808)

Bind the mechanism in the untested data scope, or exhaust
that scope honestly - then correct the port only to a bound
mechanism in the same pass:

1. **Offline hunt, completed scope, before any load.**
   Against the exact values req(76)=19, req(297)=20 and
   req(6) in [5,10]: (a) template-side fields - raw
   `items.pak` template records and every numeric field the
   parsed item stats expose for refs 6/76/297/265/381, at
   byte, short and dword alignment; (b) saved-side
   completion - sub-dword alignments in the 0xc0 records
   (2805 tested dword-aligned fixed part only); (c) formula
   candidates derived from exposed template quantities
   fitting all three values and every retained worn/bag
   point at levels 4/10/15/18/19/20. Every surviving
   candidate must predict a fourth, different informative
   record, and candidates must disagree about that record
   or about a staging of it - a candidate fitting only
   6/76/297 is not acceptance. The saved-rows vs
   template-rows source reading (ref 6 vs ref 76) is a live
   rival to be enumerated in the same pass.
2. **At most one discriminating native load**, only if step 1
   leaves candidates that a load can separate: on the
   fourth record (or a staged record whose source type
   crosses the readings), at the level/setting where the
   candidates predict different sheet tuples, pre-registered
   in full before the load. Sheet before any save; picker
   clock verified. No further level-only sweep on refs
   6/76/297 - narrowing req(6) alone is not acceptance and
   is not a reason to load. No debugger/memory escalation,
   no wear-check static re-search (2790 stands), no UI hunt
   (2786 stands); trigger time is not re-opened.
3. **Correct only the discriminated scope.** If a mechanism
   binds (field/formula found and load-confirmed), it must
   first fit every retained point offline; then apply it as
   one rule over record fields in `effect_source_mods` (and
   the worn-row application only where implicated) - no
   per-reference constants and no bracket table for
   6/76/297. The clothing load-time relocation gate
   (`_gated_worn_mods`) stays unchanged unless step 2
   implicates it. Re-pin fixtures/tests and execute the
   saved-view consumer at both window sizes on a save where
   the correction changes the sheet (totals equal an
   independent `hero_card` call; base slot1 at level 20
   unchanged). A worn-side-only binding corrects the worn
   side only; the bag side stays on its current form,
   labelled, until its con conjunct is discriminated. If no
   candidate survives step 1, or the load contradicts every
   pre-registered reading, make no port change, record the
   blocker verbatim and close the leg as a named boundary
   at the C620 review - the data-hunt scope is then
   exhausted and any future attempt needs a new evidence
   type, not another hunt or sweep.

Runtime scope derives afresh from AGENTS.md and the live
STATE mode at begin under standing authorization; session
counts in the plan are estimates, not authorization.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
