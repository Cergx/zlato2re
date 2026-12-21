# Review RE-C619 r2 - executed as planned, outcome NOT met: the level-10 split refutes every sole gate; in-cycle revision to r3 (2802-2804; 3 of 3 interval starts used, 6 of 10 cycle starts consumed)

**Verdict: ACCEPT 2802-2804 as executed and recorded, but the r2
outcome is NOT met. Decide `revise_approach`: keep RE-C619 open
as r3 (same cycle, same outcome - bind what admits a record to
the sheet at low level, correct the port only to the
discriminated scope), preserving starts 2799-2804. The r2 work
did its job: it refuted the remaining sole-gate candidates and
produced a new, named hypothesis shape (a per-record level
requirement). Closing now would rename the same unresolved
edge to escape the interval and reset the hard-max accounting
for the identical outcome; 4 starts remain, and a concrete
discriminating route (offline raw-record field hunt, then one
pre-registered load at a level the hunt chooses) exists that
is not another level sweep. If that route finds no field and
the load contradicts every pre-registered reading, r3 closes
the leg as a named boundary and the cycle PARTIAL at its
review - unused starts are not spent manufacturing work. G3
stays PARTIAL. The port's current rule stays in place
interim, labelled contradicted at low level: it matches every
level-20 point, no candidate now fits all points, and swapping
to word+5 would fix the level-4 bag points while breaking the
level-10 bag point and still including worn ref 76 at level 4.**

## What is actually achieved (r2 interval)

- Iteration 2802 (completed): offline binding across every
  retained native point (`runs/re-2802/binding.py`,
  `evidence/rl5-c619-gate-binding-offline-20261221.json`).
  Bag side: word+level//4 refuted (2801), group-need refuted
  (2796/2797), word+5 / displayed>=12 / need-level//4 fit.
  Worn side: every con-word candidate refuted - ref 76
  (word 3) applied at displayed 10 at level 20 and not at
  displayed 10 at level 4; ref 6 (word 13) applied at
  displayed 12. No single gate fits both sides. L1
  (con 11, level 4) pre-registered with four expected tuples.
- Iteration 2803 (completed): L1 native load read exactly the
  pre-registered "worn excluded, word+5 or displayed>=12"
  tuple (8, 11, 20, 13, 7, 9, 11).
  `evidence/rl5-c619-l1-native-load-20261221.json`
  need-level//4 refuted (381: dexterity 22 predicted, 20
  read); worn-applied readings refuted (con 13 / attention
  14 / wisdom 9 predicted); worn 6/76 excluded a second time
  at level 4. Bag gate narrowed to {word+5, displayed>=12}.
- Iteration 2804 (completed): L10 native load (con 10,
  level 10) read (8, 12, 20, 14, 7, 9, 11).
  `evidence/rl5-c619-l10-split-20261221.json` Ref 6 applied
  (saved rows con+2/attention+1: sheet con 12, attention
  14); ref 76 (template wisdom+2) did not (wisdom 7); bag
  297 (word 7, need 13) did not (intelligence 9). At level
  20 and displayed con 12 all three contributed (2796
  control). Both pre-registered single-threshold readings
  refuted.

## Independent check performed

