<!-- re-plan {"cycle_id":"RE-C620","revision":1,"status":"active","type":"template/sub-dword level-field hunt against exact thresholds + one fourth-record discriminating load + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2808,"review_baseline":2808,"N":4,"latest_review":"reviews/review-RE-C619-r3.md","cycle_hard_max":10,"next_iteration":2809,"review_by_iteration":2813,"review_by_exclusive":true,"review_due_after_iteration":2812,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C620 r1/G3 - Bind the sheet-effect level mechanism in the untested data scope

[Review r3](reviews/review-RE-C619-r3.md) · [C619 closure](reviews/archive/RE-C619/closure.json) · [C619 final plan](reviews/archive/RE-C619/task-plan-r3.md) · [C619 reports](reviews/archive/RE-C619/iteration-reports.md)

**RE-C619 closed PARTIAL at the hard maximum (2799-2808).**
Its r3 hunt (2805) found no dword-aligned field in the
fixed part of the raw 0xc0 saved records bracketing the
per-record thresholds, and no corpus record separating the
bag candidates word+5 from displayed>=12; its level-15/18
loads (2806/2807) left refs 76/297 excluded and its level-19
load (2808) split them, closing req(76)=19 and req(297)=20
under the per-record inference, req(6) still in [5,10]. No
field or formula was bound and the port is unchanged since
2800 (`effect_source_mods`: word + level//4, class-scoped
worn gate): it matches every level-20 point and is
contradicted at levels 4/10/15/18/19. The 2805 negative is
explicitly scoped - sub-dword alignments and template-side
data were untested - and the exact values 19/20 are a
stronger fitting target than the brackets the hunt used.
C620 completes that hunt scope offline, discriminates
surviving candidates on a fourth record (not by sweeping
refs 6/76/297), and corrects the port only to a mechanism
bound that way. If the completed hunt is exhaustively
negative, the leg closes as a named boundary and the data
scope is exhausted; a future attempt would need a new
evidence type, not another hunt.

## Outcome

One coherent pass: complete the offline hunt against the
exact values, take at most one discriminating native load
on a fourth record, merge the correction with consumer
acceptance only if a mechanism binds.

- **Offline hunt completed first, before any load.** For
  refs 6/76/297/265/381, against req(76)=19, req(297)=20,
  req(6) in [5,10]:
  (a) template-side fields - the raw `items.pak` template
  records at byte, short and dword alignment, and every
  numeric field the parsed item stats expose (including
  fields the current gate readers do not use);
  (b) saved-side completion - sub-dword alignments in the
  0xc0 saved records and their extras (2805 tested only
  dword-aligned integers in the fixed part);
  (c) formula candidates derived from exposed template
  quantities (header/kind, requirement words and needs,
  template-row magnitudes, raw numeric fields) that fit
  all three values and every retained worn/bag point at
  levels 4/10/15/18/19/20 (2800/2801/2803/2804/2806/2807/
  2808 and the 2796/2797 level-20 controls).
  Enumerate the saved-rows vs template-rows source reading
  (ref 6 saved rows vs ref 76 template rows) as a live
  rival in the same pass. A candidate survives only if it
  also predicts a fourth, different sheet-informative
  record, and surviving candidates must disagree about
  that record (or about a staging of it) - a field or
  formula fitting only 6/76/297 is a fit, not a binding.
  Pre-register surviving candidates with full expected
  sheet tuples for the discriminating setting before any
  load. If nothing survives, record that verbatim and
  apply the stop rule below without loading.
- **At most one discriminating native load**, and only if
  the hunt leaves candidates a load can separate: on the
  fourth record (or a staged record whose source type
  crosses the readings), at the level/setting where the
  candidates predict different sheet tuples, one variable
  changed, predictions written before the load covering
  every live reading (field, formula, source-based).
  Sheet captured after load, before any save; picker world
  clock verified per the established method. **No further
  level-only sweep on refs 6/76/297**: narrowing req(6)
  inside [5,10] is not acceptance and is not a reason to
  load. No debugger/memory escalation, no wear-check
  static re-search (2790 stands), no renewed UI hunt
  (2786 stands); trigger time is not re-opened.
- **Correct only the discriminated scope.** If a mechanism
  binds (candidate survives the hunt and the load confirms
  it), first verify offline that it fits every retained
  point; then apply it as one rule over record fields in
  `effect_source_mods`, and in the worn-row application
  only where implicated - no per-reference constants and
  no bracket/threshold table for refs 6/76/297. The
  clothing load-time relocation gate (`_gated_worn_mods`,
  word + level//4 against the ac_con frames) is a separate
  measured check and stays unchanged unless the load
  implicates it. A worn-side-only binding corrects the
  worn side only; the bag side keeps its current form,
  labelled, until its con conjunct (word+5 vs
  displayed>=12, indistinguishable in the corpus) is
  discriminated. Re-pin affected fixtures/tests and
  execute the saved-view consumer at both window sizes on
  a save where the correction changes the sheet: totals
  equal an independent `hero_card` call, base slot1 at
  level 20 unchanged. If no candidate survives the hunt,
  or the load contradicts every pre-registered reading,
  make no port change on that leg and close it as a named
  boundary at the C620 review: the per-record level
  requirement then stays an unbound inference, the native
  effect-source structure stays unidentified, and the
  interim port rule stays labelled contradicted below
  level 20. The file-group worn/backpack lists and the
  load-time relocation stay unchanged in every outcome.
- **Stop rule.** An unstaged fourth record, an
  exhaustively negative completed hunt, or a load
  contradicting every pre-registered hypothesis ends the
  leg with no port change as above. Do not fall back to a
  level sweep, a bracket table, or a per-reference
  special case to fill the interval.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: template-side hunt (all alignments, raw and
   parsed fields) plus saved-side sub-dword completion for
   refs 6/76/297/265/381 against the exact values; formula
   fitting against every retained point; name the fourth
   record and the setting where surviving candidates
   disagree, with expected tuples pre-registered. Native
   load only at that setting, predictions first, one
   variable at a time.
3. Conditional port correction scoped to the bound
   mechanism (worn side only if only the worn side binds),
   fixture/test re-pin, saved-view consumer acceptance at
   both sizes, focused checks, evidence record stating
   which candidates each observation refuted. Hunt, the one
   load and correction may merge across the four starts as
   the work allows; unused starts are not spent once
   acceptance (mechanism bound and correction executed, or
   every live leg closed by the stop rule) is reached -
   request early review instead.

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
boundary, the native structure behind the effect rule stays
unidentified unless a bound field is also shown to be the
native reader's input, the class model stays exemplar-based
(packer code not recovered in C616), classes 9/15/17 and
header 8 beyond 918 stay unmeasured and out of scope, the
companion bindings are read from no field, equip/use beyond
the measured transfer/swap remains open, leg (a) (passing
backpack wearables do not contribute, decided in 2799) and
leg (b) (dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as r1 closed them, and
the bag con conjunct stays unresolved unless discriminated.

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

Cycle baseline **2808**; review baseline **2808** (the
factual STATE high-water at this revision). RE-C619 closed
PARTIAL at 10 starts (2799-2808); this cycle starts fresh
and does not inherit its counts. N = **4** - for the
concrete risk that the completed hunt (template-side,
sub-dword, formula) is exhaustively negative and no
candidate separates a fourth record; the interval covers
the completed hunt, one discriminating load and the merged
correction, with early review on acceptance or the
stop-rule blocker. First possible start **2809**; review
due when the fourth start above 2808 is consumed (2812) or
earlier on acceptance or on the stop-rule blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
