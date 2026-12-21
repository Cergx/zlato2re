<!-- re-plan {"cycle_id":"RE-C619","revision":2,"status":"active","type":"sheet-effect gate level dependence + worn-row application at low level + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2798,"review_baseline":2801,"N":3,"latest_review":"reviews/review-RE-C619-r1.md","cycle_hard_max":10,"next_iteration":2802,"review_by_iteration":2805,"review_by_exclusive":true,"review_due_after_iteration":2804,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":2,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C619 r2/G3 - What gate admits a record to the sheet at low level?

[Review r1](reviews/review-RE-C619-r1.md) · [r1 final plan](reviews/archive/RE-C619/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C619/iteration-reports-r1.md) · [Revision closure](reviews/archive/RE-C619/revision-r1-to-r2.json)

**RE-C619 r1 is ACCEPTED as executed but its outcome is NOT
met; the cycle stays open as r2 (`revise_approach`), starts
2799-2801 preserved.** The 2799 census decided leg (a) from
retained data (passing backpack wearables do not
contribute) and closed leg (b) by the stop rule
(dexterity/attention backpack records are sheet-vacuous in
all 24 saves - unobservable, no port change). The 2800
multi-fail load refuted both pre-registered readings and
the port was corrected to "a failing backpack record
contributes only when it passes the sheet-effect gate with
its own con word (word + level//4)". The 2801 level-4 load
then refuted that correction: 297, at word 7 + 1 <=
displayed 10, was excluded natively, and worn effects 8
(ref 6) and 11 (ref 76) did not apply at level 4 either.
Every retained measurement behind `word + level//4` was
taken at level 20, where `level//4 = 5` cannot be told
from a constant +5 - the level term has never been
measured. The shipped rule therefore matches every
level-20 point and is contradicted by the only level-4
point read. It stays in place interim (worn-only is
refuted by the 2797 probe; word+5 is an unmeasured
inference that also fails to explain worn ref 76, whose
con word is 3), labelled PORT_ONLY and contradicted at
low level. r2 binds the gate offline across all retained
points, takes one-variable-at-a-time separating native
loads, and corrects the port only to the discriminated
scope with executed consumer acceptance in the same pass.

## Outcome

One coherent pass: offline gate binding first, native
separating loads only for settings the binding leaves
live, correction merged with consumer acceptance.

- **Offline binding first, before any load.** For every
  retained native point (2796 control, 2797 probe, 2800
  multi-fail, 2801 level-4, base slot1, the ac_con frames),
  tabulate each worn and backpack record's header, con
  word, group requirement, saved/template rows and the
  port's displayed-stat computation, and test the candidate
  gates against all points at once: word+level//4
  (current), word+5 level-independent, a fixed displayed
  threshold, and header-scoped variants (the worn gate as
  measured covers clothing 12/14; the diverging worn refs
  6/76 are header 15, and ref 76's word 3 fits no
  word+5-at-displayed-10 exclusion). Name the population
  beside every count and the records each candidate
  predicts wrongly at which point. Pre-register the
  surviving candidates with full expected sheet tuples
  for the separating settings before any load. If retained
  points already decide the worn header-15 rows, record
  that and do not load for them.
- **One discriminating native load at a time**, one
  variable changed from the 2801 save, predictions written
  before each load: (a) displayed con 11 at level 4, 297
  bagged and failing its group requirement - current gate
  predicts inclusion (7+1 <= 11), word+5/fixed-12 predicts
  exclusion; inclusion pins 297's level-4 threshold at
  exactly 11, exclusion refutes the current gate. (b) Only
  if (a) leaves the threshold or the worn rows live:
  level 20 at displayed con 10 (the 2801 displayed value,
  level changed) separates a level-driven worn gate from a
  displayed-driven one for refs 6/76, and/or displayed 12
  at level 4 pins word+5's inclusion edge. Sheet captured
  after load, before any save; picker world clock verified
  per the established method. Trigger time is not
  re-opened; no debugger/memory escalation, no repeated
  static search (2790 stands), no renewed UI hunt (2786
  stands).
- **Correct only the discriminated scope.** Apply the
  surviving gate to `effect_source_mods` and, only if the
  binding/load implicates it, to `_gated_worn_mods` - one
  rule, no per-reference special cases - re-pin affected
  fixtures/tests and execute the saved-view consumer at
  both window sizes on a save where the correction changes
  the sheet: totals equal an independent `hero_card` call,
  priority input the same stored value, base slot1 at
  level 20 unchanged. If no candidate fits a new point,
  make no port change on that leg, record the blocker
  verbatim and close that leg as a named boundary at the
  r2 review. The file-group worn/backpack lists and the
  load-time relocation stay unchanged in every outcome.
- **Stop rule.** If a leg cannot be staged with a
  sheet-visible record, or a probe contradicts every
  pre-registered hypothesis, record the blocker verbatim,
  make no port change on that leg and close that leg as a
  named boundary at the r2 review.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: gate binding across all retained native points
   with denominators; pre-register surviving hypotheses
   with expected sheet tuples. Native separating load(s)
   only for settings the binding leaves live, predictions
   written before each load, one variable at a time.
3. Conditional port correction scoped to the discriminated
   scope, fixture/test re-pin, consumer acceptance at both
   sizes, focused checks, evidence record stating which
   candidates each observation refuted. Binding, loads and
   correction may merge across the three starts as the
   work allows; unused starts are not spent once acceptance
   (candidates decided and correction executed, or every
   live leg closed by the stop rule) is reached - request
   early review instead.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet reader
changes (`test_effect_rows.py` if the gate reader changes).

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY hidden-Tk
sampling on the port side. G3 remains PARTIAL after this
cycle in every outcome: trigger time stays a named
boundary, the native structure behind the effect rule
stays unidentified, the class model stays exemplar-based
(packer code not recovered in C616), classes 9/15/17 and
header 8 beyond 918 stay unmeasured and out of scope, the
companion bindings are read from no field, equip/use
beyond the measured transfer/swap remains open, and leg
(b) (dexterity/attention failing backpack records) stays
unobservable unless the offline binding finds a
sheet-visible staging in the retained population.

Withdraw root and children before updates. Runtime mutations only
under `runtime/disposable/work`; staged saves and run artifacts
only under `runs/<id>/`. Verify focus on the disposable game window
before any input; never input to another window. No authoritative
or legacy writes, no visible-window work outside the disposable
game, no legacy access, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE
mode at `begin` (standing authorization), not inherited from any
earlier session's offline limit; the game-session counts above are
a work estimate, not the authorization. If a probe leg is needed
but the live mode at `begin` forbids the native route, record the
blocker and finish the offline leg rather than launching anyway.
Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2798** (preserved); review baseline
**2801** (the factual STATE high-water at this revision).
Starts 2799-2801 consumed and preserved; hard maximum 10,
7 remaining. N = **3** - a shorter interval for this
concrete risk: the gate's level term was assumed from
level-20-only measurements, the binding is offline across
retained points, and (a) decides the backpack threshold in
one load on the demonstrated probe route with the
correction merged; the remaining starts cover the worn-row
separation and a separated correction if the work does not
merge. First possible start **2802**; review due when the
third start above 2801 is consumed (2804) or earlier on
acceptance or on the stop-rule blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
