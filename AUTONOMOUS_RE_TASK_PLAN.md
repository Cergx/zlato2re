<!-- re-plan {"cycle_id":"RE-C622","revision":1,"status":"active","type":"runtime capture of the sheet object at modifier-manager entry + conditional writer watch + offline replay gate + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2818,"review_baseline":2818,"N":6,"latest_review":"reviews/review-RE-C621-r2.md","cycle_hard_max":10,"next_iteration":2819,"review_by_iteration":2825,"review_by_exclusive":true,"review_due_after_iteration":2824,"planned_game_sessions":3,"game_sessions_max":6} -->
# RE-C622 r1/G3 - Capture the sheet object at runtime, then bind or close the level leg

[Review C621 r2](reviews/review-RE-C621-r2.md) · [C621 closure](reviews/archive/RE-C621/closure.json) · [C621 r2 final plan](reviews/archive/RE-C621/task-plan-r2.md) · [C621 r2 reports](reviews/archive/RE-C621/iteration-reports-r2.md) · [Review C621 r1](reviews/review-RE-C621-r1.md) · [C620 closure](reviews/archive/RE-C620/closure.json)

**RE-C621 closed PARTIAL at eight starts (2811-2818) under
its pre-committed hard close rule; outcome NOT met.** The
anchored static census identified the modifier admission
predicate FUN_1400dec0 and proved its context is the sheet
object itself, bound the predicate's float globals (1.0f /
0.0f, so sheet +0x3c is a float state, not a level) and the
record container layout (sheet +0x44 array base, +0x48
count, +0x4c active mask, stride 0x14, record[0] = modifier
id) - but the record appender, the writers of sheet
+0x2c/+0x30/+0x3c and the FUN_14007e20 cache provider stay
unidentified. Every executed static route to those writers
proved non-class-anchoring: the displacement censuses peak
in other classes (FUN_1400ffd4 dereferences +0x48 as a
pointer while the sheet +0x48 is a count; the retained 2815
log lists 459 hits for displacement 0x3c), and the nineteen
getter addresses occur zero times as dwords in all three
modules under a firing positive control, so no static
vtable stores them. No classified path reproduces the
retained readouts, the offline replay gate was never
reached, no load ran, and no port change was made: the
word + level//4 rule is unchanged since 2800, matches every
level-20 point, and stays contradicted below level 20; the
per-record level requirement (req(76)=19, req(297)=20,
req(6) in [5,10]) stays an unbound inference and the native
effect-source structure stays unidentified. Recorded
qualifications from the r2 review: A3 was not executed as a
separate static slice (its vtable route is the route found
negative), and 2818's dword scan script was not retained
(accepted within its stated scope under a firing control).
C622 selects a new evidence type - runtime capture of the
sheet object at modifier-manager entry - not a third census
slice. The static census routes executed in C621 are closed
and are not repeated here.

## Outcome

One bounded pass: capture the sheet object where the
predicate actually runs, replay any captured candidate
against every retained point, and only then correct if a
mechanism binds.

- **Anchor first, with a positive control.** Using the
  established breakpoint-observer pattern, capture the
  sheet object at FUN_14007fb0 entry (ECX=this, requested
  modifier id) on a disposable base-slot1 load. Verify the
  captured object against C621's bound layout (+0x44
  array, +0x48 count, +0x4c mask, stride 0x14) and that
  the record array and the 0x47 cached dwords at +0x50
  are readable. A capture that cannot anchor after
  bounded harness repairs within the start is recorded
  verbatim as the blocker - no invented second route, no
  broad memory scan, no static census re-run.
- **Capture operands and records across the retained
  points.** At manager/predicate calls on base slot1
  (level 20), a crafted level-4 save (all records
  excluded) and a crafted level-19 split save (worn 76
  applied, bag 297 not), capture sheet +0x2c/+0x30
  (the window pair), +0x3c (the float), the full record
  array (id, value, flags, window per record) and the
  active mask, joined by call order to the requested
  modifier ids. Classify the container source
  observationally by joining captured records to the
  same save's worn/backpack/status lists (ids and
  values), and read the +0x50 cached base dwords on the
  anchored object - the provider question answered
  observationally, since the cached values are present
  whether or not any path there filters item effects.
- **Writers, only on the anchored object.** If the
  captures show the operands or the record array are
  the discriminating quantities between the level
  points, hardware-write-watch sheet +0x2c/+0x30/+0x3c
  and the +0x44 record array during load/reload on the
  level-4 and level-20 saves (the established sheet-
  load route), capturing writer EIP/stack and values.
  A failed watch anchor is recorded as the boundary;
  no escalation beyond the anchored object, no
  debugger/memory route beyond the established
  breakpoint-observer pattern.
