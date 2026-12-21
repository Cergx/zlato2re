<!-- re-plan {"cycle_id":"RE-C623","revision":1,"status":"active","type":"pre-load writer watch on the anchored sheet-object record array + conditional verified-equip control + writer classification + offline replay gate + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2828,"review_baseline":2828,"N":4,"latest_review":"reviews/review-RE-C622-r2.md","cycle_hard_max":10,"next_iteration":2829,"review_by_iteration":2833,"review_by_exclusive":true,"review_due_after_iteration":2832,"planned_game_sessions":3,"game_sessions_max":4} -->
# RE-C623 r1/G3 - Attach before the load, catch the record-list writer firing, then bind or end the level leg

[Review C622 r2](reviews/review-RE-C622-r2.md) · [C622 closure](reviews/archive/RE-C622/closure.json) · [C622 r2 final plan](reviews/archive/RE-C622/task-plan-r2.md) · [C622 r2 reports](reviews/archive/RE-C622/iteration-reports-r2.md) · [Review C622 r1](reviews/review-RE-C622-r1.md) · [C621 closure](reviews/archive/RE-C621/closure.json)

**RE-C622 closed PARTIAL at the hard maximum (2819-2828);
outcome NOT met in either revision.** r1 anchored the
sheet object at FUN_14007fb0 entry, refuted its own
"+0x2c = level" reading (operands 21/20/~0.9f at L4/L19 vs
20/57/1.0f at L20 - clock/phase state) and reproduced the
per-record thresholds directly in the record-list
population (count 30 at L20 vs 20 at L4/L19, gated rows
exactly absent/present). r2 built the writer-watch mode
and, after a mask-watch control failure at 2826, armed it
correctly on the +0x48 count at 2827 (PUMPWATCH_BOUND
66965552; ARM dr7_after=0xD00014 verified in the retained
log) - and captured no write in the sheet-display window:
the list is populated at load, before the sheet is shown
and outside the attach window the observer used. The 2828
drag mutation attempt equipped nothing (frame-verified
no-op) and is inconclusive, not a negative. No writer was
captured, no mechanism bound, no port change in either
revision: the word + level//4 rule is unchanged since 2800,
matches every level-20 point, and stays contradicted below
level 20; the per-record requirement (req(76)=19,
req(297)=20, req(6) in [5,10]) stays an unbound inference.
Recorded qualifications from the r2 review: 2827 is a
window-scoped negative (armed watchpoint, no firing
write), not the plan's firing-control negative for
load-time population; the L20 raw hit log was overwritten
at 2822 (values survive in the 2821 record). This leg has
consumed 30 starts across C619-C622 with no port change
since 2800, so C623 is shortened to N=4 and bounded to the
one discriminator 2827 itself names: attach *before* the
load. It is the last timing slice on this leg.

## Outcome

One bounded pass: arm the writer watch before the load
populates the record list, capture the writer with a
firing control, replay against every retained point, and
correct only a bound mechanism. Review is due after the
fourth start (2832) or earlier on acceptance, on a
firing-control pre-load negative, or on a bind-timing /
control failure; RE-C623 closes honestly at that review in
every outcome.

- **Pre-load attach writer watch, with a firing control.**
  Attach the established breakpoint observer *before* the
  save load (menu / before slot selection; fresh observer
  directory per capture) on the base level-20 load and the
  crafted level-4 load. Bind the +0x48 count watch at the
  earliest anchored entry hit that yields the sheet object
  (manager entry FUN_14007fb0 ECX, or the cache-reload
  entry FUN_14007e20 if it provides the same object
  earlier), recording the count value at bind vs the final
  count so bind-before-population is proven from the log,
  not assumed. The firing control is a real PUMPWRITE
  during the L20 load - the population write itself; a
  watch window with no firing control is an anchor/timing
  failure recorded verbatim, and its zero is evidence of
  nothing. Capture writer EIP/stack and values per write
  in the load window: are the id 7/8/9/10/11 rows appended
  conditionally, from which caller/container path (this
  also attributes the 4 ambiguous L19 join records to worn
  vs backpack by caller), and what quantity does the
  appending compare against. Sheet +0x2c/+0x30/+0x3c are
  watched only if the array-watch evidence implicates them
  - they are clock/phase state, shown identical at L4/L19.
  No broad memory scan, no debugger/memory route beyond
  the established breakpoint-observer pattern, no static
  census or formula re-run: C620's formula hunts and C621's
  displacement/vtable censuses stay closed.
- **Conditional verified-equip mutation control.** Only if
  the pre-load bind proves too late (first bind already at
  the final count, no writes captured): one in-process
  equip attempt on a pre-registered ordinary unpaired
  backpack record (not a paired/cursed record; the 2828
  drag attempt is not repeated),
  gated on *verified* equip - inventory frame differs and
  a re-read or save diff confirms the group/count change -
  before any watch interpretation. Verified equip plus
  PUMPWRITE captures the writer; verified equip with no
  write is a completed negative for mutation-time rebuild;
  an unverified equip is inconclusive and ends the leg.
- **Classify the captured writer.** The writer EIP is a
  stable code identity, unlike the run-local object
  address: read that function and its callers statically
  and name every compare against hero level, item/record
  fields and container source, with the row source (saved
  records, template rows, status/containers) it reads.
- **Replay gate.** A mechanism counts as identified only
  if the captured writer path reproduces every retained
  readout offline - worn 6 applied from level 10, worn 76
  first at 19, bag 297 only at 20, all excluded at level 4
  (2800-2808 readouts), the 2796/2797 level-20 controls,
  base slot1 at level 20, and the captured L4/L19/L20
  populations (2819-2824) - verified over the retained
  sheet tuples together with the captured record values,
  not by resemblance. Rival readings are named with the
  discriminating record/staging, if any, their expected
  sheet tuples pre-registered before any further load. At
  most one additional discriminating native load, only if
  bound rivals survive that disagree about a record's
  application or a staging of one. No level-only sweep on
  refs 6/76/297, no wear-check static re-search (2790
  stands), no UI hunt (2786 stands); trigger time
  (2786/2790/2796) is not re-opened.
- **Correct only the bound mechanism.** If a mechanism
  binds - captured at runtime with a firing control, fits
  every retained point offline, confirmed by the additional
  load where a load was needed - apply it as one rule over
  record fields in `effect_source_mods`, and in the worn-row
  application only where implicated: no per-reference
  constants and no bracket/threshold table for refs
  6/76/297. The clothing load-time relocation gate
  (`_gated_worn_mods`, word + level//4 against the ac_con
  frames) is a separate measured check and stays unchanged
  unless the writer evidence implicates it. A worn-side-only
  binding corrects the worn side only; the bag side keeps
  its current form, labelled, until its con conjunct
  (word+5 vs displayed>=12, indistinguishable in the corpus)
  is discriminated. The observed 15:50 template-filter
  divergence changes no sheet value and is corrected only
  if the bound mechanism implicates the template filter.
  Re-pin affected fixtures/tests and execute the saved-view
  consumer at both window sizes on a save where the
  correction changes the sheet: totals equal an independent
  `hero_card` call, base slot1 at level 20 unchanged. If
  the pre-load watch fires its control and captures a
  writer that binds nothing fitting all points, or the
  timing/control route fails as above (bind too late with
  no verified-equip route, or no firing control), make no
  port change on that leg and request early review so the
  review closes RE-C623 PARTIAL as a boundary - and this
  leg ends: no further method slice on it without a
  genuinely new evidence type named by that closing review
  (for example a statically identified appender anchor from
  a different structure, or a verified-equip mutation route
  this cycle did not reach). The file-group worn/backpack
  lists and the load-time relocation stay unchanged in
  every outcome. A mechanism bound but not yet corrected
  inside RE-C623 becomes the successor outcome on the cited
  binding evidence, not a renamed capture.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Stage any crafted saves under
   `runs/<id>/` only. Runtime scope derives afresh
   from AGENTS.md and the live STATE mode at `begin`
   under standing authorization, not inherited from
   any earlier session; the game-session counts below
   are a work estimate, not the authorization (planned:
   two pre-load writer-watch loads, at most one conditional
   discriminating load). If the live mode at `begin`
   forbids the native route, record the blocker and finish
   any static leg already captured rather than launching
   anyway.
2. Pre-load writer watch with firing positive control on
   the anchored record array (level-20 and level-4 loads,
   fresh observer directory each; bind count vs final count
   logged), then the conditional verified-equip control
   only if the bind proves too late, then static
   classification of any captured writer function(s).
   Each capture recorded with its breakpoint/watch, writer
   EIP/stack, values and save identity in the evidence
   record; object addresses are run-local and never
   identify an object across runs.
3. Offline replay of any captured candidate against
   every retained point; rival readings named with the
   discriminating record/staging, if any, and expected
   sheet tuples pre-registered before any load.
4. Conditional merged load + correction + consumer
   acceptance (step "Correct only the bound mechanism").
   Request early review on acceptance (bound, corrected,
   verified), on a firing-control pre-load negative, or on
   the timing/control failure; unused starts are not spent
   once either is reached, and are surrendered at closure,
   not transferred.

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
record/writer values are native observations for the
captured saves only; a mechanism counts as bound only
through the replay gate over every retained point. G3
remains PARTIAL after this cycle in every outcome: trigger
time stays a named boundary, the native structure behind
the effect rule stays unidentified unless a bound writer
path is also shown to be the native aggregation input, the
class model stays exemplar-based (packer code not recovered
in C616), classes 9/15/17 and header 8 beyond 918 stay
unmeasured and out of scope, the companion bindings are
read from no field, equip/use beyond the measured
transfer/swap remains open, leg (a) (passing backpack
wearables do not contribute, decided in 2799) and leg (b)
(dexterity/attention failing backpack records sheet-vacuous
in all 24 saves) stay as C619 closed them, and the bag con
conjunct stays unresolved unless the writer evidence
discriminates it. C620's formula hunts and C621's static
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

Cycle baseline **2828** (RE-C622 closed at ten starts; its
ceiling was reached, nothing transferred). Review baseline
**2828** (the factual STATE high-water at this transition).
N = **4**, shortened from the workflow default of 6 for a
specific risk: this leg has consumed 30 starts across
C619-C622 with no port change since 2800, and the only
unrun discriminator is attach timing - four starts bound
the build/attach repair, the two pre-load loads and the
conditional classify/replay/correct pass, with early
review on acceptance or on the completed timing outcome.
First possible start **2829**; review due when the fourth
start above 2828 is consumed (2832) or earlier on
acceptance, on the firing-control pre-load negative, or on
the timing/control failure. At that review RE-C623 closes
honestly in every outcome; unused starts are surrendered,
not transferred to a successor.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
