# Review RE-C619 r1 - scope legs decided, the correction itself refuted at level 4; in-cycle revision to r2 (2799-2801; 3 of 3 starts used)

**Verdict: ACCEPT 2799-2801 as executed and recorded, but the r1
outcome is NOT met. Decide `revise_approach`: keep RE-C619 open
as r2 (same cycle, same outcome - validate the effect-source
rule's scope and correct the port only to the discriminated
scope), preserving starts 2799-2801. Closure now would rename
the same unresolved edge to escape the interval; the r1
question - what gate actually admits a failing backpack record
(and, as 2801 shows, a worn record's rows) to the sheet - is
still the live one, 7 starts remain under the hard maximum,
and a named discriminating observation exists. G3 stays
PARTIAL. The port's current rule stays in place meanwhile,
labelled contradicted at level 4: reverting to worn-only
would re-break the measured 2797 probe, and the
level-independent word+5 reading is an unmeasured inference -
neither is a measured rule.**

## What is actually achieved (r1 interval)

- Iteration 2799 (completed): offline population census
  over 24 saves (10 base slots, 3 skirmish fixtures, 11
  retained resaves; one truncated trade copy excluded,
  "world overruns file"). Backpack populations, with the
  informative (sheet-visible) denominator beside each count:
  constitution failing 11 (5 informative), constitution
  passing 14 (4), dexterity failing 3 (0), dexterity passing
  2 (0), attention failing 2 (0), other/no-requirement 1525
  (165). Leg (a) passing backpack wearable: DECIDED by
  retained data - base slot1's 124 passing backpack records
  (10 informative rows) do not move its retained native
  sheet from the worn-only prediction. Leg (b) failing
  non-constitution record: NOT OBSERVABLE - every
  dexterity/attention record in the population is
  sheet-vacuous; correctly closed by the stop rule with no
  port change on that leg. Leg (c) staged from
  runs/re-2788-resave-con1.sav with pre-registered fitted
  (8, 5, 20, 14, 9, 9, 11) vs no-gate (intelligence 11,
  dexterity 22) predictions.
  `evidence/rl5-c619-backpack-population-census-20261221.json`
- Iteration 2800 (completed): one native load of the
  multi-fail save; native sheet (8, 3, 20, 14, 9, 9, 11) =
  worn-only values. Both pre-registered readings refuted
  (fitted predicted 265 kept/con 5; no-gate predicted int
  11/dex 22). Fitting reading recorded: a failing backpack
  record contributes only when it also passes the
  sheet-effect gate with its own con word (word +
  level//4 vs displayed con), whatever its class. The port
  was corrected to that reading (`effect_source_mods(...,
  level)`, `_con_word`) and reproduced the control resave
  and base slot1; targeted battery 116 tests OK.
  `evidence/rl5-c619-multi-fail-gate-native-20261221.json`
- Iteration 2801 (completed): crafted level-4 save
  (constitution 8, xp 900), both 297 and 381 failing their
  group requirement and passing the level-4 gate arithmetic
  (7+1 and 8+1 <= displayed 10); four readings
  pre-registered. Native sheet (8, 8, 20, 13, 7, 9, 11) in
  sheet order str/con/dex/attn/wis/int/luck as
  (8, 8, 20, 13, 9, 7, 11) tuple - additive and
  single-record readings refuted, worn-only matches
  con/dex/int but is refuted by 2797, and the level//4 gate
  is contradicted (297 at 7+1 <= 10 yet excluded). A
  level-independent threshold of 12 for 297 (word+5) fits
  all three native points but is itself an inference.
  Separately, attention 13 and wisdom 7 are below the
  port's worn-only 14 and 9: worn effects 8 and 11 did not
  apply at level 4. No port change - correctly, since no
  rule is then validated across all points.
  `evidence/rl5-c619-additivity-leg-refuted-20261221.json`

## Independent check performed

I re-read the three evidence records, both
pre-registrations, the r1 plan, REPORTS, workflow status
(3 counted starts, review pending), the STATE records for
2799-2801, and the port paths `replay/hero_card.py`
(`effect_source_mods`, `_con_word`, `_gated_worn_mods`,
`_displayed_con`) and `replay/save_reader.py`
(`load_hero_effect_mods`). I also re-ran the port's own
readers offline (read-only, no game, no tests) on
`runs/re-2801-crafted-level4.sav` to bind the
attention/wisdom divergence before planning r2:

- Level computes to 4; sheet stats are
  (8, 8, 20, 13, 9, 7, 11) - exactly the native sheet, so
  the divergence is precisely the worn contributions the
  port adds and the native does not: effect 8 (+1
  attention) on worn ref 6 and effect 11 (+2 wisdom) on
  worn ref 76.
- Neither ref is clothing class 12/14, so neither is
  touched by `_gated_worn_mods`; neither has a group
  requirement. Ref 6's con word is 13, ref 76's is 3. A
  word+5 threshold against displayed con 10 excludes ref 6
  (18 > 10) but still includes ref 76 (8 <= 10) - so the
  level-independent reading that fits the three backpack
  points does NOT by itself explain the worn divergence.
  The worn gate and the backpack gate may be one mechanism
  mis-modelled in two places, or two mechanisms; every
  retained gate measurement behind `word + level//4` was
  taken at level 20 (the ac_con frames), where
  `level//4 = 5` is indistinguishable from a constant +5.
  The level term has never been measured at any other
  level. That is the concrete risk r2 exists to retire.
- The port's current `effect_source_mods` includes 297 and
  381 on the 2801 save (`effect_extra [297, 381]` by the
  same reader run), i.e. the shipped rule is wrong on a
  measured native point, not merely unvalidated. It
  matches the level-20 points (2796 control, 2797 probe,
  2800 multi-fail, base slot1) and fails the only level-4
  point read. Keeping it interim is the least-wrong
  option: worn-only is refuted at level 20, word+5 at
  level 4 rests on three points and explains neither worn
  ref 76 nor any inclusion below level 20.

## Qualifications

- Leg (b) stays unobservable: no dexterity/attention
  backpack record in the 24-save population carries a
  sheet-visible row, so the fitted rule's extrapolation to
  those families remains unmeasured and earns no native
  load in r2 unless the offline binding finds a
  sheet-visible staging (none is recorded).
- Crafted sheet constitution/xp and file-edited placements
  are artificial, not admitted game states. One native
  load per leg; sheet before any save; world clock
  verified from the picker preview, as in 2800-2801.
- PORT_ONLY on the port side throughout; the native
  structure behind the effect source remains
  unidentified and r2 does not re-open a structure hunt,
  the trigger-time question (2790/2786 stand), or the
  class model (exemplar-based; classes 9/15/17 and
  header 8 beyond 918 unmeasured).
- No user action was ever required.

## Cycle disposition

RE-C619 stays OPEN. r1 is superseded by r2 under
`revise_approach`; starts 2799-2801, their reports and
counts are preserved verbatim (archive
`reviews/archive/RE-C619/task-plan-r1.md` and
`iteration-reports-r1.md`); no reporter, no closure, no
rename. N=3 for r2 - a shorter interval for this concrete
risk (the gate's level dependence was assumed from
level-20-only measurements), capped well under the 7
remaining starts: one offline binding across every
retained native point, one-variable-at-a-time native
separating load(s) pre-registered before each load, and
the conditional correction with consumer acceptance merged
into the same pass. Review due after 2804 or earlier on
acceptance or the stop-rule blocker.

## Next coherent outcome (RE-C619 r2/G3, N=3, review baseline 2801)

Bind the sheet-effect gate's level dependence and the worn
rows' application at low level, then correct the port to
the discriminated scope in the same pass:

1. **Offline binding first, before any load.** For every
   retained native point (2796 control, 2797 probe, 2800
   multi-fail, 2801 level-4, base slot1 and the ac_con
   frames), tabulate each worn and backpack record's
   header, con word, group requirement, saved/template
   rows and the port's displayed-stat computation, and
   test the candidate gates against all points at once:
   word+level//4 (current), word+5 level-independent, a
   fixed displayed threshold, and header-scoped variants
   (the gate as measured covers clothing 12/14 for worn
   records; refs 6/76 are header 15). State which records
   each candidate predicts wrongly at which point, with
   denominators; the candidate set that survives is
   pre-registered with full expected sheet tuples for the
   separating settings below. If the binding already
   decides the worn header-15 rows from retained points,
   say so and do not load for them.
2. **One discriminating native load at a time**, settings
   pre-registered before the load, one variable changed
   from the 2801 save: (a) displayed con 11 at level 4
   with 297 bagged and failing - the current gate predicts
   inclusion (7+1 <= 11), word+5/fixed-12 predicts
   exclusion; an inclusion here pins 297's level-4
   threshold at exactly 11, an exclusion refutes the
   current gate outright. (b) Only if (a) leaves the
   threshold or the worn rows live: level 20 at the same
   displayed con 10 as 2801 (level changed, displayed
   unchanged) separates a level-driven worn gate from a
   displayed-driven one for refs 6/76, and displayed 12 at
   level 4 pins word+5's inclusion edge. Sheet captured
   before any save; picker clock verified. No debugger,
   no static re-search, no UI hunt.
3. **Correct only the discriminated scope.** Apply the
   surviving gate to `effect_source_mods` and, only if the
   binding/load implicates it, to `_gated_worn_mods` - one
   rule, no per-reference special cases - then re-pin
   fixtures/tests and execute the saved-view consumer at
   both window sizes on a save where the correction
   changes the sheet, with totals equal to an independent
   `hero_card` call and base slot1 unchanged at level 20.
   If no candidate fits the new point, make no port change
   on that leg, record the blocker verbatim and close the
   leg as a named boundary at the r2 review.

Stop rule unchanged in kind: an unstaged leg or a probe
contradicting every pre-registered hypothesis ends that
leg with no port change. Runtime scope derives afresh
from AGENTS.md and the live STATE mode at begin under
standing authorization; session counts are estimates, not
authorization.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
