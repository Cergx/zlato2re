<!-- re-plan {"cycle_id":"RE-C621","revision":1,"status":"active","type":"static identification of the native sheet-effect aggregation reader + conditional discriminating load + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2810,"review_baseline":2810,"N":4,"latest_review":"reviews/review-RE-C620-r2.md","cycle_hard_max":10,"next_iteration":2811,"review_by_iteration":2815,"review_by_exclusive":true,"review_due_after_iteration":2814,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C621 r1/G3 - Identify the native aggregation reader, then bind or close the level leg

[Review C620 r2](reviews/review-RE-C620-r2.md) · [C620 closure](reviews/archive/RE-C620/closure.json) · [C620 r2 final plan](reviews/archive/RE-C620/task-plan-r2.md) · [C620 r2 reports](reviews/archive/RE-C620/iteration-reports-r2.md) · [C619 closure](reviews/archive/RE-C619/closure.json)

**RE-C620 closed PARTIAL at two starts (2809-2810).** r1
(2809) tested parsed template fields, saved-side
sub-dword alignments and single-feature formulas -
negative in that scope. r2 (2810) completed the raw
`items.pak` template bytes at byte/short/dword alignment
(155-byte common length; 76 bytes of native property
words; zero bracketing positions) and bounded two-feature
formulas over eleven features (zero survivors), so no
candidate predicted a fourth record and no load was
possible. No port change in either revision. The r2
review records one qualification plainly: the executed
formula bounds (k in {2,3,5,10}, b in [-10,10], threshold
fit) are narrower than the r2 plan text (k<=2000,
b in [-20,20], every retained point), and the closure
rests on the executed negative plus the plan's
fourth-record rule, not on plan-bounds exhaustiveness.
The data-hunt population - record bytes and exposed
quantities - is exhausted in its executed scopes and is
not re-hunted here. The per-record level requirement
(req(76)=19, req(297)=20, req(6) in [5,10]) stays an
unbound inference, the native structure behind the
effect rule stays unidentified, and the interim port
rule (word + level//4) stays contradicted below level
20. This cycle selects the new evidence type the r2
plan named: static identification of the native reader
that aggregates the sheet-effect input.

## Outcome

One coherent pass: identify the aggregation reader
statically from anchored positive controls, take at most
one discriminating native load only if rival readings
survive that identification, and merge the correction
with consumer acceptance only if a mechanism binds.

- **Anchored static census first, before any load.**
  Positive controls (already mapped; re-read and reuse,
  do not re-search as a wear check): the Server modifier
  manager FUN_14007fb0 and its ctx-list filtered merge
  FUN_14050dd0 (status records), the sheet getter family
  (FUN_1400d610 and peers, reached via FUN_14007e20
  reload), and the BT_HERO paths from 2789/2790 (loader
  FUN_1403210c with FUN_140588c8, worn-container
  serializer FUN_1401ec40). Census the aggregation paths
  that consume worn/backpack containers and classify
  each in the evidence record: container source (worn,
  backpack, both), row source (saved records, template
  rows, ctx/status list), and every compare against
  hero level or a constitution word, with caller paths.
  A reader is identified only if a classified path's
  compares can reproduce every retained readout - worn
  6 applied from level 10, worn 76 first at 19, bag 297
  only at 20, all excluded at level 4 (2800-2808
  readouts), the 2796/2797 level-20 controls, and base
  slot1 at level 20 - verified by offline replay over
  the retained sheet tuples, not by resemblance. The
  2790 seven-offset wear-check census stands and is not
  repeated; this census is anchored at the aggregation
  machinery, a different question. If the anchored
  census finds no further aggregation reader, or no
  classified path fits all retained points, record that
  verbatim and apply the stop rule below without
  loading.
- **At most one discriminating native load**, and only
  if the census leaves rival readings that a load can
  separate (candidate readers disagreeing about a
  record's application, or about a staging of one):
  predictions for every live reading written before the
  load, one variable changed, sheet captured after load
  and before any save, picker world clock verified by
  the established method. No further level-only sweep
  on refs 6/76/297: the thresholds are settled under
  the inference and re-measuring them binds nothing.
  No debugger/memory escalation beyond the established
  sheet-load route, no wear-check static re-search
  (2790 stands), no UI hunt (2786 stands); trigger time
  is not re-opened.
- **Correct only the bound mechanism.** If a reader
  binds - identified statically, fits every retained
  point offline, and confirmed by the load where a load
  was needed - apply it as one rule over record fields
  in `effect_source_mods`, and in the worn-row
  application only where implicated: no per-reference
  constants and no bracket/threshold table for refs
  6/76/297. The clothing load-time relocation gate
  (`_gated_worn_mods`, word + level//4 against the
  ac_con frames) is a separate measured check and stays
  unchanged unless the load implicates it. A
  worn-side-only binding corrects the worn side only;
  the bag side keeps its current form, labelled, until
  its con conjunct (word+5 vs displayed>=12,
  indistinguishable in the corpus) is discriminated -
  it is not a side goal unless the load implicates it.
  Re-pin affected fixtures/tests and execute the
  saved-view consumer at both window sizes on a save
  where the correction changes the sheet: totals equal
  an independent `hero_card` call, base slot1 at level
  20 unchanged. If no reader binds, or a needed load
  contradicts every pre-registered reading, make no
  port change on that leg and close it as a named
  boundary at the C621 review: the per-record level
  requirement stays an unbound inference, the native
  effect-source structure stays unidentified, and the
  interim port rule stays labelled contradicted below
  level 20. The file-group worn/backpack lists and the
  load-time relocation stay unchanged in every outcome.
- **Stop rule.** A negative anchored census (no further
  aggregation reader beyond the positive controls, or
  none fitting all retained points), or a load
  contradicting every pre-registered reading, ends the
  leg with no port change as above. Do not fall back
  to a level sweep, a bracket table, a per-reference
  special case, another formula slice, or a second
  static slice: after C621 the sheet-effect gate leg
  is closed as a boundary in every outcome unless the
  reader binds.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Stage any crafted saves under
   `runs/<id>/` only.
2. Anchored static census (expected first start):
   re-read the positive-control paths (FUN_14007fb0 /
   FUN_14050dd0, sheet getters via FUN_14007e20, the
   2789/2790 BT_HERO paths), census aggregation readers
   of the worn/backpack containers, classify container
   source, row source and level/con compares, and
   offline-replay candidates against every retained
   readout. Name the rival readings and, if separable,
   the discriminating record/staging with expected
   sheet tuples pre-registered. Native load only at
   that staging, predictions first, one variable at a
   time.
3. Conditional port correction scoped to the bound
   mechanism (worn side only if only the worn side
   binds), fixture/test re-pin, saved-view consumer
   acceptance at both sizes, focused checks, evidence
   record stating which readings each observation
   refuted. The census and, if applicable, the one
   load plus correction merge across the interval as
   the work allows; unused starts are not spent once
   acceptance (reader bound and correction executed, or
   every live leg closed by the stop rule) is reached -
   request early review instead. If the census is
   negative, stop after it and request early review.

## Verification and limits

Focused checks (only if the port changes):
`python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet
reader changes (`test_effect_rows.py` if the gate
reader changes). If no port change: the census script
or static record named in the evidence record,
`python tools/validate_evidence.py`, and workflow
status.

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY
hidden-Tk sampling on the port side. G3 remains PARTIAL
after this cycle in every outcome: trigger time stays a
named boundary, the native structure behind the effect
rule stays unidentified unless a bound reader is also
shown to be the native aggregation input, the class
model stays exemplar-based (packer code not recovered
in C616), classes 9/15/17 and header 8 beyond 918 stay
unmeasured and out of scope, the companion bindings are
read from no field, equip/use beyond the measured
transfer/swap remains open, leg (a) (passing backpack
wearables do not contribute, decided in 2799) and leg
(b) (dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as C619 closed
them, and the bag con conjunct stays unresolved unless
the load discriminates it. C620's recorded qualification
stands: the unexecuted large-k formula space is
unclaimed, not negative, and is not re-entered here.

Withdraw root and children before updates. Runtime
mutations only under `runtime/disposable/work`; staged
saves and run artifacts only under `runs/<id>/`. Verify
focus on the disposable game window before any input;
never input to another window. No authoritative or
legacy writes, no visible-window work outside the
disposable game, no legacy access, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and
the live STATE mode at `begin` (standing
authorization), not inherited from any earlier session;
the game-session counts above are a work estimate, not
the authorization. If a probe leg is needed but the
live mode at `begin` forbids the native route, record
the blocker and finish the static leg rather than
launching anyway. Stop immediately for safety, STOP
or a pause.

## Accounting

Cycle baseline **2810**; review baseline **2810** (the
factual STATE high-water at this transition; starts
2809-2810 belong to closed RE-C620 and are not counted
here). N = **4** - for the concrete risk that the
anchored static census is again non-discriminating (the
2790 wear-check search precedent) or identifies a
reader whose semantics still need the one load; the
interval covers the census and, conditionally, the
load merged with the correction, with early review on
acceptance or on the negative-census blocker. First
possible start **2811**; review due when the fourth
start above 2810 is consumed (2814) or earlier on
acceptance or on the stop-rule blocker. Ten starts
under the hard maximum of 10; that ceiling is not a
quota for this leg.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
