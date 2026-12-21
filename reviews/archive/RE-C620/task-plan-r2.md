<!-- re-plan {"cycle_id":"RE-C620","revision":2,"status":"active","type":"raw template-byte hunt + programmatic parsed-field bracket test + bounded two-feature formula completion against exact thresholds + conditional fourth-record discriminating load + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2808,"review_baseline":2809,"N":2,"latest_review":"reviews/review-RE-C620-r1.md","cycle_hard_max":10,"next_iteration":2810,"review_by_iteration":2812,"review_by_exclusive":true,"review_due_after_iteration":2811,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C620 r2/G3 - Complete the hunt's untested slices, then bind or close the level leg

[Review r1](reviews/review-RE-C620-r1.md) · [r1 final plan](reviews/archive/RE-C620/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C620/iteration-reports-r1.md) · [C619 r3 review](reviews/review-RE-C619-r3.md)

**RE-C620 r1 executed one start (2809) and its outcome is
not met.** The hunt was negative in its tested scope -
parsed template fields tabulated, saved-side int8/int16 at
every offset of the 0xc0 records and extras, and bounded
single-feature formulas floor((x+b)/k) (ten features,
k<=2000, b in [-20,20]) - against req(6) in [5,10],
req(76)=19, req(297)=20, with no load and no port change.
But r1 step (a) promised the raw `items.pak` template
records at byte/short/dword alignment, which the hunt
script never scanned (parsed fields only), and multi-feature
formulas were not enumerated; the evidence record states
both limits. The stop rule is therefore not yet earned:
an "exhaustively negative" hunt was not run. r2 keeps the
same cycle and outcome and completes exactly those two
slices offline, under the same fourth-record rule. If the
completed hunt is again negative, or yields only fits no
load can separate, the leg closes as a named boundary at
the r2 review and the data-hunt scope is exhausted - a
future attempt would need a new evidence type (for example
identifying the native effect-source reader), not another
hunt. No port change is made unless a mechanism binds.

## Outcome

One coherent pass: complete the offline hunt, take at most
one discriminating native load on a fourth record, and
merge the correction with consumer acceptance only if a
mechanism binds.

- **Offline completion first, before any load.** For refs
  6/76/297/265/381, against req(76)=19, req(297)=20,
  req(6) in [5,10]:
  (a) **Raw template bytes** - obtain each ref's raw
  `items.pak` template record through the same pak reader
  the parsed stats use; scan signed byte/short/dword
  values at every byte offset (report per-ref record
  lengths and the common-length bound); record every hit
  bracketing the thresholds with its predictions for refs
  265/381.
  (b) **Parsed fields, tested programmatically** - every
  numeric field the parsed stats expose, bracket-tested
  in the script output (2809 tabulated them; r2 records
  the test itself).
  (c) **Bounded two-feature formulas** - floor((x+y+b)/k)
  and floor((x-y+b)/k) over ordered pairs x!=y of the same
  ten features 2809 used, k in [1,2000], b in [-20,20],
  fitting all three thresholds and every retained worn/bag
  point at levels 4/10/15/18/19/20 (2800/2801/2803/2804/
  2806/2807/2808 and the 2796/2797 level-20 controls).
  The saved side is not re-hunted: 2805 covered
  dword-aligned fixed-part integers and 2809 covered
  int8/int16 at every offset of the records and extras.
  A candidate survives only if it also predicts a fourth,
  different sheet-informative record (265/381 or another
  named record with a retained or stageable sheet tuple)
  and surviving candidates disagree about that record or
  about a staging of it - a formula or field fitting only
  6/76/297 is a fit, not a binding. Pre-register surviving
  candidates with full expected sheet tuples for the
  discriminating setting before any load. If nothing
  survives, record that verbatim and apply the stop rule
  below without loading.
- **At most one discriminating native load**, and only if
  the completed hunt leaves candidates a load can separate:
  on the fourth record (or a staged record whose source
  type crosses the readings), at the level/setting where
  the candidates predict different sheet tuples, one
  variable changed, predictions written before the load
  covering every live reading (raw-field hits, two-feature
  survivors, the per-record inference baseline). Sheet
  captured after load, before any save; picker world clock
  verified per the established method. **No further
  level-only sweep on refs 6/76/297**: narrowing req(6)
  inside [5,10] is not acceptance and is not a reason to
  load. No debugger/memory escalation, no wear-check
  static re-search (2790 stands), no renewed UI hunt
  (2786 stands); trigger time is not re-opened.
- **Correct only the discriminated scope.** If a mechanism
  binds (candidate survives the completed hunt and the
  load confirms it), first verify offline that it fits
  every retained point; then apply it as one rule over
  record fields in `effect_source_mods`, and in the
  worn-row application only where implicated - no
  per-reference constants and no bracket/threshold table
  for refs 6/76/297. The clothing load-time relocation
  gate (`_gated_worn_mods`, word + level//4 against the
  ac_con frames) is a separate measured check and stays
  unchanged unless the load implicates it. A worn-side-only
  binding corrects the worn side only; the bag side keeps
  its current form, labelled, until its con conjunct
  (word+5 vs displayed>=12, indistinguishable in the
  corpus) is discriminated - it is not a side goal of r2
  unless the load implicates it. Re-pin affected
  fixtures/tests and execute the saved-view consumer at
  both window sizes on a save where the correction changes
  the sheet: totals equal an independent `hero_card` call,
  base slot1 at level 20 unchanged. If no candidate
  survives the completed hunt, or the load contradicts
  every pre-registered reading, make no port change on
  that leg and close it as a named boundary at the r2
  review: the per-record level requirement then stays an
  unbound inference, the native effect-source structure
  stays unidentified, and the interim port rule stays
  labelled contradicted below level 20. The file-group
  worn/backpack lists and the load-time relocation stay
  unchanged in every outcome.
- **Stop rule.** An unstaged fourth record, an exhaustively
  negative completed hunt (raw and parsed template data,
  saved data at every alignment per 2805+2809, single-feature
  and bounded two-feature formulas), or a load
  contradicting every pre-registered hypothesis ends the
  leg with no port change as above. Do not fall back to a
  level sweep, a bracket table, or a per-reference special
  case to fill the interval, and do not open a third hunt
  slice: after r2 the data-hunt scope is exhausted.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Stage any crafted saves under `runs/<id>/` only.
2. Offline completion (expected first r2 start): raw
   template-byte scan at every alignment, programmatic
   parsed-field bracket test, and bounded two-feature
   enumeration for refs 6/76/297/265/381 against the exact
   thresholds and all retained points; name the fourth
   record and the setting where surviving candidates
   disagree, with expected tuples pre-registered. Native
   load only at that setting, predictions first, one
   variable at a time.
3. Conditional port correction scoped to the bound
   mechanism (worn side only if only the worn side binds),
   fixture/test re-pin, saved-view consumer acceptance at
   both sizes, focused checks, evidence record stating
   which candidates each observation refuted. The offline
   completion and, if applicable, the one load plus
   correction merge across the two starts as the work
   allows; unused starts are not spent once acceptance
   (mechanism bound and correction executed, or every live
   leg closed by the stop rule) is reached - request early
   review instead. If the completed hunt is negative,
   stop after the offline start and request early review.

## Verification and limits

Focused checks (only if the port changes):
`python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet reader
changes (`test_effect_rows.py` if the gate reader
changes). If no port change: the hunt reproduction script
named in the evidence record, `python
tools/validate_evidence.py`, and workflow status.

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY hidden-Tk
sampling on the port side. G3 remains PARTIAL after this
cycle in every outcome: trigger time stays a named
boundary, the native structure behind the effect rule
stays unidentified unless a bound field is also shown to
be the native reader's input, the class model stays
exemplar-based (packer code not recovered in C616),
classes 9/15/17 and header 8 beyond 918 stay unmeasured
and out of scope, the companion bindings are read from no
field, equip/use beyond the measured transfer/swap
remains open, leg (a) (passing backpack wearables do not
contribute, decided in 2799) and leg (b)
(dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as r1 closed them,
and the bag con conjunct stays unresolved unless the load
discriminates it.

Withdraw root and children before updates. Runtime
mutations only under `runtime/disposable/work`; staged
saves and run artifacts only under `runs/<id>/`. Verify
focus on the disposable game window before any input;
never input to another window. No authoritative or legacy
writes, no visible-window work outside the disposable
game, no legacy access, no push, no game data/PNGs/saves
in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the
live STATE mode at `begin` (standing authorization), not
inherited from any earlier session's offline limit; the
game-session counts above are a work estimate, not the
authorization. If a probe leg is needed but the live mode
at `begin` forbids the native route, record the blocker
and finish the offline leg rather than launching anyway.
Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2808** preserved; review baseline
**2809** (the factual STATE high-water at this revision;
start 2809 preserved verbatim from r1). RE-C620 r1 used
one start (2809, completed); this revision does not reset
its count. N = **2** - for the concrete risk that the
completed hunt (raw template bytes, bounded two-feature
formulas) is again exhaustively negative or yields only
spurious fits with no separable fourth record; the
interval covers the offline completion and, conditionally,
the one discriminating load merged with the correction,
with early review on acceptance or the stop-rule blocker.
First possible start **2810**; review due when the second
start above 2809 is consumed (2811) or earlier on
acceptance or on the stop-rule blocker. Nine starts remain
under the hard maximum of 10; that ceiling is not a quota
for this leg.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
