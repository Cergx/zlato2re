<!-- re-plan {"cycle_id":"RE-C619","revision":1,"status":"active","type":"effect-source rule scope validation + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2798,"review_baseline":2798,"N":3,"latest_review":"reviews/review-RE-C618-r1.md","cycle_hard_max":10,"next_iteration":2799,"review_by_iteration":2802,"review_by_exclusive":true,"review_due_after_iteration":2801,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":2,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C619 r1/G3 - How far does the fitted effect-source rule reach?

[Review r1](reviews/review-RE-C618-r1.md) · [C618 closure](reviews/archive/RE-C618/closure.json) · [C618 final plan](reviews/archive/RE-C618/task-plan-r1.md) · [C618 reports](reviews/archive/RE-C618/iteration-reports.md)

**RE-C618 closed PARTIAL at two starts (2797-2798).**
The offline census refuted a per-record field (297's
record is semantically identical worn vs natively
packed), the pre-registered probe refuted a load-time
worn snapshot (297 placed in the backpack by file edit
alone, never worn in that file, still reads intelligence
11), and the retained base frames refute wholesale
all-owned aggregation. The one fitting rule - worn
records plus backpack records failing their class-bound
group requirement - is now the port's single sheet-effect
input (`save_reader.load_hero_effect_mods`, consumed by
`hero_card()` and `input_play.read_save_state`), with
executed saved-view acceptance on the control resave
(intelligence 11, totals equal to an independent
`hero_card` call) and unchanged base sheets. But the
rule is a **PORT_ONLY inference**: its measured base is
clothing 297 (constitution family) in two placements,
while the code applies the same condition to the
dexterity families (classes 3/4), the attention family
(class 5), passing backpack wearables and multiple
simultaneous failing records - none read natively. A
contradiction on any of those legs would be
consumer-visible (wrong loaded sheet/totals), so the
scope is this cycle's target, not the unidentified
native structure behind the rule.

## Outcome

One coherent pass: census the retained population
offline first, measure natively only the legs the
census cannot decide, correct the port only where a
pre-registered leg contradicts the fitted rule, and
execute the saved-view consumer in the same pass.

- **Offline population census first.** Across the
  corpus saves and retained native resaves with
  captured native sheets, enumerate backpack records
  by requirement family (constitution 11/12/13/14,
  dexterity 3/4, attention 5; other classes counted
  separately), pass/fail at the displayed stat computed
  with the existing readers, and whether the record
  carries sheet-visible saved effect rows passing the
  effect gate. Name the population beside every count;
  records whose rows would change a sheet value are
  the informative denominator, vacuous records counted
  separately and never as agreement. State, per leg,
  whether the retained sheets already decide it, and
  pre-register expected sheet values under the fitted
  rule and the live alternatives (any backpack
  wearable contributes; only constitution-family
  backpack records contribute; a failing backpack
  record contributes only if it was worn in the file)
  before any new native load.
- **Pre-registered native legs, only where live.**
  Priority: (a) a passing backpack wearable - 297
  bagged by file edit with sheet constitution raised so
  its requirement passes: the fitted rule predicts no
  contribution (intelligence 9), the any-backpack-
  wearable reading predicts 11. (b) A failing backpack
  record of a non-constitution family with a
  sheet-visible saved effect row - a dexterity-family
  weapon (702 class 4 / 713 class 3) or an
  attention-family record (742 class 5), whichever the
  census shows can actually move a sheet value; if
  neither staged record is sheet-visible, pick the
  census template that is and pre-register it before
  the load. (c) Two failing backpack records at once,
  only if (a)/(b) leave additivity live. Sheet captured
  after load, before any save (world clock verified;
  second confirmation click per the established method
  note). Trigger time is not re-opened; no
  debugger/memory escalation, no repeated static search
  (2790 stands), no renewed UI panel hunt (2786 stands).
- **Correct only what is contradicted.** If a leg
  refutes the fitted rule, narrow or replace the
  effect-source condition in `effect_source_mods` to
  the discriminated scope (no special-casing of a
  reference), re-pin affected fixtures/tests and
  re-execute the consumer: the saved view on a working
  copy shows the discriminated sheet values with totals
  equal to an independent `hero_card` call and the
  priority input equal to the same call, at both window
  sizes; base-save native sheets still match. If every
  staged leg fits, keep the rule unchanged, record the
  validated scope (families/settings measured) and
  close the native structure as a named boundary - it
  earns no successor without a new consumer-visible
  discrepancy. The file-group worn/backpack lists and
  the load-time relocation stay unchanged in every
  outcome.
- **Stop rule.** If a leg cannot be staged with a
  sheet-visible record, or a probe contradicts every
  pre-registered hypothesis, record the blocker
  verbatim, make no port change on that leg and close
  that leg as a named boundary in this cycle.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: population census per leg with denominators;
   pre-register surviving hypotheses with expected sheet
   values. Native legs run only where the census leaves a
   live ambiguity, predictions written before each load.
3. Conditional port correction scoped to the discriminated
   scope, fixture/test re-pin, consumer acceptance at both
   sizes, focused checks, evidence record stating which
   legs were decided by which observation. Census, legs
   and correction may merge across the three starts as the
   work allows; unused starts are not spent once acceptance
   (all staged legs decided) or the stop-rule blocker is
   reached - request early review instead.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet reader
changes (`test_effect_rows.py` if the gate reader changes).

Crafted sheet values and moved placements are artificial, not
admitted game states. PORT_ONLY hidden-Tk sampling on the port
side. G3 remains PARTIAL after this cycle in every outcome:
trigger time stays a named boundary, the native structure
behind the effect rule stays unidentified, the class model
stays exemplar-based (packer code not recovered in C616),
classes 9/15/17 and header 8 beyond 918 stay unmeasured and
out of scope, the companion bindings are read from no field,
and equip/use beyond the measured transfer/swap remains open.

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

Cycle baseline **2798**; review baseline **2798** (the factual
STATE high-water at this transition). Zero starts consumed in
this cycle; hard maximum 10. N = **3** - a shorter interval for
this concrete risk: the rule's extrapolation beyond clothing
297 is the risk, and legs (a)/(b) decide it on the demonstrated
probe route with the correction merged; the third start is
reserved for a separated correction or leg (c) (two failing
records) if the work does not merge. First possible start
**2799**; review due when the third start above 2798 is
consumed (2801) or earlier on acceptance or on the stop-rule
blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
