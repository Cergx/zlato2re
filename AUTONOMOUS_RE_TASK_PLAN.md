<!-- re-plan {"cycle_id":"RE-C618","revision":1,"status":"active","type":"sheet effect-source identification + conditional port sheet/totals correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2796,"review_baseline":2796,"N":3,"latest_review":"reviews/review-RE-C617-r1.md","cycle_hard_max":10,"next_iteration":2797,"review_by_iteration":2800,"review_by_exclusive":true,"review_due_after_iteration":2799,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":1,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C618 r1/G3 - Where does the native sheet read its effect list from?

[Review r1](reviews/review-RE-C617-r1.md) · [C617 closure](reviews/archive/RE-C617/closure.json) · [C617 final plan](reviews/archive/RE-C617/task-plan-r1.md) · [C617 reports](reviews/archive/RE-C617/iteration-reports.md)

**RE-C617 closed PARTIAL at one start (2796), r1 stop-rule
outcome met.** The pre-registered control - loading the
native dword-8 resave with 297 already in the backpack and
capturing the sheet before any save - showed intelligence 11,
identical values and a frame differing only in 7 corner
pixels, so the sheet effect list ignores worn-group
membership, the fingerprint cannot discriminate load-time vs
save-pack relocation, and trigger time closed as a named
boundary by the plan's stop rule. No port change for timing:
the load-time relocation of the worn/backpack lists still
matches every measured end readout. One consumer-visible
consequence was recorded and is this cycle's target: the
port aggregates sheet effects over the worn group only
(`hero_card` over group-2 records via `load_hero_worn_mods`;
`read_save_state`'s `saved_effect_totals` the same set), so
on group-relocated records the port's loaded sheet/totals
under-report effects - on the 2796 control the port would
show intelligence 9 where native shows 11 (code-derived at
review; consumer execution still pending).

## Outcome

One coherent pass: identify the effect list's source
offline first, measure natively only if a live ambiguity
remains, correct the port only as far as the discrimination
indicates, and execute the saved-view consumer in the same
pass.

- **Offline census first.** Compare the full 0xc0 record
  (and extras) of 297 across the crafted dword-8 original
  (worn in file), the native resave (backpack after native
  packing) and corpus saves where 297 sits in the backpack
  without native packing; name any field that distinguishes
  the copies. In parallel, check retained native sheets
  (base saves and resaves with captured sheet values)
  against worn-only and all-owned predictions computed with
  the existing readers, naming the population beside every
  count (saves checked; records passing the effect gate
  whose rows would change a sheet value are the informative
  denominator - vacuous records counted separately, never
  as agreement). State the surviving source hypotheses
  (all owned records, a per-record field/flag, another
  container) with expected sheet values before any new
  native load.
- **Discriminating native pair, only if the census leaves a
  live ambiguity.** Control (retained, 2796): native-packed
  297 in the backpack, intelligence 11. Probe: a crafted
  save with 297 placed in the backpack by file edit alone,
  record bytes otherwise identical to the worn original,
  sheet captured after load and before any save (world
  clock verified; second confirmation click per the
  established method note). Predictions under each surviving
  hypothesis are pre-registered before the load. Trigger
  time is not re-opened; no debugger/memory escalation, no
  repeated static search (2790 negative stands), no renewed
  UI panel hunt (2786 stands).
- **Correct only what is decided.** Aggregate the port's
  sheet-effect input - `hero_card` totals/effective stats
  and `read_save_state`'s `saved_effect_totals`, one set for
  every consumer - from the discriminated source,
  effect-gate filtered and scoped to the measured evidence
  (no special-casing of reference 297, no wholesale backpack
  aggregation unless the census and retained sheets support
  exactly that). The file-group worn/backpack lists and the
  load-time list relocation stay unchanged. Acceptance
  executes the consumer: the saved view on a working copy
  of the control resave shows the native sheet values
  (intelligence 11) with totals equal to an independent
  `hero_card` call and the priority input equal to the same
  call, at both window sizes; base-save native sheets still
  match.
- **Stop rule.** If no file-visible source separates the
  readings (records identical where outcomes differ, or the
  pair contradicts every pre-registered hypothesis), record
  the blocker verbatim, make no port change, and close the
  effect source as a named boundary in this cycle.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: record-field census and retained-sheet check;
   pre-register surviving hypotheses with expected sheet
   values. The native pair runs only if a live ambiguity
   remains, with predictions written before the load.
3. Conditional port correction scoped to the discriminated
   source, fixture/test re-pin, consumer acceptance at both
   sizes, focused checks, evidence record stating which
   observation decided. Census, pair and correction may
   merge across the three starts as the work allows
   (2793/2795 patterns); unused starts are not spent once
   acceptance or the stop-rule blocker is reached - request
   early review instead.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet reader
changes (`test_effect_rows.py` if the gate reader changes).

Crafted sheet values and moved placements are artificial, not
admitted game states. PORT_ONLY hidden-Tk sampling on the port
side. G3 remains PARTIAL after this cycle in every outcome:
trigger time stays a named boundary, the class model stays
exemplar-based (packer code not recovered in C616), classes
9/15/17 and header 8 beyond 918 stay unmeasured, the companion
bindings are read from no field, and equip/use beyond the
measured transfer/swap remains open.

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

Cycle baseline **2796**; review baseline **2796** (the factual
STATE high-water at this transition). Zero starts consumed in
this cycle; hard maximum 10. N = **3** - a shorter interval for
this concrete risk: the timing question on this same mechanism
already consumed three routes (UI bounded out 2786, static
search negative 2790, sheet fingerprint non-discriminating
2796), so the source question gets one census, at most one
pre-registered native pair and one correction pass on
demonstrated routes, with correction and consumer acceptance
merged; the third start is reserved for a separated correction
or a second discriminating setting if the work does not merge.
First possible start **2797**; review due when the third start
above 2796 is consumed (2799) or earlier on acceptance or on
the stop-rule blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
