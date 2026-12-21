<!-- re-plan {"cycle_id":"RE-C622","revision":2,"status":"active","type":"writer watch on the anchored sheet-object record array + writer classification + offline replay gate + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2818,"review_baseline":2824,"N":4,"latest_review":"reviews/review-RE-C622-r1.md","cycle_hard_max":10,"next_iteration":2825,"review_by_iteration":2829,"review_by_exclusive":true,"review_due_after_iteration":2828,"planned_game_sessions":3,"game_sessions_max":4} -->
# RE-C622 r2/G3 - Watch who populates the record list, then bind or close the level leg at the hard maximum

[Review C622 r1](reviews/review-RE-C622-r1.md) · [C622 r1 final plan](reviews/archive/RE-C622/task-plan-r1.md) · [C622 r1 reports](reviews/archive/RE-C622/iteration-reports-r1.md) · [C622 r1 revision record](reviews/archive/RE-C622/revision-r1-to-r2.json) · [Review C621 r2](reviews/review-RE-C621-r2.md) · [C621 closure](reviews/archive/RE-C621/closure.json)

**RE-C622 r1 executed its capture legs (2819-2824) but its
outcome is NOT met; this revision extends the same cycle,
same outcome and same approach to the hard-max remainder.**
2821 anchored the sheet object at FUN_14007fb0 entry on
base slot1 (the C621 layout reads; base values match the
requested stat's sheet dword). Its first reading -
sheet +0x2c = 20 as the hero level - was withdrawn in its
own corrections entry and refuted at 2822: at level 4 the
operands read 21/20/~0.9f vs 20/57/1.0f at level 20, and at
level 19 they read 21/20/~0.9f again (L4 and L19 share a
save clock), so +0x2c/+0x30/+0x3c are clock/phase state,
not level. What changes with level is the record-list
population: count 30 at level 20, 20 at levels 4 and 19,
with exactly the gated rows absent or present (2822: id
7/8/9/10 rows missing at L4; 2823: ref 6's 7:2/8:1 and ref
76's 11:2 present at L19, ref 297's 9:2 absent). The
inferred per-record thresholds are therefore reproduced
in the population, but the appender and its exclusion
check stay unlocated. 2824's join at L19 (after its own
sign-error fix) classifies the 20 live records: 13
worn-explained, 4 ambiguous between worn and backpack
items, 1 real-but-neither (15:50, ref 76's template row
with flags 68, dropped by the port's template filter and
changing no sheet value), 2 stale; nothing uniquely from
the backpack. No mechanism was bound, no replay gate in
the plan's sense was passed, and no port change was made:
the word + level//4 rule is unchanged since 2800, matches
every level-20 point, and stays contradicted below level
20. Recorded qualifications from the r1 review: the L20
raw hit log was overwritten when 2822 reused the observer
directory (L20 values survive in the 2821 evidence record;
r2 uses a fresh observer directory per capture), and the
pending-review reason's "N=4 starts (2821-2824)" counts
only the capture starts - all six starts 2819-2824 count
and are preserved. The r1 plan made the writer watch
conditional on the captures showing a discriminating
quantity; the record array proved to be that quantity,
and the watch is unattempted, so this revision executes
it as the primary leg instead of certifying a negative
that was not run.

## Outcome

One bounded pass to the hard maximum: watch the anchored
record array being populated, classify the writer, replay
against every retained point, and correct only a bound
mechanism. At the r2 review (after 2828, or earlier on
acceptance or on the completed writer-watch negative)
RE-C622 closes honestly in every outcome - no further
interval is possible inside this cycle.

- **Writer watch on the anchored object, with a firing
  positive control.** Hardware-write-watch the sheet
  object's record array (the +0x44 array and its +0x48
  count) during load/reload population on the crafted
  level-4 save and base level-20 (the established
  sheet-load route), capturing writer EIP/stack and
  values per appended record. The watch must first
  demonstrate a firing control write - a real population
  write on reload - before any zero is evidence; a watch
  with no firing control is an anchor failure, recorded
  verbatim, not a negative result. Discriminating
  questions the watch answers: are the id 7/8/9/10/11
  rows appended conditionally, from which caller and
  container path (this also attributes the 4 ambiguous
  join records to worn vs backpack by caller, which
  value alone cannot), and what quantity does the
  appending compare against. Sheet +0x2c/+0x30/+0x3c
  are watched only if the array-watch evidence
  implicates them - they are clock/phase state, shown
  identical at L4/L19. Fresh observer directory per
  capture (2822's reuse overwrote the L20 log). A failed
  watch anchor after bounded harness repair within its
  start is the boundary: no escalation beyond the
  anchored object, no broad memory scan, no debugger/
  memory route beyond the established breakpoint-
  observer pattern, no static census re-run - C621's
  executed static routes (displacement censuses, vtable
  dword run) stay closed and are not repeated.
- **Classify the captured writer.** The writer EIP is a
  stable code identity, unlike the run-local object
  address: list that function and its callers and name
  every compare against hero level, item/record fields
  and container source, with the row source (saved
  records, template rows, status/containers) it reads.
  This is not a third census slice: the C621 censuses
  lacked a class anchor, the watch supplies one.
- **Replay gate.** A mechanism counts as identified only
  if the captured writer path (its compare, its row
  source, its container) reproduces every retained
  readout offline - worn 6 applied from level 10, worn
  76 first at 19, bag 297 only at 20, all excluded at
  level 4 (2800-2808 readouts), the 2796/2797 level-20
  controls, base slot1 at level 20, and the captured
  L4/L19/L20 populations (2819-2824) - verified over the
  retained sheet tuples together with the captured
  operand/record values, not by resemblance. Rival
  readings are named with the discriminating
  record/staging, if any, their expected sheet tuples
  pre-registered before any further load. At most one
  additional discriminating native load, only if bound
  rivals survive that disagree about a record's
  application or a staging of one. No level-only sweep
  on refs 6/76/297, no wear-check static re-search
  (2790 stands), no UI hunt (2786 stands); trigger time
  (2786/2790/2796) is not re-opened.
- **Correct only the bound mechanism.** If a mechanism
  binds - captured at runtime, fits every retained
  point offline, confirmed by the additional load where
  a load was needed - apply it as one rule over record
  fields in `effect_source_mods`, and in the worn-row
  application only where implicated: no per-reference
  constants and no bracket/threshold table for refs
  6/76/297. The clothing load-time relocation gate
  (`_gated_worn_mods`, word + level//4 against the
  ac_con frames) is a separate measured check and stays
  unchanged unless the writer evidence implicates it. A
  worn-side-only binding corrects the worn side only;
  the bag side keeps its current form, labelled, until
  its con conjunct (word+5 vs displayed>=12,
  indistinguishable in the corpus) is discriminated.
  The observed 15:50 template-filter divergence changes
  no sheet value and is corrected only if the bound
  mechanism implicates the template filter. Re-pin
  affected fixtures/tests and execute the saved-view
  consumer at both window sizes on a save where the
  correction changes the sheet: totals equal an
  independent `hero_card` call, base slot1 at level 20
  unchanged. If the writer watch anchors and captures
  but no fitting path binds, or the watch anchor fails
  as above, make no port change on that leg; request
  early review so the r2 review closes RE-C622 PARTIAL
  at the hard maximum as a boundary - no further method
  slice on this leg without a new evidence type named
  by that closing review. The file-group worn/backpack
  lists and the load-time relocation stay unchanged in
  every outcome. A mechanism bound but not yet
  corrected inside RE-C622 becomes the successor
  outcome on the cited binding evidence, not a renamed
  capture.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Stage any crafted saves under
   `runs/<id>/` only. Runtime scope derives afresh
   from AGENTS.md and the live STATE mode at `begin`
   under standing authorization, not inherited from
   any earlier session; the game-session counts below
   are a work estimate, not the authorization (planned:
   two writer-watch loads, at most one conditional
   discriminating load). If the live mode at `begin`
   forbids the native route, record the blocker and
   finish any static leg already captured rather than
   launching anyway.
2. Writer watch with firing positive control on the
   anchored record array (level-20 and level-4 loads,
   fresh observer directory each), then static
   classification of the captured writer function(s).
   Each capture recorded with its breakpoint/watch,
   writer EIP/stack, values and save identity in the
   evidence record; object addresses are run-local and
   never identify an object across runs.
3. Offline replay of any captured candidate against
   every retained point; rival readings named with the
   discriminating record/staging, if any, and expected
   sheet tuples pre-registered before any load.
4. Conditional merged load + correction + consumer
   acceptance (step "Correct only the bound
   mechanism"). Request early review on acceptance
   (bound, corrected, verified) or on the completed
   writer-watch negative; unused starts are not spent
   once either is reached, and are surrendered at
   closure, not transferred.

## Verification and limits

Focused checks (only if the port changes):
`python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet
reader changes (`test_effect_rows.py` if the gate
reader changes). If no port change: the capture/watch
record and observer output named in the evidence
record, `python tools/validate_evidence.py`, and
workflow status.

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY
hidden-Tk sampling on the port side. Runtime-captured
operand/record/writer values are native observations
for the captured saves only; a mechanism counts as
bound only through the replay gate over every retained
point. G3 remains PARTIAL after this cycle in every
outcome: trigger time stays a named boundary, the
native structure behind the effect rule stays
unidentified unless a bound writer path is also shown
to be the native aggregation input, the class model
stays exemplar-based (packer code not recovered in
C616), classes 9/15/17 and header 8 beyond 918 stay
unmeasured and out of scope, the companion bindings are
read from no field, equip/use beyond the measured
transfer/swap remains open, leg (a) (passing backpack
wearables do not contribute, decided in 2799) and leg
(b) (dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as C619 closed
them, and the bag con conjunct stays unresolved unless
the writer evidence discriminates it. C621's static
census routes (displacement censuses, vtable dword run)
are closed and are not re-entered here; C620's recorded
qualification stands: the unexecuted large-k formula
space is unclaimed, not negative, and is not re-entered
here.

Withdraw root and children before updates. Runtime
mutations only under `runtime/disposable/work`; staged
saves and run artifacts only under `runs/<id>/`. Verify
focus on the disposable game window before any input;
never input to another window. No authoritative or
legacy writes, no visible-window work outside the
disposable game, no legacy access, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2818** preserved; review baseline
**2824** (the factual STATE high-water at this revision;
starts 2819-2824 belong to r1 of this same cycle and are
preserved, not counted again). N = **4**, the workflow
default min(6, 10 minus all starts in this cycle) - six
starts consumed, four remaining under the hard maximum
of 10. First possible start **2825**; review due when
the fourth start above 2824 is consumed (2828) or
earlier on acceptance or on the completed writer-watch
negative. At that review the cycle is at the hard
maximum and closes honestly in every outcome; unused
starts are surrendered, not transferred to a successor.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
