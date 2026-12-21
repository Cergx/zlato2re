<!-- re-plan {"cycle_id":"RE-C617","revision":1,"status":"active","type":"relocation trigger-time discrimination (load vs save-pack) + conditional port timing correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2795,"review_baseline":2795,"N":3,"latest_review":"reviews/review-RE-C616-r4.md","cycle_hard_max":10,"next_iteration":2796,"review_by_iteration":2799,"review_by_exclusive":true,"review_due_after_iteration":2798,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":2,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C617 r1/G3 - When does the native packer relocate: at load or at save?

[Review r4](reviews/review-RE-C616-r4.md) · [C616 closure](reviews/archive/RE-C616/closure.json) · [C616 final plan](reviews/archive/RE-C616/task-plan-r4.md) · [C616 reports](reviews/archive/RE-C616/iteration-reports.md)

**RE-C616 closed PARTIAL at nine starts (2787-2795), r4
acceptance met.** The group packer's class/stat scope is
measured and carried in the port - 11/12/13/14 -> constitution,
3/4 -> dexterity, 5 -> attention, worn header-10 ammo following
a header-3 relocation only, worn header-8 companion 918
following a header-5 relocation event only (2795) - and the
port's TOTAL worn losses equal native on every measured load.
One same-mechanism question remains open and it is
consumer-visible: timing. The port relocates gated worn records
to the backpack in memory AT LOAD (2780), so its loaded sheet
and totals exclude them immediately. But the retained dword-8
native record (2783) has the sheet APPLYING the group-dropped
297's effect row after load while the written save holds 297
in the backpack - two different native checks reading the same
load differently at different times. Whether the native hero
carries a group-gated record's effects during play after such
a load (and the port strips them too early), or the sheet
snapshot predates a load-time relocation, is unobserved: the
UI membership route was bounded out (2786), the static route
found no wear-check routine or comparator (2789-2790), and
every later load was read only at its end readout (menu-save
RAW groups).

## Outcome

One coherent discrimination pass on the already-demonstrated
route - the sheet-effect fingerprint (2783 method), captured
between load and save:

- **Pre-register the disagreeing setting (offline first).**
  From retained records/crafted saves, fix a setting where the
  group gate and the sheet-effect gate disagree by construction
  (the 297-at-displayed-constitution-12 family: group gate
  drops 297 to the backpack on save, sheet-effect gate passes
  its effect row), state both hypotheses and their expected
  sheet fingerprints before any native load. Include the port's
  prediction under its current load-time model.
- **Measure between load and save (native).** Load the crafted
  save in the disposable runtime, capture the sheet-effect
  fingerprint immediately after load and BEFORE any menu-save,
  then menu-save and read RAW groups (world clock verified;
  second confirmation click per the established method note - a
  stale first copy is discarded, never read as a result).
  Sheet applies the group-dropped record's effects before save
  => relocation is at save-pack time. Sheet already excludes
  them before save => load-time relocation, port model stands.
- **Correct only what the decision indicates.** Save-pack
  timing: move the port's relocation from load to write -
  written groups stay in memory at load for sheet/totals and
  consumers, gated records are packed out on save - re-pin the
  fixture/test to the native before-save sheet and after-save
  RAW groups, and keep test_save_corpus / saved_gate /
  test_hero_card green in the same pass. Load-time timing:
  make no port change; record the agreement and close the
  boundary as decided.
- **Stop rule.** If no loadable setting separates the two
  checks before save (the fingerprint cannot discriminate),
  record that blocker verbatim and close trigger time as a
  named boundary in this cycle. No live-memory/debugger
  escalation, no repeated static search, no renewed UI panel
  hunt, no per-class probing beyond the one discriminating
  setting and its control.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline: select and pre-register the disagreeing setting and
   both hypotheses' expected fingerprints (retained 2783-family
   records first).
3. Native load(s): sheet fingerprint between load and save,
   then menu-save RAW groups; conditional port timing
   correction, fixture/test re-pin, focused checks, evidence
   record stating which observation decided. Pre-registration,
   loads and correction may merge across the three starts as
   the work allows (2793/2795 patterns); unused starts are not
   spent once acceptance or the stop-rule blocker is reached -
   request early review instead.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py`
if the gate reader or its timing changes.

Crafted sheet values and moved placements are artificial, not
admitted game states. PORT_ONLY hidden-Tk sampling on the port
side. G3 remains PARTIAL after this cycle in every outcome:
the class model stays exemplar-based (packer code not
recovered in C616), classes 9/15/17 and header 8 beyond 918
stay unmeasured, the companion bindings are read from no
field, and equip/use beyond the measured transfer/swap remains
open.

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

Cycle baseline **2795**; review baseline **2795** (the factual
STATE high-water at this transition). Zero starts consumed in
this cycle; hard maximum 10. N = **3** - a shorter interval for
this concrete risk: one pre-registered discrimination pass on a
demonstrated route (retained 2783-family setting, sheet
fingerprint method already proven), with the conditional port
correction and consumer acceptance merged into the same pass;
the third start is reserved for a second discriminating setting
or a separated correction if the work does not merge. First
possible start **2796**; review due when the third start above
2795 is consumed (2798) or earlier on acceptance or on the
stop-rule blocker.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