- **Replay gate.** A reader counts as identified only
  if the captured path (operand semantics, record
  source, admission compares) reproduces every retained
  readout - worn 6 applied from level 10, worn 76 first
  at 19, bag 297 only at 20, all excluded at level 4
  (2800-2808 readouts), the 2796/2797 level-20 controls,
  and base slot1 at level 20 - verified by offline
  replay over the retained sheet tuples together with
  the captured operand/record values at the matching
  points, not by resemblance. Rival readings are named
  with the discriminating record/staging, if any, and
  expected sheet tuples pre-registered before any
  further load. At most one additional discriminating
  native load, only if the replay leaves bound rival
  readings that disagree about a record's application
  or a staging of one. No level-only sweep on refs
  6/76/297 (thresholds settled under the inference;
  re-measuring binds nothing), no wear-check static
  re-search (2790 stands), no UI hunt (2786 stands);
  trigger time (2786/2790/2796) is not re-opened.
- **Correct only the bound mechanism.** If a reader
  binds - captured at runtime, fits every retained
  point offline, and confirmed by the additional load
  where a load was needed - apply it as one rule over
  record fields in `effect_source_mods`, and in the
  worn-row application only where implicated: no
  per-reference constants and no bracket/threshold
  table for refs 6/76/297. The clothing load-time
  relocation gate (`_gated_worn_mods`, word + level//4
  against the ac_con frames) is a separate measured
  check and stays unchanged unless the capture
  implicates it. A worn-side-only binding corrects the
  worn side only; the bag side keeps its current form,
  labelled, until its con conjunct (word+5 vs
  displayed>=12, indistinguishable in the corpus) is
  discriminated. Re-pin affected fixtures/tests and
  execute the saved-view consumer at both window sizes
  on a save where the correction changes the sheet:
  totals equal an independent `hero_card` call, base
  slot1 at level 20 unchanged. If the completed
  runtime capture binds nothing fitting all points, or
  the anchor/watch fails as above, make no port change
  on that leg; request early review so the C622 review
  closes C622 PARTIAL as a boundary - no further method
  slice on this leg without a new evidence type named
  by that review. The file-group worn/backpack lists
  and the load-time relocation stay unchanged in every
  outcome. A mechanism bound but not yet corrected
  inside C622 becomes the successor outcome on the
  cited binding evidence, not a renamed capture.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Stage any crafted saves under
   `runs/<id>/` only. Runtime scope derives afresh
   from AGENTS.md and the live STATE mode at `begin`
   under standing authorization, not inherited from
   any earlier session; the game-session counts below
   are a work estimate, not the authorization. If the
   live mode at `begin` forbids the native route,
   record the blocker and finish any static leg
   already captured rather than launching anyway.
2. Anchor capture with positive control (expected
   first start), then the level-20/4/19 captures and
   records join. Each capture recorded with its
   breakpoint, object address (run-local only), call
   order, operand/record values and save identity in
   the evidence record; addresses never identify an
   object across runs.
3. Conditional writer watch on the anchored object;
   offline replay of any candidate path against every
   retained point; rival readings named with the
   discriminating record/staging, if any, and expected
   sheet tuples pre-registered before any load.
4. Conditional merged load + correction + consumer
   acceptance (step "Correct only the bound
   mechanism"). Request early review on acceptance
   (bound, corrected, verified) or on the
   completed-negative capture blocker; unused starts
   are not spent once either is reached, and are
   surrendered at closure, not transferred.

## Verification and limits

Focused checks (only if the port changes):
`python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet
reader changes (`test_effect_rows.py` if the gate
reader changes). If no port change: the capture
record and observer output named in the evidence
record, `python tools/validate_evidence.py`, and
workflow status.

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY
hidden-Tk sampling on the port side. Runtime-captured
operand/record values are native observations for the
captured saves only; a mechanism counts as bound only
through the replay gate over every retained point.
G3 remains PARTIAL after this cycle in every outcome:
trigger time stays a named boundary, the native
structure behind the effect rule stays unidentified
unless a bound reader is also shown to be the native
aggregation input, the class model stays exemplar-based
(packer code not recovered in C616), classes 9/15/17 and
header 8 beyond 918 stay unmeasured and out of scope,
the companion bindings are read from no field,
equip/use beyond the measured transfer/swap remains
open, leg (a) (passing backpack wearables do not
contribute, decided in 2799) and leg (b)
(dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as C619 closed
them, and the bag con conjunct stays unresolved unless
the capture discriminates it. C621's static census
routes (displacement censuses, vtable dword run) are
closed and are not re-entered here; C620's recorded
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

Cycle baseline **2818**; review baseline **2818**
(the factual STATE high-water at this transition;
RE-C621 closed at eight starts, its two unused ceiling
starts surrendered with that cycle and not transferred
here). N = **6**, the default for a new ordinary
interval (capped by the remaining starts under the
hard maximum of 10 in this fresh cycle). First
possible start **2819**; review due when the sixth
start above 2818 is consumed (2824) or earlier on
acceptance or on the completed-negative capture
blocker. At that review the cycle closes honestly in
every outcome; unused starts are surrendered, not
transferred to a successor.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
