<!-- re-plan {"cycle_id":"RE-C616","revision":3,"status":"active","type":"ammo-dependency discrimination (header-10 follow) + conditional attention probe for classes 5/16 + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2786,"review_baseline":2791,"N":3,"latest_review":"reviews/review-RE-C616-r2.md","cycle_hard_max":10,"next_iteration":2792,"review_by_iteration":2795,"review_by_exclusive":true,"review_due_after_iteration":2794,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C616 r3/G3 - Deciding why the ammo followed: the header-10 dependency

[Review r2](reviews/review-RE-C616-r2.md) · [r2 plan](reviews/archive/RE-C616/task-plan-r2.md) · [r2 reports](reviews/archive/RE-C616/iteration-reports-r2.md) · [Revision disposition](reviews/archive/RE-C616/revision-r2-to-r3.json)

**r2 verdict: ACCEPT 2790/2791, QUALIFY 2791's equality wording;
revise in the same cycle.** The static route is complete in both
modules as a bounded negative (2790: no requirement-vs-displayed-
stat comparator identified; trigger time carried as a named
boundary). Classes 3 and 13 are measured and gated in the port
(2791: 713 relocated at displayed dexterity 1; 330 at displayed
constitution 5; `_group_requirement` covers 11/12/13/14 ->
constitution, 3/4 -> dexterity; consumers green). One residue:
on the class-3 load the native worn group lost [713, 919] while
the port drops only [713] - worn ammo 919 (header 10, no
requirement block) followed its weapon natively, cause unknown.
The 2787 enumeration table (review r2) reduces every other
remaining class to a decidable question: 5/16 exceed the sentinel
only on attention (measured negative on class 12 only); 8/9/15/17
have no requirement block at all, so no requirement rule can gate
them - the 919 rule is the probe for that whole family.

## Outcome

One coherent pass - decide the two questions the table and the
2791 observation leave open, correct only what they decide:

- **Decide the 919 dependency.** Offline first: scan the
  authoritative Saves corpus (read-only) and every retained resave
  (2783-2785 dword8/9/7, attention, dex0; 2788 con1; 2791 class3/
  class13) for worn header-10 records, their accompanying worn
  weapons and the sheet stats, and for any retained load that
  already discriminates (weapon relocated with ammo staying worn,
  or ammo worn without its weapon). Then pre-register and run the
  discriminating crafted native loads on the demonstrated route:
  (a) base slot4 with 713 placed in the backpack and 919 worn
  alone, sheet dexterity 0 (displayed 1) - 919 stays worn =>
  dependency on 713's relocation event; 919 still moves => header
  10 has its own rule at these stats; (b) base slot4 with sheet
  dexterity set so displayed dexterity >= 5 keeps 713 - control,
  both stay worn. Menu-save RAW groups decide. If the offline scan
  shows no supported discriminating placement, record that blocker
  for this leg alone and carry the boundary - no live-memory
  escalation.
- **Attention on classes 5/16, only if a placement exists.** The
  same offline scan looks for a worn class-5 or class-16 record
  whose template attention requirement exceeds a craftable
  displayed attention (con/dex comfortably satisfied, so only
  attention can act). If one exists, one native load decides
  whether attention gates outside class 12 (297 measured negative
  at displayed 1 in 2784). If none exists, record it; classes 5/16
  then rest on that single inference, named as such.
- **Correct only what the decisions indicate.** If 919 follows a
  gated weapon's relocation, extend the port's group relocation so
  a worn header-10 record follows its relocated weapon - checking
  the retained class-4/702 resaves first for the same dependency
  before generalising beyond header 3. If header 10 has its own
  measured rule, pin that rule as measured and say for which stats
  it was decided. If attention gates a class-5/16 record, extend
  `_group_requirement` for that class only. Re-pin fixture/test to
  the native **total** worn-group outcomes (not only gated drops)
  and keep test_save_corpus / saved_gate / test_hero_card green in
  the same pass. If nothing contradicts the port, record the
  agreement with the totals stated exactly.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline scan: corpus + retained resaves for worn header-10
   records and class-5/16 attention candidates; write the
   pre-registered discriminating loads (expected groups under each
   hypothesis) before any native load.
3. Conditional native discriminating loads; conditional port
   correction, fixture/test re-pin, focused checks, evidence
   record stating per question which observation decided.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if
the gate reader changes.

Crafted sheet values and moved placements are artificial, not
admitted game states. PORT_ONLY hidden-Tk sampling on the port
side. G3 remains PARTIAL until the header-10 rule and the 5/16
attention question are decided or carried as named boundaries with
the consumers green. Trigger time inside load stays a named
boundary; r3 does not re-open the static hunt or probe classes
8/9/15/17 individually.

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
blocker and finish the offline leg rather than launching anyway.
Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2786**; review baseline **2791** (the factual
STATE high-water at this revision). Starts 2787-2791 preserved
(5 consumed, all completed); hard maximum 10. N = **3** - a shorter
interval for the concrete risk that no discriminating placement
exists: start 1 is the offline scan + pre-registration, start 2
the conditional discriminating native loads, start 3 the
conditional correction and consumer acceptance (it may merge into
start 2, as 2788's and 2791's probe+correction did). First possible
start **2792**; review due when the third start above 2791 is
consumed (2794) or earlier on acceptance. Review r2:
[reviews/review-RE-C616-r2.md](reviews/review-RE-C616-r2.md).

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
