<!-- re-plan {"cycle_id":"RE-C616","revision":2,"status":"active","type":"native wear-check code binding completion (Server sharing-function callers + targeted Client.dll) + class-3/header-13 scope completion + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2786,"review_baseline":2789,"N":3,"latest_review":"reviews/review-RE-C616-r1.md","cycle_hard_max":10,"next_iteration":2790,"review_by_iteration":2793,"review_by_exclusive":true,"review_due_after_iteration":2792,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C616 r2/G3 - Completing the code binding and the class scope (headers 13 and 3)

[Review r1](reviews/review-RE-C616-r1.md) · [r1 plan](reviews/archive/RE-C616/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C616/iteration-reports-r1.md) · [Revision disposition](reviews/archive/RE-C616/revision-r1-to-r2.json)

**r1 verdict: ACCEPT 2787/2788, QUALIFY 2789; revise in the same
cycle.** Enumeration (2787) named two probe candidates - class 11
constitution and class 3 dexterity - and class 11 was probed and
corrected in the port (2788: 265 relocated at displayed constitution
3; `_group_requirement` now covers 11/12/14). The static pass
(2789) located the BT_HERO save writer and slot loader on Server
but not the wear-check routine, and Client.dll was never searched;
trigger time is bounded, not bound. The r1 stop rule does not fire
because a named probe candidate (class 3) remains. Two further
review facts widen the same edge, not the scope: header 13 carries
constitution >1 on all 40 templates (enumeration table, examples
328-336) yet is ungated and never worn-observed, and neither
checked-in fixture save contains a class-3 or class-13 record - so
probe placements must be located in the authoritative Saves corpus
offline first.

## Outcome

One coherent pass - complete the static route, probe only what the
code leaves open, correct only what evidence indicates:

- **Complete the static binding.** (a) Server: examine the callers
  of the 2789 seven-offset template-signature sharing functions
  (15+) for a requirement-vs-displayed-stat comparison feeding a
  group write or the sheet-effect gate (tail[10] + level//4); the
  writer/loader call graph had no check, so an equip-path caller is
  the discriminating candidate. (b) Targeted Client.dll search,
  anchored on the same template requirement offsets - not a broad
  pass. A recovered routine and its call site decide trigger time
  (load path vs equip/save-pack path) and may supply the class/stat
  table; the table, if recovered, supersedes the exemplar model.
  Label code-read confidence separately from native-observed.
- **Probe only what code leaves open.** First locate placements
  offline (read-only parse of the authoritative Saves corpus that
  2787 intersected): a worn class-3 record for the dexterity probe;
  a header-13 record (worn or backpack, or a reference placement
  the port rereads correctly) for the constitution probe. If a
  supported placement exists, probe the unmeasured class(es) in one
  crafted native load on the demonstrated route (crafted save under
  `runs/<id>/`, native load in the disposable runtime, menu-save
  RAW group readback; sheet dexterity 0 / constitution 1 with the
  702/265 controls from 2785/2788). If no placement exists for a
  class, record that blocker for that class alone and let the code
  leg decide it or carry it as a named boundary.
- **Correct only what evidence indicates.** Extend
  `_group_requirement` to a class only if a probe or the recovered
  code gates it (e.g. 3 -> dexterity, 13 -> constitution); leave
  measured-ungated classes ungated. Re-pin fixture/test to the
  measured/code-read expectations and keep the saved_gate /
  hero_card consumers green in the same pass. If nothing
  contradicts the port, record the agreement.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Static completion: Server sharing-function callers, then the
   targeted Client.dll search; evidence record separating observed
   code facts from inference, naming the routine/call site or the
   exact negative per module.
3. Offline placement scan for class 3 / header 13; conditional
   dual-class native probe for classes the code does not decide;
   conditional port correction, fixture/test re-pin, focused
   checks, evidence record stating per class which observation
   decided.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if
the gate reader changes.

Static code reads are labelled as such and are not native runtime
observations; crafted sheet values and any reference placement are
artificial, not admitted game states. PORT_ONLY hidden-Tk sampling
on the port side. G3 remains PARTIAL until the wear checks' scope
and timing match the deciding native/code records and the consumers
stay green.

Withdraw root and children before updates. Runtime mutations only
under `runtime/disposable/work`; staged saves and run artifacts
only under `runs/<id>/`. Verify focus on the disposable game window
before any input; never input to another window. No authoritative
or legacy writes (the corpus scan is read-only), no visible-window
work outside the disposable game, no legacy access, no push, no
game data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE
mode at `begin` (standing authorization), not inherited from any
earlier session's offline limit; the game-session counts above are
a work estimate, not the authorization. If a probe leg is needed
but the live mode at `begin` forbids the native route, record the
blocker and finish the static leg rather than launching anyway.
Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2786**; review baseline **2789** (the factual
STATE high-water at this revision). Starts 2787-2789 preserved
(3 consumed, all completed); hard maximum 10. N = **3** - a shorter
interval for the concrete risk that the completed static search may
still identify no routine within one start: start 1 completes the
static route in both modules, start 2 is the conditional placement
scan + dual-class probe, start 3 is reserved for the conditional
correction and consumer acceptance (it may merge into start 2, as
2788's probe+correction did). First possible start **2790**;
review due when the third start above 2789 is consumed (2792) or
earlier on acceptance. Review r1:
[reviews/review-RE-C616-r1.md](reviews/review-RE-C616-r1.md).

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