I re-read the three r2 evidence records, both
pre-registrations, `runs/re-2802/binding.py`, the r2 plan,
REPORTS (starts 2799-2804, all completed), workflow status
(6 counted starts, review pending), and the port paths
`replay/hero_card.py` (`effect_source_mods`, `_con_word`,
`_displayed_con`, `_gated_worn_mods`, `_template_rows`) and
`replay/save_reader.py` (`load_hero_effect_mods`). I re-ran
the binding offline (read-only) - it reproduces the 2802
table exactly - and evaluated the 2804 point under the
binding's own displayed-con definition, which the native
sheet corroborates (sheet con 12 = sheet 10 + ref 6's +2):

- **2804 refutes both surviving bag candidates as sole
  gates.** Bag 297 at level 10, displayed 12: word+5
  predicts inclusion (12 >= 7+5) and displayed>=12 predicts
  inclusion; natively excluded. At 2796 (level 20, displayed
  12) the same record applied. Same displayed con, different
  level, opposite outcome - and no tolerated level term
  repairs word-based forms (word+level//4 already refuted at
  2801/2803; a term fitting level 10 exclusion, >= 6, breaks
  the level-20 inclusion, <= 5). The bag gate therefore
  needs a level-shaped conjunct, not a sole con threshold.
- **The worn split at one level refutes a single level
  threshold too:** ref 6 in, ref 76 out at level 10; both
  out at level 4; both in at level 20. The shape fitting
  every worn and bag point is a **per-record level
  requirement**: alone for worn refs 6/76 (no group
  requirement, requirements None), conjoined with the con
  gate for bag 297 (excluded at level 20/displayed 3 by the
  con side at 2800, at level 10/displayed 12 by the level
  side at 2804, included at level 20/displayed 12 at 2796).
  Brackets: req(6) in [5,10], req(76) in [11,20],
  req(297) in [11,20]. This is an inference from the
  brackets, not a bound field: the parsed item stats for
  refs 6/76/297/381/265 expose no level field (keys checked
  directly; needs, words and template rows as recorded), and
  a saved-vs-template source difference (6 falls back to
  saved rows, 76 uses template rows) is a named confound the
  brackets alone do not discriminate - only a record whose
  level bracket and source type cross separates them.
- **The shipped rule is wrong on measured low-level points,
  in both directions of the r2 plan's interim labelling.**
  Offline, `effect_source_mods` on the 2804 save includes
  refs 76 and 297 (native: neither); on the L1 save it
  includes worn 6/76 (native: neither). It still matches
  every level-20 point (2796 control, 2797 probe, 2800,
  base slot1). No replacement candidate fits all points, so
  no interim swap is made.

## Qualifications

- Leg (a) (passing backpack wearables do not contribute)
  and leg (b) (non-constitution failing records are
  sheet-vacuous across 24 saves - unobservable boundary)
  stand as decided in r1; r2 did not re-open them.
- Crafted sheet constitution/xp and file-edited saves are
  artificial, not admitted game states. One native load per
  leg; sheet before any save; picker clock verified.
- PORT_ONLY on the port side; the native structure behind
  the effect rule stays unidentified. r3 does not re-open a
  wear-check static search (2790 stands), the trigger-time
  question (2786 stands), or the class model (exemplar-based;
  classes 9/15/17 and header 8 beyond 918 unmeasured). The
  r3 field hunt is bounded to raw template/saved record
  bytes for the named refs - a data-field question, not a
  renewed code search.
- No user action was ever required.

## Cycle disposition

RE-C619 stays OPEN. r2 is superseded by r3 under
`revise_approach`; starts 2799-2804, their reports and
counts are preserved verbatim (archives
`reviews/archive/RE-C619/task-plan-r2.md` and
`iteration-reports-r2.md`); no reporter, no closure, no
rename. N=4 for r3 - all remaining starts under the hard
maximum (6 consumed, 4 left), for the concrete risk that
the per-record level field may not exist in the parsed or
raw record data and the discriminating load may contradict
every reading; review early on acceptance or the stop-rule
blocker, and at hard-max proximity the cycle closes honestly
rather than extending.

## Next coherent outcome (RE-C619 r3/G3, N=4, review baseline 2804)

Bind the per-record level mechanism (or close the leg as a
boundary), then correct the port only to the discriminated
scope in the same pass:

1. **Offline field hunt first, before any load.** For refs
   6/76 (worn, brackets [5,10]/[11,20]) and 297/265/381
   (bag controls), inspect the raw `items.pak` template
   record bytes and the records' saved bytes in the crafted
   saves for a field correlating with the brackets -
   including fields the current parser does not expose.
   In the same pass, enumerate clothing templates
   (headers 11-14) that could separate word+5 from
   displayed>=12 inside the level-20 inclusion zone (a bag
   record with word+5 > displayed >= 12 while failing its
   group need), so the con side is decided by data if such
   a record is stageable. Pre-register every candidate
   field/mechanism with full expected sheet tuples before
   any load. If no field candidate survives the brackets,
   record that verbatim - the load in step 2 then tests
   level brackets only, and no port correction is promised.
2. **One discriminating native load**, level chosen from the
   step-1 candidates before the load (a level separating
   candidate fields' predicted thresholds; if no field, the
   bracket midpoint level 15 on the 2804 base, one variable
   changed). Predictions written before the load must cover
   every live reading: per-record level requirement
   (conjoined con gate on the bag side), saved-vs-template
   source gating, and any field candidate from step 1. A
   76/297 split at the chosen level confirms distinct
   per-record thresholds even without a field. Sheet before
   any save; picker clock verified. A second load is allowed
   only if the first splits live readings that a different
   single level separates - not to sweep thresholds for
   their own sake. No debugger/memory escalation, no
   wear-check static re-search, no UI hunt.
3. **Correct only the discriminated scope.** If a mechanism
   is bound (field found and load-confirmed), apply it as
   one rule over record fields in `effect_source_mods` and
   the worn-row application where implicated - no
   per-reference special cases, no bracket constants for
   refs 6/76/297 - re-pin fixtures/tests and execute the
   saved-view consumer at both window sizes on a save where
   the correction changes the sheet, base level-20 sheets
   unchanged. If no candidate fits the new point, make no
   port change, record the blocker verbatim and close the
   leg as a named boundary at the r3 review.

Stop rule unchanged in kind: an unstaged leg or a probe
contradicting every pre-registered hypothesis ends that leg
with no port change. Runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin under standing
authorization; session counts are estimates, not
authorization.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
