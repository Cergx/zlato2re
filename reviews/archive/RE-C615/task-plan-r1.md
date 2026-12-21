<!-- re-plan {"cycle_id":"RE-C615","revision":1,"status":"active","type":"native group-check scope and timing measurement + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2784,"review_baseline":2784,"N":3,"latest_review":"reviews/review-RE-C614-r1.md","cycle_hard_max":10,"next_iteration":2785,"review_by_iteration":2788,"review_by_exclusive":true,"review_due_after_iteration":2787,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":2,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C615 r1/G3 - The group check's scope and trigger time: which stats, and load or save

[Review r1](reviews/review-RE-C614-r1.md) · [C614 closure](reviews/archive/RE-C614/closure.json) · [C614 r1 plan](reviews/archive/RE-C614/task-plan-r1.md) · [C614 reports](reviews/archive/RE-C614/iteration-reports.md)

**RE-C614 closed PARTIAL at three starts (2782-2784), r1 acceptance met.**
One native load at displayed constitution 12 decided 297 vs 381: the sheet
applies the effect gate (tail[10] + level//4) while the written save's
groups follow the explicit template constitution requirement (297: 13,
381: 12), fitting the full dword 7/8/9 triple on both readouts. The port's
group relocation now follows the measured file rule and the consumers are
green. Two boundaries from that verdict are this cycle's outcome: the
group check is proven for constitution (positive) and attention
(negative) only, and whether relocation happens at load or only when the
save is packed is unobserved - the port relocates in memory at load,
matching both measured end readouts but not proven for in-memory
membership between load and save.

## Outcome

One coherent pass - scope probes, timing observation, conditional
correction, consumer acceptance:

- **Other requirement stats (demonstrated route).** Read the template
  requirements of 297/381 from the existing item-stats parser and probe
  each non-zero requirement stat other than constitution and attention on
  the Iteration2784 pattern: crafted dword-9 save (both candidates worn
  on the file readout) with that sheet stat zeroed via
  `NativeSave.set_sheet_dword`, native load in the disposable runtime,
  menu-save read back as RAW ordered groups. A relocation under a zeroed
  stat proves the group check tests it; no relocation bounds it out for
  that stat. Stats whose template requirement is zero need no probe.
- **Trigger time (one session, stop rule).** At dword 8 the file readout
  relocates 297 while the sheet readout keeps its effect. Observe native
  inventory/backpack membership right after load and before any save -
  differentially against dword 9, where the written save keeps both
  worn - using the native inventory UI. If membership is readable, it
  decides load-time vs save-time relocation. **Stop rule:** if after one
  bounded session membership is not readable (no backpack view reached,
  or the candidate item not identifiable among the backpack contents),
  record the blocker verbatim and close the trigger-time question as a
  boundary in this cycle; do not escalate to live-memory structure
  hunting or further UI archaeology here.
- **Correct only what an observation indicates.** If a probed stat
  relocates, extend `_group_gated_worn_mods` to that stat's explicit
  template requirement (candidate's own modifiers excluded as today).
  If membership shows save-time-only relocation, move the port's
  relocation to match (in-memory groups stay as written until a save is
  packed) and update the affected consumers. If neither observation
  indicates a change, leave the gate as C614 left it and record the
  bounds. Re-pin the relocation test to the measured expectations and
  keep the saved_gate / hero_card consumers green in the same pass.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status; read
   the 297/381 template requirements offline and enumerate the probe
   stats. Stage crafted saves under `runs/<id>/` only.
2. Other-stat probes: one native load + menu-save + RAW group readback
   per stat, controls from the C614 fixture (dword 9 keeps both worn).
3. Trigger-time session: dword 8 vs dword 9, inventory membership after
   load before any save; apply the stop rule honestly.
4. Conditional correction, test re-pin, focused checks, evidence record
   stating per stat and for timing which observation decided.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if the gate
reader changes.

Native observations are from the disposable runtime on crafted copies;
crafted sheet values are artificial, not admitted game states. Only
297/381 carry group-side observations; any generalization stays labelled
as such. PORT_ONLY hidden-Tk sampling on the port side. G3 remains
PARTIAL until the group gate's scope and timing match the deciding
native records and the consumers stay green.

Withdraw root and children before updates. Runtime mutations only under
`runtime/disposable/work`; staged saves and run artifacts only under
`runs/<id>/`. Verify focus on the disposable game window before any input;
never input to another window. No authoritative or legacy writes, no
visible-window work outside the disposable game, no legacy access, no
push, no game data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE mode
at `begin` (standing authorization), not inherited from any earlier
session's offline limit; the game-session counts above are a work
estimate, not the authorization. If the live mode at `begin` forbids the
native route, record the blocker and pivot to the useful offline residue
(the requirements enumeration) rather than launching anyway. Stop
immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2784**; review baseline **2784** (the factual STATE
high-water). Zero starts consumed in this cycle; hard maximum 10.
N = **3** - a shorter interval for this concrete risk: one start for the
other-stat probes, one for the trigger-time session, one for the
conditional correction and consumer acceptance. First possible start
**2785**; review due when the third start above 2784 is consumed (2787)
or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
