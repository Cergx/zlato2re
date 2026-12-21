<!-- re-plan {"cycle_id":"RE-C619","revision":3,"status":"active","type":"per-record level gate binding (offline field hunt + one discriminating load) + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2798,"review_baseline":2804,"N":4,"latest_review":"reviews/review-RE-C619-r2.md","cycle_hard_max":10,"next_iteration":2805,"review_by_iteration":2809,"review_by_exclusive":true,"review_due_after_iteration":2808,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C619 r3/G3 - Is the low-level sheet gate a per-record level requirement?

[Review r2](reviews/review-RE-C619-r2.md) · [r2 final plan](reviews/archive/RE-C619/task-plan-r2.md) · [r2 reports](reviews/archive/RE-C619/iteration-reports-r2.md) · [Revision closure](reviews/archive/RE-C619/revision-r2-to-r3.json)

**RE-C619 r2 is ACCEPTED as executed but its outcome is NOT
met; the cycle stays open as r3 (`revise_approach`), starts
2799-2804 preserved.** The 2802 offline binding left two bag
candidates (word+5, displayed>=12) and refuted every con-word
gate on the worn side. 2803's level-4 load matched the
word+5/displayed>=12 tuple exactly and refuted
need-level//4. 2804's level-10 load then split the worn
refs (6 applied, 76 not) at one level - refuting a single
level threshold - and excluded bag 297 at displayed
constitution 12, where both surviving bag candidates predict
inclusion and where the same record applied at level 20
(2796). No sole gate now fits all points. The shape fitting
every worn and bag point is a per-record level requirement:
alone for worn refs 6/76, conjoined with the con gate for
bag 297; brackets req(6) in [5,10], req(76) and req(297) in
[11,20]. No parsed item-stat field exposes such a
requirement, and a saved-vs-template source difference is a
named confound. The shipped rule (word + level//4) matches
every level-20 point and fails the level-4 and level-10
points; it stays interim, labelled contradicted at low
level - no candidate fitting all points exists to swap to.
r3 hunts the field offline first, then takes one
pre-registered discriminating load at a level the hunt
chooses, and corrects the port only to a discriminated
mechanism.

## Outcome

One coherent pass: offline field hunt first, one
discriminating native load at a hunt-chosen level,
correction merged with consumer acceptance only if the
mechanism binds.

- **Offline field hunt first, before any load.** For refs
  6/76 (worn; level brackets [5,10]/[11,20]) and 297/265/381
  (bag controls), inspect the raw `items.pak` template
  record bytes and the records' saved bytes in the crafted
  saves for a field correlating with the brackets, including
  fields the current parser does not expose. In the same
  pass, enumerate clothing templates (headers 11-14) that
  could separate word+5 from displayed>=12 inside the
  level-20 inclusion zone (bag record with word+5 >
  displayed >= 12 while failing its group need), so the con
  side can be decided by data if such a record is
  stageable. Pre-register every candidate with full
  expected sheet tuples before any load. If no field
  candidate survives the brackets, record that verbatim;
  the load below then tests brackets only and no port
  correction is promised on its basis.
- **One discriminating native load**, at a level chosen
  from the hunt's candidates before the load (separating
  candidate fields' predicted thresholds; if no field, the
  bracket midpoint level 15 on the 2804 base save, level the
  only variable changed). Predictions written before the
  load cover every live reading: per-record level
  requirement (conjoined con gate on the bag side),
  saved-vs-template source gating, and any step-1 field
  candidate. A 76/297 split at the chosen level confirms
  distinct per-record thresholds even without a field.
  Sheet captured after load, before any save; picker world
  clock verified per the established method. A second load
  is allowed only if the first splits live readings that a
  different single level separates - not to sweep thresholds
  for their own sake. No debugger/memory escalation, no
  wear-check static re-search (2790 stands), no renewed UI
  hunt (2786 stands); trigger time is not re-opened.
- **Correct only the discriminated scope.** If a mechanism
  binds (field found and load-confirmed), apply it as one
  rule over record fields in `effect_source_mods` and in the
  worn-row application where implicated - no per-reference
  special cases and no bracket constants for refs 6/76/297 -
  re-pin affected fixtures/tests and execute the saved-view
  consumer at both window sizes on a save where the
  correction changes the sheet: totals equal an independent
  `hero_card` call, base slot1 at level 20 unchanged. If no
  candidate fits the new point, make no port change on that
  leg, record the blocker verbatim and close that leg as a
  named boundary at the r3 review. The file-group
  worn/backpack lists and the load-time relocation stay
  unchanged in every outcome.
- **Stop rule.** If a leg cannot be staged with a
  sheet-visible record, no field candidate survives and the
  load contradicts every pre-registered hypothesis, record
  the blocker verbatim, make no port change on that leg and
  close that leg as a named boundary at the r3 review (the
  cycle then closes PARTIAL at the hard maximum rather than
  extending or renaming).

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: raw-record field hunt for refs 6/76/297/265/381
   against the level brackets; clothing-template enumeration
   for a word+5-vs-displayed>=12 separator in the level-20
   inclusion zone; pre-register surviving candidates with
   expected sheet tuples. Native discriminating load(s) only
   at hunt-chosen levels, predictions written before each
   load, one variable at a time.
3. Conditional port correction scoped to the discriminated
   mechanism, fixture/test re-pin, consumer acceptance at
   both sizes, focused checks, evidence record stating which
   candidates each observation refuted. Hunt, load(s) and
   correction may merge across the four starts as the work
   allows; unused starts are not spent once acceptance
   (mechanism bound and correction executed, or every live
   leg closed by the stop rule) is reached - request early
   review instead.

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
beyond the measured transfer/swap remains open, leg (a)
(passing backpack wearables do not contribute, decided in
2799) and leg (b) (dexterity/attention failing backpack
records sheet-vacuous in all 24 saves) stay as r1 closed
them.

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
**2804** (the factual STATE high-water at this revision).
Starts 2799-2804 consumed and preserved; hard maximum 10,
4 remaining. N = **4** - all remaining starts, for this
concrete risk: the per-record level field may not exist in
the parsed or raw record data (the parsed stats expose no
such field for any probed ref), and the discriminating load
may contradict every pre-registered reading; the interval
covers the offline hunt, one (at most two) load(s) and the
merged correction, with early review on acceptance or the
stop-rule blocker and no extension beyond the hard maximum.
First possible start **2805**; review due when the fourth
start above 2804 is consumed (2808) or earlier on acceptance
or on the stop-rule blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
